"""
Policy Management API Router.

Handles:
- Policy creation (weekly)
- Policy renewal
- Policy listing and details
"""
import uuid
from datetime import datetime, date, timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from models.database import Worker, Policy, get_db
from models.schemas import PolicyCreate, PolicyResponse
from services.premium_calculator import premium_calculator

router = APIRouter(prefix="/api/policies", tags=["Policies"])


def get_current_week_dates() -> tuple:
    """Get start (Monday) and end (Sunday) of current week."""
    today = date.today()
    start = today - timedelta(days=today.weekday())  # Monday
    end = start + timedelta(days=6)  # Sunday
    return start, end


def get_next_week_dates() -> tuple:
    """Get start and end of next week."""
    today = date.today()
    start = today - timedelta(days=today.weekday()) + timedelta(weeks=1)
    end = start + timedelta(days=6)
    return start, end


@router.post("/create", response_model=dict)
async def create_policy(policy_data: PolicyCreate, db: Session = Depends(get_db)):
    """
    Create a new weekly insurance policy.

    Generates policy with:
    - AI-calculated premium
    - Coverage for the current/next week
    - All parametric disruption types covered
    """
    worker = db.query(Worker).filter(Worker.id == policy_data.worker_id).first()
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found")

    if worker.status != "active":
        raise HTTPException(status_code=400, detail="Worker account is not active")

    # Determine coverage period
    today = date.today()
    week_start, week_end = get_current_week_dates()

    # If it's past Wednesday, create for next week
    if today.weekday() > 2:
        week_start, week_end = get_next_week_dates()

    # Check for existing active policy in same period
    existing = db.query(Policy).filter(
        Policy.worker_id == worker.id,
        Policy.start_date == week_start,
        Policy.status.in_(["active", "pending"])
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"Active policy already exists for week starting {week_start}"
        )

    # Count past policies for loyalty discount
    past_policies = db.query(Policy).filter(
        Policy.worker_id == worker.id,
        Policy.status.in_(["active", "expired"])
    ).count()

    # Calculate premium
    premium_result = premium_calculator.calculate_premium(
        worker_data={
            "city": worker.city,
            "platform": worker.platform,
            "vehicle_type": worker.vehicle_type,
            "avg_daily_hours": worker.avg_daily_hours,
            "working_days_per_week": worker.working_days_per_week,
            "experience_months": worker.experience_months,
            "avg_weekly_earnings": worker.avg_weekly_earnings,
            "zone": worker.zone
        },
        weeks_subscribed=past_policies
    )

    # Set covered disruptions
    disruptions = policy_data.disruptions_covered or premium_result["disruptions_covered"]

    # Generate policy number
    policy_number = f"GS-{uuid.uuid4().hex[:8].upper()}"

    # Create policy
    policy = Policy(
        policy_number=policy_number,
        worker_id=worker.id,
        start_date=week_start,
        end_date=week_end,
        week_number=week_start.isocalendar()[1],
        base_premium=premium_result["base_premium"],
        risk_multiplier=premium_result["risk_multiplier"],
        city_multiplier=premium_result["city_multiplier"],
        seasonal_multiplier=premium_result["seasonal_multiplier"],
        loyalty_discount=premium_result["loyalty_discount"],
        final_premium=premium_result["final_premium"],
        max_payout=premium_result["max_payout"],
        disruptions_covered=disruptions,
        status="active",
        auto_renew=policy_data.auto_renew
    )

    db.add(policy)
    db.commit()
    db.refresh(policy)

    return {
        "message": "Policy created successfully!",
        "policy": {
            "id": policy.id,
            "policy_number": policy.policy_number,
            "start_date": policy.start_date.isoformat(),
            "end_date": policy.end_date.isoformat(),
            "week_number": policy.week_number,
            "final_premium": policy.final_premium,
            "max_payout": policy.max_payout,
            "status": policy.status,
            "disruptions_covered": policy.disruptions_covered
        },
        "premium_breakdown": {
            "base_premium": premium_result["base_premium"],
            "risk_multiplier": premium_result["risk_multiplier"],
            "city_multiplier": premium_result["city_multiplier"],
            "seasonal_multiplier": premium_result["seasonal_multiplier"],
            "loyalty_discount": premium_result["loyalty_discount"],
            "final_premium": premium_result["final_premium"]
        },
        "value_metrics": premium_result["value_metrics"]
    }


@router.get("/worker/{worker_id}", response_model=dict)
async def get_worker_policies(worker_id: int, db: Session = Depends(get_db)):
    """Get all policies for a worker."""
    worker = db.query(Worker).filter(Worker.id == worker_id).first()
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found")

    policies = db.query(Policy).filter(
        Policy.worker_id == worker_id
    ).order_by(Policy.created_at.desc()).all()

    today = date.today()
    active_policy = None
    policy_list = []

    for p in policies:
        policy_dict = {
            "id": p.id,
            "policy_number": p.policy_number,
            "start_date": p.start_date.isoformat(),
            "end_date": p.end_date.isoformat(),
            "week_number": p.week_number,
            "final_premium": p.final_premium,
            "max_payout": p.max_payout,
            "status": p.status,
            "auto_renew": p.auto_renew,
            "disruptions_covered": p.disruptions_covered,
            "created_at": p.created_at.isoformat()
        }
        policy_list.append(policy_dict)

        if p.status == "active" and p.start_date <= today <= p.end_date:
            active_policy = policy_dict

    return {
        "worker_id": worker_id,
        "total_policies": len(policies),
        "active_policy": active_policy,
        "policies": policy_list
    }


@router.get("/{policy_id}", response_model=dict)
async def get_policy_details(policy_id: int, db: Session = Depends(get_db)):
    """Get detailed policy information."""
    policy = db.query(Policy).filter(Policy.id == policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")

    worker = db.query(Worker).filter(Worker.id == policy.worker_id).first()

    return {
        "id": policy.id,
        "policy_number": policy.policy_number,
        "worker": {
            "id": worker.id,
            "full_name": worker.full_name,
            "platform": worker.platform,
            "city": worker.city
        } if worker else None,
        "start_date": policy.start_date.isoformat(),
        "end_date": policy.end_date.isoformat(),
        "week_number": policy.week_number,
        "premium_breakdown": {
            "base_premium": policy.base_premium,
            "risk_multiplier": policy.risk_multiplier,
            "city_multiplier": policy.city_multiplier,
            "seasonal_multiplier": policy.seasonal_multiplier,
            "loyalty_discount": policy.loyalty_discount,
            "final_premium": policy.final_premium
        },
        "max_payout": policy.max_payout,
        "disruptions_covered": policy.disruptions_covered,
        "status": policy.status,
        "auto_renew": policy.auto_renew,
        "created_at": policy.created_at.isoformat()
    }


@router.post("/{policy_id}/renew", response_model=dict)
async def renew_policy(policy_id: int, db: Session = Depends(get_db)):
    """Renew a policy for the next week."""
    policy = db.query(Policy).filter(Policy.id == policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")

    worker = db.query(Worker).filter(Worker.id == policy.worker_id).first()
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found")

    # Mark current policy as expired
    policy.status = "expired"

    # Create new policy for next week
    next_start = policy.end_date + timedelta(days=1)
    next_end = next_start + timedelta(days=6)

    past_policies = db.query(Policy).filter(
        Policy.worker_id == worker.id,
        Policy.status.in_(["active", "expired"])
    ).count()

    premium_result = premium_calculator.calculate_premium(
        worker_data={
            "city": worker.city,
            "platform": worker.platform,
            "vehicle_type": worker.vehicle_type,
            "avg_daily_hours": worker.avg_daily_hours,
            "working_days_per_week": worker.working_days_per_week,
            "experience_months": worker.experience_months,
            "avg_weekly_earnings": worker.avg_weekly_earnings,
            "zone": worker.zone
        },
        weeks_subscribed=past_policies
    )

    new_policy = Policy(
        policy_number=f"GS-{uuid.uuid4().hex[:8].upper()}",
        worker_id=worker.id,
        start_date=next_start,
        end_date=next_end,
        week_number=next_start.isocalendar()[1],
        base_premium=premium_result["base_premium"],
        risk_multiplier=premium_result["risk_multiplier"],
        city_multiplier=premium_result["city_multiplier"],
        seasonal_multiplier=premium_result["seasonal_multiplier"],
        loyalty_discount=premium_result["loyalty_discount"],
        final_premium=premium_result["final_premium"],
        max_payout=premium_result["max_payout"],
        disruptions_covered=policy.disruptions_covered,
        status="active",
        auto_renew=policy.auto_renew
    )

    db.add(new_policy)
    db.commit()
    db.refresh(new_policy)

    return {
        "message": "Policy renewed successfully!",
        "old_policy_number": policy.policy_number,
        "new_policy": {
            "id": new_policy.id,
            "policy_number": new_policy.policy_number,
            "start_date": new_policy.start_date.isoformat(),
            "end_date": new_policy.end_date.isoformat(),
            "final_premium": new_policy.final_premium,
            "max_payout": new_policy.max_payout
        }
    }
