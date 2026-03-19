"""
Analytics API Router.

Provides:
- Dashboard overview stats
- City-level analytics
- Claims analytics
- Financial metrics
- Risk distribution
"""
from datetime import datetime, timedelta, date
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, case

from models.database import (
    Worker, Policy, Claim, Payout, DisruptionEvent, get_db
)

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/dashboard", response_model=dict)
async def get_dashboard_stats(db: Session = Depends(get_db)):
    """Get comprehensive dashboard statistics."""
    today = date.today()
    week_ago = datetime.utcnow() - timedelta(days=7)
    month_ago = datetime.utcnow() - timedelta(days=30)

    # Worker stats
    total_workers = db.query(Worker).count()
    active_workers = db.query(Worker).filter(Worker.status == "active").count()

    # Policy stats
    active_policies = db.query(Policy).filter(
        Policy.status == "active",
        Policy.start_date <= today,
        Policy.end_date >= today
    ).count()
    total_policies = db.query(Policy).count()

    # Premium collection
    total_premiums = db.query(func.sum(Policy.final_premium)).scalar() or 0
    weekly_premiums = db.query(func.sum(Policy.final_premium)).filter(
        Policy.created_at >= week_ago
    ).scalar() or 0

    # Claims stats
    total_claims = db.query(Claim).count()
    claims_today = db.query(Claim).filter(
        Claim.created_at >= datetime.utcnow().replace(hour=0, minute=0, second=0)
    ).count()
    claims_this_week = db.query(Claim).filter(Claim.created_at >= week_ago).count()

    approved_claims = db.query(Claim).filter(
        Claim.status.in_(["approved", "paid"])
    ).count()
    rejected_claims = db.query(Claim).filter(Claim.status == "rejected").count()
    fraud_flagged = db.query(Claim).filter(Claim.status == "fraud_flagged").count()
    auto_claims = db.query(Claim).filter(Claim.trigger_source == "automatic").count()

    # Payout stats
    total_payout_amount = db.query(func.sum(Payout.amount)).filter(
        Payout.status == "completed"
    ).scalar() or 0
    weekly_payouts = db.query(func.sum(Payout.amount)).filter(
        Payout.status == "completed",
        Payout.completed_at >= week_ago
    ).scalar() or 0
    total_payouts_count = db.query(Payout).filter(
        Payout.status == "completed"
    ).count()

    # Loss ratio
    loss_ratio = (total_payout_amount / total_premiums * 100) if total_premiums > 0 else 0

    # Fraud rate
    fraud_rate = (fraud_flagged / total_claims * 100) if total_claims > 0 else 0

    # Active disruptions
    active_disruptions = db.query(DisruptionEvent).filter(
        DisruptionEvent.is_active == True
    ).count()

    # Average metrics
    avg_premium = total_premiums / total_policies if total_policies > 0 else 0
    avg_payout = total_payout_amount / total_payouts_count if total_payouts_count > 0 else 0
    avg_claim = db.query(func.avg(Claim.approved_payout)).filter(
        Claim.approved_payout > 0
    ).scalar() or 0

    # Risk distribution
    risk_dist = {}
    for level in ["low", "medium", "high", "very_high"]:
        risk_dist[level] = db.query(Worker).filter(
            Worker.risk_level == level
        ).count()

    # Platform distribution
    platform_dist = db.query(
        Worker.platform,
        func.count(Worker.id)
    ).group_by(Worker.platform).all()

    # City distribution
    city_dist = db.query(
        Worker.city,
        func.count(Worker.id)
    ).group_by(Worker.city).all()

    # Disruption type distribution
    disruption_dist = db.query(
        Claim.disruption_type,
        func.count(Claim.id)
    ).group_by(Claim.disruption_type).all()

    return {
        "overview": {
            "total_workers": total_workers,
            "active_workers": active_workers,
            "active_policies": active_policies,
            "total_policies": total_policies,
            "active_disruptions": active_disruptions,
            "claims_today": claims_today,
            "claims_this_week": claims_this_week
        },
        "financial": {
            "total_premiums_collected": round(total_premiums, 2),
            "weekly_premiums": round(weekly_premiums, 2),
            "total_payouts": round(total_payout_amount, 2),
            "weekly_payouts": round(weekly_payouts, 2),
            "loss_ratio": round(loss_ratio, 1),
            "avg_premium": round(avg_premium, 2),
            "avg_payout": round(avg_payout, 2),
            "avg_claim_amount": round(float(avg_claim), 2),
            "net_position": round(total_premiums - total_payout_amount, 2)
        },
        "claims": {
            "total_claims": total_claims,
            "approved_claims": approved_claims,
            "rejected_claims": rejected_claims,
            "fraud_flagged": fraud_flagged,
            "auto_initiated": auto_claims,
            "manual_submitted": total_claims - auto_claims,
            "fraud_rate": round(fraud_rate, 1),
            "approval_rate": round(
                (approved_claims / total_claims * 100) if total_claims > 0 else 0, 1
            )
        },
        "distributions": {
            "risk_levels": risk_dist,
            "platforms": {p: c for p, c in platform_dist},
            "cities": {c: n for c, n in city_dist},
            "disruption_types": {d: c for d, c in disruption_dist}
        }
    }


@router.get("/cities", response_model=dict)
async def get_city_analytics(db: Session = Depends(get_db)):
    """Get analytics broken down by city."""
    today = date.today()
    cities = db.query(Worker.city).distinct().all()
    city_data = []

    for (city,) in cities:
        workers = db.query(Worker).filter(Worker.city == city).count()
        active_policies = db.query(Policy).join(Worker).filter(
            Worker.city == city,
            Policy.status == "active",
            Policy.start_date <= today,
            Policy.end_date >= today
        ).count()

        claims = db.query(Claim).filter(Claim.worker_city == city).count()
        payouts = db.query(func.sum(Payout.amount)).join(Claim).filter(
            Claim.worker_city == city,
            Payout.status == "completed"
        ).scalar() or 0

        premiums = db.query(func.sum(Policy.final_premium)).join(Worker).filter(
            Worker.city == city
        ).scalar() or 0

        loss_ratio = (payouts / premiums * 100) if premiums > 0 else 0

        # Top disruption
        top_disruption = db.query(
            Claim.disruption_type,
            func.count(Claim.id).label("cnt")
        ).filter(
            Claim.worker_city == city
        ).group_by(Claim.disruption_type).order_by(
            func.count(Claim.id).desc()
        ).first()

        # Average risk score
        avg_risk = db.query(func.avg(Worker.risk_score)).filter(
            Worker.city == city
        ).scalar() or 0.5

        risk_level = "low" if avg_risk < 0.35 else "medium" if avg_risk < 0.55 else "high" if avg_risk < 0.75 else "very_high"

        city_data.append({
            "city": city,
            "workers": workers,
            "active_policies": active_policies,
            "total_claims": claims,
            "total_payouts": round(payouts, 2),
            "total_premiums": round(premiums, 2),
            "loss_ratio": round(loss_ratio, 1),
            "top_disruption": top_disruption[0] if top_disruption else None,
            "avg_risk_score": round(float(avg_risk), 3),
            "risk_level": risk_level
        })

    return {
        "total_cities": len(city_data),
        "cities": sorted(city_data, key=lambda x: x["workers"], reverse=True)
    }


@router.get("/claims-trend", response_model=dict)
async def get_claims_trend(days: int = 30, db: Session = Depends(get_db)):
    """Get claims trend over time."""
    trend_data = []
    for i in range(days):
        target_date = date.today() - timedelta(days=i)
        start = datetime.combine(target_date, datetime.min.time())
        end = datetime.combine(target_date, datetime.max.time())

        claims_count = db.query(Claim).filter(
            Claim.created_at >= start,
            Claim.created_at <= end
        ).count()

        payout_amount = db.query(func.sum(Payout.amount)).filter(
            Payout.completed_at >= start,
            Payout.completed_at <= end,
            Payout.status == "completed"
        ).scalar() or 0

        trend_data.append({
            "date": target_date.isoformat(),
            "claims": claims_count,
            "payouts": round(payout_amount, 2)
        })

    return {
        "period_days": days,
        "trend": list(reversed(trend_data))
    }


@router.get("/fraud-stats", response_model=dict)
async def get_fraud_statistics(db: Session = Depends(get_db)):
    """Get fraud detection statistics."""
    total_checked = db.query(Claim).filter(Claim.fraud_checked == True).count()
    flagged = db.query(Claim).filter(Claim.status == "fraud_flagged").count()

    # Average fraud score
    avg_fraud_score = db.query(func.avg(Claim.fraud_score)).filter(
        Claim.fraud_checked == True
    ).scalar() or 0

    # Fraud by disruption type
    fraud_by_type = db.query(
        Claim.disruption_type,
        func.count(Claim.id)
    ).filter(
        Claim.status == "fraud_flagged"
    ).group_by(Claim.disruption_type).all()

    # Saved amount (estimated payouts on flagged claims)
    saved_amount = db.query(func.sum(Claim.estimated_income_loss)).filter(
        Claim.status == "fraud_flagged"
    ).scalar() or 0

    return {
        "total_claims_checked": total_checked,
        "fraud_flagged": flagged,
        "fraud_rate": round((flagged / total_checked * 100) if total_checked > 0 else 0, 1),
        "avg_fraud_score": round(float(avg_fraud_score), 3),
        "fraud_by_disruption": {d: c for d, c in fraud_by_type},
        "estimated_savings": round(saved_amount, 2)
    }
