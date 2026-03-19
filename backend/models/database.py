"""SQLAlchemy database models for GigShield Insurance Platform."""
from sqlalchemy import (
    create_engine, Column, Integer, String, Float, Boolean,
    DateTime, Text, Enum, ForeignKey, JSON, Date
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime, timedelta
import enum

from config import DATABASE_URL

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ─── Enums ───────────────────────────────────────────────────────────────────

class WorkerStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"


class PolicyStatus(str, enum.Enum):
    ACTIVE = "active"
    EXPIRED = "expired"
    CANCELLED = "cancelled"
    PENDING = "pending"


class ClaimStatus(str, enum.Enum):
    AUTO_INITIATED = "auto_initiated"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    PAID = "paid"
    FRAUD_FLAGGED = "fraud_flagged"


class DisruptionType(str, enum.Enum):
    EXTREME_HEAT = "extreme_heat"
    HEAVY_RAIN = "heavy_rain"
    FLOOD = "flood"
    SEVERE_POLLUTION = "severe_pollution"
    CYCLONE = "cyclone"
    FOG = "fog"
    STORM = "storm"
    CURFEW = "curfew"
    STRIKE = "strike"
    ZONE_CLOSURE = "zone_closure"


class PayoutStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class RiskLevel(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"


# ─── Models ──────────────────────────────────────────────────────────────────

class Worker(Base):
    """Gig worker profile."""
    __tablename__ = "workers"

    id = Column(Integer, primary_key=True, index=True)
    # Personal info
    full_name = Column(String(100), nullable=False)
    phone = Column(String(15), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=True)
    password_hash = Column(String(255), nullable=False)
    aadhaar_last4 = Column(String(4), nullable=True)  # Last 4 digits for KYC
    
    # Gig work details
    platform = Column(String(50), nullable=False)  # Zomato, Swiggy, etc.
    city = Column(String(50), nullable=False)
    zone = Column(String(100), nullable=True)  # Operating zone within city
    vehicle_type = Column(String(30), default="two_wheeler")  # two_wheeler, bicycle, on_foot
    
    # Earnings profile
    avg_weekly_earnings = Column(Float, default=3000.0)  # Average weekly earnings in ₹
    avg_daily_hours = Column(Float, default=8.0)  # Average daily working hours
    working_days_per_week = Column(Integer, default=6)
    experience_months = Column(Integer, default=6)
    
    # Risk profile (AI-generated)
    risk_score = Column(Float, default=0.5)  # 0 to 1
    risk_level = Column(String(20), default="medium")
    risk_factors = Column(JSON, nullable=True)
    
    # Status
    status = Column(String(20), default="active")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # UPI for payouts
    upi_id = Column(String(100), nullable=True)
    bank_account = Column(String(20), nullable=True)
    bank_ifsc = Column(String(15), nullable=True)
    
    # Relationships
    policies = relationship("Policy", back_populates="worker")
    claims = relationship("Claim", back_populates="worker")
    payouts = relationship("Payout", back_populates="worker")


class Policy(Base):
    """Weekly insurance policy."""
    __tablename__ = "policies"

    id = Column(Integer, primary_key=True, index=True)
    policy_number = Column(String(20), unique=True, nullable=False, index=True)
    worker_id = Column(Integer, ForeignKey("workers.id"), nullable=False)
    
    # Coverage period (weekly)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    week_number = Column(Integer, nullable=False)  # ISO week number
    
    # Premium details
    base_premium = Column(Float, nullable=False)
    risk_multiplier = Column(Float, default=1.0)
    city_multiplier = Column(Float, default=1.0)
    seasonal_multiplier = Column(Float, default=1.0)
    loyalty_discount = Column(Float, default=0.0)
    final_premium = Column(Float, nullable=False)
    
    # Coverage
    max_payout = Column(Float, nullable=False)
    disruptions_covered = Column(JSON, nullable=True)  # List of covered disruption types
    
    # Status
    status = Column(String(20), default="active")
    auto_renew = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    worker = relationship("Worker", back_populates="policies")
    claims = relationship("Claim", back_populates="policy")


class Claim(Base):
    """Insurance claim triggered by disruption."""
    __tablename__ = "claims"

    id = Column(Integer, primary_key=True, index=True)
    claim_number = Column(String(20), unique=True, nullable=False, index=True)
    worker_id = Column(Integer, ForeignKey("workers.id"), nullable=False)
    policy_id = Column(Integer, ForeignKey("policies.id"), nullable=False)
    
    # Disruption details
    disruption_type = Column(String(30), nullable=False)
    disruption_severity = Column(Float, default=0.5)  # 0 to 1
    disruption_start = Column(DateTime, nullable=False)
    disruption_end = Column(DateTime, nullable=True)
    disruption_hours = Column(Float, default=0.0)  # Hours of lost work
    
    # Location verification
    worker_city = Column(String(50), nullable=False)
    worker_zone = Column(String(100), nullable=True)
    worker_lat = Column(Float, nullable=True)
    worker_lng = Column(Float, nullable=True)
    
    # Trigger data (parametric)
    trigger_data = Column(JSON, nullable=True)  # Weather data, AQI, etc.
    trigger_source = Column(String(50), default="automatic")  # automatic or manual
    
    # Payout calculation
    estimated_income_loss = Column(Float, default=0.0)  # ₹
    approved_payout = Column(Float, default=0.0)  # ₹
    payout_percentage = Column(Float, default=0.0)  # % of income loss covered
    
    # Fraud detection
    fraud_score = Column(Float, default=0.0)  # 0 to 1
    fraud_flags = Column(JSON, nullable=True)  # List of fraud indicators
    fraud_checked = Column(Boolean, default=False)
    
    # Status
    status = Column(String(20), default="auto_initiated")
    reviewed_by = Column(String(50), nullable=True)
    review_notes = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    worker = relationship("Worker", back_populates="claims")
    policy = relationship("Policy", back_populates="claims")
    payout = relationship("Payout", back_populates="claim", uselist=False)


class Payout(Base):
    """Payout record for approved claims."""
    __tablename__ = "payouts"

    id = Column(Integer, primary_key=True, index=True)
    payout_reference = Column(String(30), unique=True, nullable=False, index=True)
    worker_id = Column(Integer, ForeignKey("workers.id"), nullable=False)
    claim_id = Column(Integer, ForeignKey("claims.id"), nullable=False)
    
    amount = Column(Float, nullable=False)
    payment_method = Column(String(20), default="upi")  # upi, bank_transfer
    payment_details = Column(JSON, nullable=True)
    
    status = Column(String(20), default="pending")
    initiated_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    failure_reason = Column(Text, nullable=True)
    transaction_id = Column(String(50), nullable=True)
    
    # Relationships
    worker = relationship("Worker", back_populates="payouts")
    claim = relationship("Claim", back_populates="payout")


class DisruptionEvent(Base):
    """Tracked external disruption events."""
    __tablename__ = "disruption_events"

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(String(30), unique=True, nullable=False, index=True)
    
    disruption_type = Column(String(30), nullable=False)
    city = Column(String(50), nullable=False)
    zone = Column(String(100), nullable=True)
    
    severity = Column(Float, default=0.5)  # 0 to 1
    description = Column(Text, nullable=True)
    
    # Raw data
    weather_data = Column(JSON, nullable=True)
    aqi_data = Column(JSON, nullable=True)
    social_data = Column(JSON, nullable=True)
    
    # Impact
    estimated_workers_affected = Column(Integer, default=0)
    estimated_hours_lost = Column(Float, default=0.0)
    
    # Timing
    started_at = Column(DateTime, nullable=False)
    ended_at = Column(DateTime, nullable=True)
    detected_at = Column(DateTime, default=datetime.utcnow)
    
    is_active = Column(Boolean, default=True)


class WeatherLog(Base):
    """Hourly weather data log for cities."""
    __tablename__ = "weather_logs"

    id = Column(Integer, primary_key=True, index=True)
    city = Column(String(50), nullable=False, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    temperature = Column(Float, nullable=True)  # °C
    feels_like = Column(Float, nullable=True)
    humidity = Column(Float, nullable=True)  # %
    rainfall = Column(Float, nullable=True)  # mm
    wind_speed = Column(Float, nullable=True)  # km/h
    visibility = Column(Float, nullable=True)  # meters
    aqi = Column(Float, nullable=True)  # Air Quality Index
    weather_condition = Column(String(50), nullable=True)
    weather_description = Column(String(200), nullable=True)
    
    raw_data = Column(JSON, nullable=True)
    is_disruption = Column(Boolean, default=False)
    disruption_type = Column(String(30), nullable=True)


class AnalyticsSnapshot(Base):
    """Daily analytics snapshots."""
    __tablename__ = "analytics_snapshots"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False, index=True)
    city = Column(String(50), nullable=True)
    
    total_workers = Column(Integer, default=0)
    active_policies = Column(Integer, default=0)
    total_premiums_collected = Column(Float, default=0.0)
    total_claims = Column(Integer, default=0)
    approved_claims = Column(Integer, default=0)
    rejected_claims = Column(Integer, default=0)
    fraud_flagged_claims = Column(Integer, default=0)
    total_payouts = Column(Float, default=0.0)
    avg_claim_amount = Column(Float, default=0.0)
    loss_ratio = Column(Float, default=0.0)  # payouts / premiums
    
    disruption_events = Column(Integer, default=0)
    most_common_disruption = Column(String(30), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)


# Create all tables
def init_db():
    Base.metadata.create_all(bind=engine)
