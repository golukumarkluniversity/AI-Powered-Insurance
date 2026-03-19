"""Pydantic schemas for API request/response validation."""
from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from enum import Enum


# ─── Enums ───────────────────────────────────────────────────────────────────

class VehicleType(str, Enum):
    TWO_WHEELER = "two_wheeler"
    BICYCLE = "bicycle"
    ON_FOOT = "on_foot"


# ─── Worker Schemas ──────────────────────────────────────────────────────────

class WorkerCreate(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100)
    phone: str = Field(..., pattern=r"^[6-9]\d{9}$")
    email: Optional[str] = None
    password: str = Field(..., min_length=6)
    aadhaar_last4: Optional[str] = Field(None, pattern=r"^\d{4}$")
    platform: str
    city: str
    zone: Optional[str] = None
    vehicle_type: VehicleType = VehicleType.TWO_WHEELER
    avg_weekly_earnings: float = Field(default=3000.0, ge=500, le=25000)
    avg_daily_hours: float = Field(default=8.0, ge=2, le=16)
    working_days_per_week: int = Field(default=6, ge=1, le=7)
    experience_months: int = Field(default=6, ge=0, le=240)
    upi_id: Optional[str] = None
    bank_account: Optional[str] = None
    bank_ifsc: Optional[str] = None


class WorkerLogin(BaseModel):
    phone: str
    password: str


class WorkerProfile(BaseModel):
    id: int
    full_name: str
    phone: str
    email: Optional[str]
    platform: str
    city: str
    zone: Optional[str]
    vehicle_type: str
    avg_weekly_earnings: float
    avg_daily_hours: float
    working_days_per_week: int
    experience_months: int
    risk_score: float
    risk_level: str
    risk_factors: Optional[Dict]
    status: str
    upi_id: Optional[str]
    created_at: datetime
    active_policy: Optional[Dict] = None

    class Config:
        from_attributes = True


class WorkerUpdate(BaseModel):
    platform: Optional[str] = None
    city: Optional[str] = None
    zone: Optional[str] = None
    avg_weekly_earnings: Optional[float] = None
    avg_daily_hours: Optional[float] = None
    working_days_per_week: Optional[int] = None
    upi_id: Optional[str] = None


# ─── Policy Schemas ──────────────────────────────────────────────────────────

class PolicyCreate(BaseModel):
    worker_id: int
    auto_renew: bool = True
    disruptions_covered: Optional[List[str]] = None  # Default: all


class PolicyResponse(BaseModel):
    id: int
    policy_number: str
    worker_id: int
    start_date: date
    end_date: date
    week_number: int
    base_premium: float
    risk_multiplier: float
    city_multiplier: float
    seasonal_multiplier: float
    loyalty_discount: float
    final_premium: float
    max_payout: float
    disruptions_covered: Optional[List[str]]
    status: str
    auto_renew: bool
    created_at: datetime

    class Config:
        from_attributes = True


class PremiumQuote(BaseModel):
    base_premium: float
    risk_multiplier: float
    city_multiplier: float
    seasonal_multiplier: float
    loyalty_discount: float
    final_premium: float
    max_payout: float
    coverage_period: str
    disruptions_covered: List[str]
    risk_breakdown: Dict[str, Any]


# ─── Claim Schemas ───────────────────────────────────────────────────────────

class ClaimCreate(BaseModel):
    """Manual claim submission (for social disruptions)."""
    worker_id: int
    policy_id: int
    disruption_type: str
    description: Optional[str] = None
    worker_lat: Optional[float] = None
    worker_lng: Optional[float] = None


class ClaimResponse(BaseModel):
    id: int
    claim_number: str
    worker_id: int
    policy_id: int
    disruption_type: str
    disruption_severity: float
    disruption_start: datetime
    disruption_end: Optional[datetime]
    disruption_hours: float
    worker_city: str
    trigger_source: str
    trigger_data: Optional[Dict]
    estimated_income_loss: float
    approved_payout: float
    payout_percentage: float
    fraud_score: float
    fraud_flags: Optional[List[str]]
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Payout Schemas ──────────────────────────────────────────────────────────

class PayoutResponse(BaseModel):
    id: int
    payout_reference: str
    worker_id: int
    claim_id: int
    amount: float
    payment_method: str
    status: str
    initiated_at: datetime
    completed_at: Optional[datetime]
    transaction_id: Optional[str]

    class Config:
        from_attributes = True


# ─── Analytics Schemas ───────────────────────────────────────────────────────

class DashboardStats(BaseModel):
    total_workers: int
    active_policies: int
    total_premiums: float
    total_claims: int
    approved_claims: int
    total_payouts: float
    loss_ratio: float
    fraud_rate: float
    active_disruptions: int
    avg_premium: float
    avg_payout: float
    claims_today: int


class CityAnalytics(BaseModel):
    city: str
    workers: int
    active_policies: int
    claims: int
    payouts: float
    loss_ratio: float
    top_disruption: Optional[str]
    risk_level: str


class DisruptionEventResponse(BaseModel):
    id: int
    event_id: str
    disruption_type: str
    city: str
    zone: Optional[str]
    severity: float
    description: Optional[str]
    started_at: datetime
    ended_at: Optional[datetime]
    is_active: bool
    estimated_workers_affected: int

    class Config:
        from_attributes = True


class WeatherData(BaseModel):
    city: str
    temperature: Optional[float]
    feels_like: Optional[float]
    humidity: Optional[float]
    rainfall: Optional[float]
    wind_speed: Optional[float]
    visibility: Optional[float]
    aqi: Optional[float]
    weather_condition: Optional[str]
    weather_description: Optional[str]
    is_disruption: bool
    disruption_type: Optional[str]
    disruption_severity: Optional[float]


# ─── Auth Schemas ────────────────────────────────────────────────────────────

class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    worker_id: Optional[int] = None
