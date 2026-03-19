"""
Payout Processing Service for GigShield.

Handles mock/sandbox payment processing for approved claims via:
- UPI transfers
- Bank account transfers
"""
import uuid
from datetime import datetime
from typing import Dict, Optional
from sqlalchemy.orm import Session
from models.database import Payout, Claim, Worker


class PayoutService:
    """Mock payout processing service."""

    def __init__(self):
        self.processing_queue = []

    def initiate_payout(
        self,
        db: Session,
        claim: Claim,
        worker: Worker,
        amount: float
    ) -> Dict:
        """
        Initiate payout for an approved claim.
        Uses mock payment gateway.
        """
        payout_ref = f"PAY-{uuid.uuid4().hex[:10].upper()}"

        # Determine payment method
        payment_method = "upi" if worker.upi_id else "bank_transfer"
        payment_details = {}

        if payment_method == "upi":
            payment_details = {
                "upi_id": worker.upi_id or "worker@upi",
                "upi_app": "mock_upi"
            }
        else:
            payment_details = {
                "bank_account": worker.bank_account or "XXXX1234",
                "bank_ifsc": worker.bank_ifsc or "SBIN0001234",
                "bank_name": "Mock Bank"
            }

        # Create payout record
        payout = Payout(
            payout_reference=payout_ref,
            worker_id=worker.id,
            claim_id=claim.id,
            amount=amount,
            payment_method=payment_method,
            payment_details=payment_details,
            status="processing",
            initiated_at=datetime.utcnow()
        )
        db.add(payout)

        # Update claim status
        claim.status = "paid"
        claim.approved_payout = amount

        # Simulate instant processing (in production, this would be async)
        payout.status = "completed"
        payout.completed_at = datetime.utcnow()
        payout.transaction_id = f"TXN-{uuid.uuid4().hex[:12].upper()}"

        db.commit()

        return {
            "payout_reference": payout_ref,
            "amount": amount,
            "payment_method": payment_method,
            "status": "completed",
            "transaction_id": payout.transaction_id,
            "completed_at": payout.completed_at.isoformat(),
            "message": f"₹{amount} transferred successfully via {payment_method}"
        }

    def get_payout_status(self, db: Session, payout_reference: str) -> Optional[Dict]:
        """Check status of a payout."""
        payout = db.query(Payout).filter(
            Payout.payout_reference == payout_reference
        ).first()

        if not payout:
            return None

        return {
            "payout_reference": payout.payout_reference,
            "amount": payout.amount,
            "payment_method": payout.payment_method,
            "status": payout.status,
            "transaction_id": payout.transaction_id,
            "initiated_at": payout.initiated_at.isoformat(),
            "completed_at": payout.completed_at.isoformat() if payout.completed_at else None
        }

    def get_worker_payouts(self, db: Session, worker_id: int) -> list:
        """Get all payouts for a worker."""
        payouts = db.query(Payout).filter(
            Payout.worker_id == worker_id
        ).order_by(Payout.initiated_at.desc()).all()

        return [{
            "payout_reference": p.payout_reference,
            "claim_id": p.claim_id,
            "amount": p.amount,
            "payment_method": p.payment_method,
            "status": p.status,
            "transaction_id": p.transaction_id,
            "initiated_at": p.initiated_at.isoformat(),
            "completed_at": p.completed_at.isoformat() if p.completed_at else None
        } for p in payouts]


# Singleton instance
payout_service = PayoutService()
