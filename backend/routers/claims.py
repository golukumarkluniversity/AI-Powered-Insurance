"""
Claims API Router.

Handles:
- Manual claim submission
- Claim processing
- Claim status tracking
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from models.database import Claim, get_db
from models.schemas import ClaimCreate, ClaimResponse
from services.claim_service import claim_service
from services.payout_service import payout_service

router = APIRouter(prefix="/api/claims", tags=["Claims"])


@router.post("/submit", response_model=dict)
async def submit_claim(claim_data: ClaimCreate, db: Session = Depends(get_db)):
    """
    Submit a manual insurance claim.
    
    For social disruptions (curfew, strike, zone closure) that can't be
    automatically detected via weather APIs.
    """
    result = claim_service.submit_manual_claim(
        db=db,
        worker_id=claim_data.worker_id,
        policy_id=claim_data.policy_id,
        disruption_type=claim_data.disruption_type,
        description=claim_data.description,
        worker_lat=claim_data.worker_lat,
        worker_lng=claim_data.worker_lng
    )

    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])

    return result


@router.get("/all", response_model=dict)
async def get_all_claims(db: Session = Depends(get_db)):
    """Get all claims across all workers (admin view)."""
    claims = db.query(Claim).order_by(Claim.created_at.desc()).limit(200).all()
    from models.database import Worker
    result = []
    for claim in claims:
        worker = db.query(Worker).filter(Worker.id == claim.worker_id).first()
        result.append({
            "id": claim.id,
            "claim_number": claim.claim_number,
            "worker_id": claim.worker_id,
            "worker_name": worker.full_name if worker else "Unknown",
            "policy_id": claim.policy_id,
            "disruption_type": claim.disruption_type,
            "disruption_severity": claim.disruption_severity,
            "status": claim.status,
            "fraud_score": round(claim.fraud_score or 0, 3),
            "fraud_flags": claim.fraud_flags,
            "hours_lost": claim.disruption_hours,
            "payout_amount": round(claim.approved_payout or 0, 2),
            "is_auto": claim.trigger_source == "automatic",
            "created_at": claim.created_at.isoformat()
        })
    return {"total": len(result), "claims": result}


@router.get("/worker/{worker_id}", response_model=dict)
async def get_worker_claims(worker_id: int, db: Session = Depends(get_db)):
    """Get all claims for a worker."""
    claims = claim_service.get_worker_claims(db, worker_id)
    
    return {
        "worker_id": worker_id,
        "total_claims": len(claims),
        "claims": claims
    }


@router.get("/{claim_id}", response_model=dict)
async def get_claim_details(claim_id: int, db: Session = Depends(get_db)):
    """Get detailed claim information."""
    claim = db.query(Claim).filter(Claim.id == claim_id).first()
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")

    result = {
        "id": claim.id,
        "claim_number": claim.claim_number,
        "worker_id": claim.worker_id,
        "policy_id": claim.policy_id,
        "disruption_type": claim.disruption_type,
        "disruption_severity": claim.disruption_severity,
        "disruption_start": claim.disruption_start.isoformat(),
        "disruption_end": claim.disruption_end.isoformat() if claim.disruption_end else None,
        "disruption_hours": claim.disruption_hours,
        "worker_city": claim.worker_city,
        "worker_zone": claim.worker_zone,
        "trigger_source": claim.trigger_source,
        "trigger_data": claim.trigger_data,
        "estimated_income_loss": claim.estimated_income_loss,
        "approved_payout": claim.approved_payout,
        "payout_percentage": claim.payout_percentage,
        "fraud_score": claim.fraud_score,
        "fraud_flags": claim.fraud_flags,
        "fraud_checked": claim.fraud_checked,
        "status": claim.status,
        "review_notes": claim.review_notes,
        "created_at": claim.created_at.isoformat()
    }

    # Check for payout
    from models.database import Payout
    payout = db.query(Payout).filter(Payout.claim_id == claim.id).first()
    if payout:
        result["payout"] = {
            "reference": payout.payout_reference,
            "amount": payout.amount,
            "payment_method": payout.payment_method,
            "status": payout.status,
            "transaction_id": payout.transaction_id,
            "completed_at": payout.completed_at.isoformat() if payout.completed_at else None
        }

    return result


@router.post("/{claim_id}/process", response_model=dict)
async def process_claim(claim_id: int, db: Session = Depends(get_db)):
    """Process an auto-initiated claim through fraud check and payout."""
    result = claim_service.process_auto_claim(db, claim_id)
    
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    
    return result


@router.get("/worker/{worker_id}/payouts", response_model=dict)
async def get_worker_payouts(worker_id: int, db: Session = Depends(get_db)):
    """Get all payouts for a worker."""
    payouts = payout_service.get_worker_payouts(db, worker_id)
    
    total_amount = sum(p["amount"] for p in payouts if p["status"] == "completed")
    
    return {
        "worker_id": worker_id,
        "total_payouts": len(payouts),
        "total_amount": total_amount,
        "payouts": payouts
    }
