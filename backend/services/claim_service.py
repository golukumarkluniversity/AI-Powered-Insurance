"""
Claim Processing Service for GigShield.

Handles end-to-end claim lifecycle:
- Manual claim submission
- Automatic claim initiation from parametric triggers
- Fraud checking
- Payout calculation and processing
"""
import uuid
from datetime import datetime, timedelta, date
from typing import Dict, Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import func

from models.database import Claim, Policy, Worker, Payout
from ml.fraud_model import fraud_detector
from services.premium_calculator import premium_calculator
from services.payout_service import payout_service
from config import FRAUD_SCORE_THRESHOLD


class ClaimService:
    """End-to-end claim processing service."""

    def submit_manual_claim(
        self,
        db: Session,
        worker_id: int,
        policy_id: int,
        disruption_type: str,
        description: Optional[str] = None,
        worker_lat: Optional[float] = None,
        worker_lng: Optional[float] = None
    ) -> Dict:
        """
        Process a manually submitted claim.

        Steps:
        1. Validate policy is active
        2. Check for duplicates
        3. Run fraud detection
        4. Calculate payout
        5. Process or flag
        """
        # Get worker and policy
        worker = db.query(Worker).filter(Worker.id == worker_id).first()
        if not worker:
            return {"error": "Worker not found", "status": "rejected"}

        policy = db.query(Policy).filter(
            Policy.id == policy_id,
            Policy.worker_id == worker_id
        ).first()
        if not policy:
            return {"error": "Policy not found", "status": "rejected"}

        # Check policy is active
        today = date.today()
        if policy.status != "active" or policy.end_date < today:
            return {"error": "Policy is not active or has expired", "status": "rejected"}

        # Build worker history for fraud detection
        worker_history = self._build_worker_history(db, worker)

        # Build claim data
        claim_data = {
            "disruption_type": disruption_type,
            "city": worker.city,
            "worker_lat": worker_lat,
            "worker_lng": worker_lng,
            "claim_hour": datetime.utcnow().hour,
            "days_into_policy": (today - policy.start_date).days,
            "disruption_start": datetime.utcnow().isoformat(),
            "disruption_hours": worker.avg_daily_hours * 0.6,  # Default estimate
            "trigger_source": "manual"
        }

        # Run fraud detection
        fraud_result = fraud_detector.analyze_claim(
            claim_data=claim_data,
            worker_history=worker_history
        )

        # Calculate payout
        estimated_hours = worker.avg_daily_hours * 0.6
        payout_result = premium_calculator.calculate_payout(
            worker_data={
                "avg_weekly_earnings": worker.avg_weekly_earnings,
                "avg_daily_hours": worker.avg_daily_hours,
                "working_days_per_week": worker.working_days_per_week
            },
            disruption_type=disruption_type,
            disruption_severity=0.5,  # Default for manual claims
            disruption_hours=estimated_hours,
            max_payout=policy.max_payout
        )

        # Create claim record
        claim_number = f"CLM-{uuid.uuid4().hex[:8].upper()}"
        claim = Claim(
            claim_number=claim_number,
            worker_id=worker_id,
            policy_id=policy_id,
            disruption_type=disruption_type,
            disruption_severity=0.5,
            disruption_start=datetime.utcnow(),
            disruption_hours=estimated_hours,
            worker_city=worker.city,
            worker_zone=worker.zone,
            worker_lat=worker_lat,
            worker_lng=worker_lng,
            trigger_data={"description": description, "manual": True},
            trigger_source="manual",
            estimated_income_loss=payout_result["estimated_income_loss"],
            fraud_score=fraud_result["fraud_score"],
            fraud_flags=fraud_result["fraud_flags"],
            fraud_checked=True
        )

        # Determine status based on fraud check
        if fraud_result["is_flagged"]:
            claim.status = "fraud_flagged"
            claim.review_notes = fraud_result["recommendation"]
        else:
            claim.status = "approved"
            claim.approved_payout = payout_result["calculated_payout"]
            claim.payout_percentage = payout_result["payout_percentage"]

        db.add(claim)
        db.commit()
        db.refresh(claim)

        result = {
            "claim_number": claim_number,
            "status": claim.status,
            "disruption_type": disruption_type,
            "estimated_income_loss": payout_result["estimated_income_loss"],
            "fraud_score": fraud_result["fraud_score"],
            "fraud_flags": fraud_result["fraud_flags"]
        }

        # Process payout if approved
        if claim.status == "approved" and payout_result["calculated_payout"] > 0:
            payout_result_final = payout_service.initiate_payout(
                db, claim, worker, payout_result["calculated_payout"]
            )
            result["payout"] = payout_result_final
            result["approved_amount"] = payout_result["calculated_payout"]
        elif claim.status == "fraud_flagged":
            result["message"] = "Claim flagged for manual review due to potential anomalies."

        return result

    def process_auto_claim(
        self,
        db: Session,
        claim_id: int
    ) -> Dict:
        """
        Process an auto-initiated claim through fraud check and payout.

        Called after parametric trigger creates the claim.
        """
        claim = db.query(Claim).filter(Claim.id == claim_id).first()
        if not claim:
            return {"error": "Claim not found"}

        worker = db.query(Worker).filter(Worker.id == claim.worker_id).first()
        policy = db.query(Policy).filter(Policy.id == claim.policy_id).first()

        if not worker or not policy:
            return {"error": "Worker or policy not found"}

        # Build worker history
        worker_history = self._build_worker_history(db, worker)

        # Fraud check
        claim_data = {
            "disruption_type": claim.disruption_type,
            "city": claim.worker_city,
            "claim_hour": claim.created_at.hour,
            "days_into_policy": (claim.created_at.date() - policy.start_date).days,
            "disruption_start": claim.disruption_start.isoformat(),
            "disruption_hours": claim.disruption_hours,
            "trigger_source": "automatic"
        }

        # For auto-claims, we have the trigger data
        active_disruption = claim.trigger_data

        fraud_result = fraud_detector.analyze_claim(
            claim_data=claim_data,
            worker_history=worker_history,
            weather_data=claim.trigger_data.get("weather") if claim.trigger_data else None,
            active_disruption=active_disruption
        )

        claim.fraud_score = fraud_result["fraud_score"]
        claim.fraud_flags = fraud_result["fraud_flags"]
        claim.fraud_checked = True

        # Calculate payout
        payout_result = premium_calculator.calculate_payout(
            worker_data={
                "avg_weekly_earnings": worker.avg_weekly_earnings,
                "avg_daily_hours": worker.avg_daily_hours,
                "working_days_per_week": worker.working_days_per_week
            },
            disruption_type=claim.disruption_type,
            disruption_severity=claim.disruption_severity,
            disruption_hours=claim.disruption_hours,
            max_payout=policy.max_payout
        )

        claim.estimated_income_loss = payout_result["estimated_income_loss"]
        claim.payout_percentage = payout_result["payout_percentage"]

        if fraud_result["is_flagged"]:
            claim.status = "fraud_flagged"
            claim.review_notes = fraud_result["recommendation"]
        else:
            claim.status = "approved"
            claim.approved_payout = payout_result["calculated_payout"]

            # Auto-process payout for approved auto-claims
            if payout_result["calculated_payout"] > 0:
                payout_service.initiate_payout(
                    db, claim, worker, payout_result["calculated_payout"]
                )

        db.commit()

        return {
            "claim_number": claim.claim_number,
            "status": claim.status,
            "approved_payout": claim.approved_payout,
            "fraud_score": fraud_result["fraud_score"],
            "recommendation": fraud_result["recommendation"]
        }

    def get_worker_claims(self, db: Session, worker_id: int) -> List[Dict]:
        """Get all claims for a worker."""
        claims = db.query(Claim).filter(
            Claim.worker_id == worker_id
        ).order_by(Claim.created_at.desc()).all()

        result = []
        for claim in claims:
            claim_dict = {
                "id": claim.id,
                "claim_number": claim.claim_number,
                "disruption_type": claim.disruption_type,
                "disruption_severity": claim.disruption_severity,
                "disruption_hours": claim.disruption_hours,
                "worker_city": claim.worker_city,
                "trigger_source": claim.trigger_source,
                "estimated_income_loss": claim.estimated_income_loss,
                "approved_payout": claim.approved_payout,
                "payout_percentage": claim.payout_percentage,
                "fraud_score": claim.fraud_score,
                "status": claim.status,
                "created_at": claim.created_at.isoformat()
            }

            # Check for payout
            payout = db.query(Payout).filter(Payout.claim_id == claim.id).first()
            if payout:
                claim_dict["payout"] = {
                    "reference": payout.payout_reference,
                    "amount": payout.amount,
                    "status": payout.status,
                    "transaction_id": payout.transaction_id,
                    "completed_at": payout.completed_at.isoformat() if payout.completed_at else None
                }

            result.append(claim_dict)

        return result

    def _build_worker_history(self, db: Session, worker: Worker) -> Dict:
        """Build worker's claim history for fraud analysis."""
        now = datetime.utcnow()
        week_ago = now - timedelta(days=7)
        month_ago = now - timedelta(days=30)

        # Claims counts
        claims_this_week = db.query(Claim).filter(
            Claim.worker_id == worker.id,
            Claim.created_at >= week_ago
        ).count()

        claims_this_month = db.query(Claim).filter(
            Claim.worker_id == worker.id,
            Claim.created_at >= month_ago
        ).count()

        total_claims = db.query(Claim).filter(
            Claim.worker_id == worker.id
        ).count()

        total_policies = db.query(Policy).filter(
            Policy.worker_id == worker.id
        ).count()

        # Last claim time
        last_claim = db.query(Claim).filter(
            Claim.worker_id == worker.id
        ).order_by(Claim.created_at.desc()).first()

        # Recent claim details for pattern analysis
        recent_claims = db.query(Claim).filter(
            Claim.worker_id == worker.id,
            Claim.created_at >= month_ago
        ).all()

        claim_days = [c.created_at.weekday() for c in recent_claims]
        disruption_types = [c.disruption_type for c in recent_claims]
        claim_amounts = [c.approved_payout for c in recent_claims if c.approved_payout]

        recent_claim_list = [{
            "disruption_type": c.disruption_type,
            "disruption_date": c.disruption_start.isoformat() if c.disruption_start else None,
            "amount": c.approved_payout,
            "status": c.status
        } for c in recent_claims[-5:]]

        return {
            "registered_city": worker.city,
            "claims_this_week": claims_this_week,
            "claims_this_month": claims_this_month,
            "total_claims": total_claims,
            "total_policies": max(total_policies, 1),
            "last_claim_time": last_claim.created_at.isoformat() if last_claim else None,
            "claim_days_of_week": claim_days,
            "disruption_types": disruption_types,
            "claim_amounts": claim_amounts,
            "recent_claims": recent_claim_list
        }


# Singleton instance
claim_service = ClaimService()
