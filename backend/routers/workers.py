"""
Worker Management API Router.

Handles:
- Worker registration (onboarding)
- Authentication
- Profile management
- Risk profiling
"""
import uuid
from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from jose import jwt

from models.database import Worker, Policy, get_db
from models.schemas import (
    WorkerCreate, WorkerLogin, WorkerProfile,
    WorkerUpdate, Token, PremiumQuote
)
from ml.risk_model import risk_engine
from services.premium_calculator import premium_calculator
from config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES, SUPPORTED_PLATFORMS, SUPPORTED_CITIES

router = APIRouter(prefix="/api/workers", tags=["Workers"])
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


@router.post("/register", response_model=dict)
async def register_worker(worker_data: WorkerCreate, db: Session = Depends(get_db)):
    """
    Register a new gig worker - Optimized onboarding flow.
    
    Steps:
    1. Validate input
    2. Create worker profile
    3. Generate AI risk profile
    4. Generate premium quote
    5. Return complete onboarding data
    """
    # Check if phone already registered
    existing = db.query(Worker).filter(Worker.phone == worker_data.phone).first()
    if existing:
        raise HTTPException(
            status_code=400,
            detail="Phone number already registered"
        )

    if worker_data.email:
        existing_email = db.query(Worker).filter(Worker.email == worker_data.email).first()
        if existing_email:
            raise HTTPException(
                status_code=400,
                detail="Email already registered"
            )

    # Hash password
    hashed_password = pwd_context.hash(worker_data.password)

    # Generate AI risk profile
    risk_result = risk_engine.calculate_risk_score(
        city=worker_data.city,
        platform=worker_data.platform,
        vehicle_type=worker_data.vehicle_type.value,
        avg_daily_hours=worker_data.avg_daily_hours,
        working_days_per_week=worker_data.working_days_per_week,
        experience_months=worker_data.experience_months,
        zone=worker_data.zone
    )

    # Create worker
    worker = Worker(
        full_name=worker_data.full_name,
        phone=worker_data.phone,
        email=worker_data.email,
        password_hash=hashed_password,
        aadhaar_last4=worker_data.aadhaar_last4,
        platform=worker_data.platform,
        city=worker_data.city,
        zone=worker_data.zone,
        vehicle_type=worker_data.vehicle_type.value,
        avg_weekly_earnings=worker_data.avg_weekly_earnings,
        avg_daily_hours=worker_data.avg_daily_hours,
        working_days_per_week=worker_data.working_days_per_week,
        experience_months=worker_data.experience_months,
        risk_score=risk_result["risk_score"],
        risk_level=risk_result["risk_level"],
        risk_factors=risk_result["risk_factors"],
        upi_id=worker_data.upi_id,
        bank_account=worker_data.bank_account,
        bank_ifsc=worker_data.bank_ifsc,
        status="active"
    )

    db.add(worker)
    db.commit()
    db.refresh(worker)

    # Generate premium quote
    premium_quote = premium_calculator.calculate_premium(
        worker_data={
            "city": worker.city,
            "platform": worker.platform,
            "vehicle_type": worker.vehicle_type,
            "avg_daily_hours": worker.avg_daily_hours,
            "working_days_per_week": worker.working_days_per_week,
            "experience_months": worker.experience_months,
            "avg_weekly_earnings": worker.avg_weekly_earnings,
            "zone": worker.zone
        }
    )

    # Create token
    access_token = create_access_token({"sub": str(worker.id)})

    return {
        "message": "Registration successful! Welcome to GigShield.",
        "worker": {
            "id": worker.id,
            "full_name": worker.full_name,
            "phone": worker.phone,
            "platform": worker.platform,
            "city": worker.city,
            "risk_score": risk_result["risk_score"],
            "risk_level": risk_result["risk_level"]
        },
        "risk_profile": risk_result,
        "premium_quote": premium_quote,
        "access_token": access_token,
        "token_type": "bearer"
    }


@router.post("/login", response_model=dict)
async def login(login_data: WorkerLogin, db: Session = Depends(get_db)):
    """Authenticate a worker."""
    worker = db.query(Worker).filter(Worker.phone == login_data.phone).first()
    if not worker or not pwd_context.verify(login_data.password, worker.password_hash):
        raise HTTPException(
            status_code=401,
            detail="Invalid phone number or password"
        )

    if worker.status == "suspended":
        raise HTTPException(status_code=403, detail="Account suspended")

    access_token = create_access_token({"sub": str(worker.id)})

    # Get active policy
    today = datetime.utcnow().date()
    active_policy = db.query(Policy).filter(
        Policy.worker_id == worker.id,
        Policy.status == "active",
        Policy.start_date <= today,
        Policy.end_date >= today
    ).first()

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "worker": {
            "id": worker.id,
            "full_name": worker.full_name,
            "phone": worker.phone,
            "email": worker.email,
            "platform": worker.platform,
            "city": worker.city,
            "zone": worker.zone,
            "vehicle_type": worker.vehicle_type,
            "avg_weekly_earnings": worker.avg_weekly_earnings,
            "avg_daily_hours": worker.avg_daily_hours,
            "working_days_per_week": worker.working_days_per_week,
            "experience_months": worker.experience_months,
            "risk_score": worker.risk_score,
            "risk_level": worker.risk_level,
            "status": worker.status,
            "created_at": worker.created_at.isoformat()
        },
        "has_active_policy": active_policy is not None,
        "active_policy_id": active_policy.id if active_policy else None
    }


@router.get("/{worker_id}", response_model=dict)
async def get_worker_profile(worker_id: int, db: Session = Depends(get_db)):
    """Get complete worker profile with risk assessment."""
    worker = db.query(Worker).filter(Worker.id == worker_id).first()
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found")

    # Get active policy
    today = datetime.utcnow().date()
    active_policy = db.query(Policy).filter(
        Policy.worker_id == worker.id,
        Policy.status == "active",
        Policy.start_date <= today,
        Policy.end_date >= today
    ).first()

    policy_info = None
    if active_policy:
        policy_info = {
            "id": active_policy.id,
            "policy_number": active_policy.policy_number,
            "start_date": active_policy.start_date.isoformat(),
            "end_date": active_policy.end_date.isoformat(),
            "final_premium": active_policy.final_premium,
            "max_payout": active_policy.max_payout,
            "status": active_policy.status
        }

    return {
        "id": worker.id,
        "full_name": worker.full_name,
        "phone": worker.phone,
        "email": worker.email,
        "platform": worker.platform,
        "city": worker.city,
        "zone": worker.zone,
        "vehicle_type": worker.vehicle_type,
        "avg_weekly_earnings": worker.avg_weekly_earnings,
        "avg_daily_hours": worker.avg_daily_hours,
        "working_days_per_week": worker.working_days_per_week,
        "experience_months": worker.experience_months,
        "risk_score": worker.risk_score,
        "risk_level": worker.risk_level,
        "risk_factors": worker.risk_factors,
        "status": worker.status,
        "upi_id": worker.upi_id,
        "created_at": worker.created_at.isoformat(),
        "active_policy": policy_info
    }


@router.put("/{worker_id}", response_model=dict)
async def update_worker(
    worker_id: int,
    update_data: WorkerUpdate,
    db: Session = Depends(get_db)
):
    """Update worker profile and recalculate risk."""
    worker = db.query(Worker).filter(Worker.id == worker_id).first()
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found")

    # Update fields
    update_dict = update_data.dict(exclude_unset=True)
    for field, value in update_dict.items():
        setattr(worker, field, value)

    # Recalculate risk profile
    risk_result = risk_engine.calculate_risk_score(
        city=worker.city,
        platform=worker.platform,
        vehicle_type=worker.vehicle_type,
        avg_daily_hours=worker.avg_daily_hours,
        working_days_per_week=worker.working_days_per_week,
        experience_months=worker.experience_months,
        zone=worker.zone
    )

    worker.risk_score = risk_result["risk_score"]
    worker.risk_level = risk_result["risk_level"]
    worker.risk_factors = risk_result["risk_factors"]
    worker.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(worker)

    return {
        "id": worker.id,
        "full_name": worker.full_name,
        "phone": worker.phone,
        "email": worker.email,
        "platform": worker.platform,
        "city": worker.city,
        "zone": worker.zone,
        "vehicle_type": worker.vehicle_type,
        "avg_weekly_earnings": worker.avg_weekly_earnings,
        "avg_daily_hours": worker.avg_daily_hours,
        "working_days_per_week": worker.working_days_per_week,
        "experience_months": worker.experience_months,
        "risk_score": worker.risk_score,
        "risk_level": worker.risk_level,
        "risk_factors": worker.risk_factors,
        "status": worker.status,
        "upi_id": worker.upi_id,
        "created_at": worker.created_at.isoformat(),
        "message": "Profile updated successfully"
    }


@router.get("/{worker_id}/premium-quote", response_model=dict)
async def get_premium_quote(worker_id: int, db: Session = Depends(get_db)):
    """Get personalized premium quote for a worker."""
    worker = db.query(Worker).filter(Worker.id == worker_id).first()
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found")

    # Count past policies for loyalty
    total_policies = db.query(Policy).filter(
        Policy.worker_id == worker_id
    ).count()

    # Count recent claims
    from models.database import Claim
    from sqlalchemy import func
    month_ago = datetime.utcnow() - timedelta(days=28)
    recent_claims = db.query(func.count(Claim.id)).filter(
        Claim.worker_id == worker_id,
        Claim.created_at >= month_ago
    ).scalar() or 0

    premium_quote = premium_calculator.calculate_premium(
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
        weeks_subscribed=total_policies,
        claims_last_4_weeks=recent_claims
    )

    return premium_quote


@router.get("/platforms/list", response_model=dict)
async def get_platforms():
    """Get supported platforms and cities."""
    return {
        "platforms": SUPPORTED_PLATFORMS,
        "cities": SUPPORTED_CITIES,
        "vehicle_types": ["two_wheeler", "bicycle", "on_foot"]
    }


@router.get("/{worker_id}/risk-assessment", response_model=dict)
async def get_risk_assessment(worker_id: int, db: Session = Depends(get_db)):
    """Get detailed AI risk assessment for a worker."""
    worker = db.query(Worker).filter(Worker.id == worker_id).first()
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found")

    assessment = risk_engine.assess_risk({
        "city": worker.city,
        "platform": worker.platform,
        "vehicle_type": worker.vehicle_type,
        "avg_daily_hours": worker.avg_daily_hours,
        "working_days_per_week": worker.working_days_per_week,
        "experience_months": worker.experience_months,
        "avg_weekly_earnings": worker.avg_weekly_earnings,
        "zone": worker.zone
    })

    return {
        "worker_id": worker_id,
        "risk_score": round(assessment["composite_score"], 3),
        "risk_level": assessment["risk_level"],
        "factors": assessment["factors"],
        "seasonal_risks": assessment.get("seasonal_risks", []),
        "recommendations": assessment.get("recommendations", [
            "Monitor weather alerts in your city",
            "Consider adjusting work hours during extreme weather",
            "Keep your profile updated for accurate risk assessment"
        ])
    }
