"""
GigShield - AI-Powered Parametric Insurance Platform for India's Gig Economy

Main FastAPI application with:
- REST API endpoints
- Automated trigger monitoring
- Database initialization
- CORS configuration
- Seed data generation
"""
import uuid
import random
from datetime import datetime, date, timedelta
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from models.database import init_db, SessionLocal, Base, engine
from models.database import Worker, Policy, Claim, Payout, DisruptionEvent
from routers import workers, policies, claims, triggers, analytics
from services.trigger_monitor import trigger_monitor
from ml.risk_model import risk_engine
from services.premium_calculator import premium_calculator
from config import SUPPORTED_CITIES, SUPPORTED_PLATFORMS

from passlib.context import CryptContext
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def seed_database():
    """Generate realistic seed data for demonstration."""
    db = SessionLocal()
    
    # Check if already seeded
    if db.query(Worker).count() > 0:
        db.close()
        return
    
    print("[SEED] Seeding database with demo data...")
    
    # Sample workers across cities and platforms
    sample_workers = [
        {"name": "Rajesh Kumar", "phone": "9876543210", "platform": "Zomato", "city": "Mumbai", "zone": "Andheri West", "earnings": 4500, "hours": 10, "days": 6, "exp": 18, "vehicle": "two_wheeler"},
        {"name": "Amit Singh", "phone": "9876543211", "platform": "Swiggy", "city": "Delhi", "zone": "Connaught Place", "earnings": 4000, "hours": 9, "days": 6, "exp": 12, "vehicle": "two_wheeler"},
        {"name": "Priya Sharma", "phone": "9876543212", "platform": "Zepto", "city": "Bangalore", "zone": "Koramangala", "earnings": 3800, "hours": 8, "days": 5, "exp": 8, "vehicle": "two_wheeler"},
        {"name": "Suresh Verma", "phone": "9876543213", "platform": "Amazon", "city": "Hyderabad", "zone": "Madhapur", "earnings": 3500, "hours": 8, "days": 6, "exp": 24, "vehicle": "two_wheeler"},
        {"name": "Deepak Patel", "phone": "9876543214", "platform": "Dunzo", "city": "Chennai", "zone": "T Nagar", "earnings": 3200, "hours": 7, "days": 6, "exp": 6, "vehicle": "bicycle"},
        {"name": "Vikram Yadav", "phone": "9876543215", "platform": "Blinkit", "city": "Pune", "zone": "Kothrud", "earnings": 3600, "hours": 9, "days": 6, "exp": 15, "vehicle": "two_wheeler"},
        {"name": "Arun Mishra", "phone": "9876543216", "platform": "Zomato", "city": "Kolkata", "zone": "Park Street", "earnings": 3000, "hours": 8, "days": 5, "exp": 10, "vehicle": "bicycle"},
        {"name": "Manoj Gupta", "phone": "9876543217", "platform": "Swiggy", "city": "Ahmedabad", "zone": "CG Road", "earnings": 3400, "hours": 9, "days": 6, "exp": 20, "vehicle": "two_wheeler"},
        {"name": "Ravi Tiwari", "phone": "9876543218", "platform": "Zomato", "city": "Jaipur", "zone": "MI Road", "earnings": 2800, "hours": 7, "days": 6, "exp": 4, "vehicle": "two_wheeler"},
        {"name": "Karan Joshi", "phone": "9876543219", "platform": "BigBasket", "city": "Lucknow", "zone": "Hazratganj", "earnings": 2600, "hours": 8, "days": 5, "exp": 9, "vehicle": "on_foot"},
        {"name": "Nitin Reddy", "phone": "9876543220", "platform": "Swiggy", "city": "Mumbai", "zone": "Bandra", "earnings": 5000, "hours": 11, "days": 6, "exp": 30, "vehicle": "two_wheeler"},
        {"name": "Sanjay Rao", "phone": "9876543221", "platform": "Zepto", "city": "Delhi", "zone": "Saket", "earnings": 4200, "hours": 10, "days": 6, "exp": 14, "vehicle": "two_wheeler"},
        {"name": "Pankaj Dubey", "phone": "9876543222", "platform": "Flipkart", "city": "Bangalore", "zone": "Whitefield", "earnings": 3500, "hours": 8, "days": 5, "exp": 7, "vehicle": "two_wheeler"},
        {"name": "Rohit Mehra", "phone": "9876543223", "platform": "Dunzo", "city": "Chennai", "zone": "Anna Nagar", "earnings": 3100, "hours": 8, "days": 6, "exp": 11, "vehicle": "two_wheeler"},
        {"name": "Ashish Pandey", "phone": "9876543224", "platform": "Zomato", "city": "Hyderabad", "zone": "Jubilee Hills", "earnings": 4800, "hours": 10, "days": 6, "exp": 22, "vehicle": "two_wheeler"},
        {"name": "Tarun Nair", "phone": "9876543225", "platform": "Swiggy", "city": "Pune", "zone": "Hinjewadi", "earnings": 3900, "hours": 9, "days": 6, "exp": 16, "vehicle": "two_wheeler"},
        {"name": "Gaurav Kapoor", "phone": "9876543226", "platform": "Blinkit", "city": "Delhi", "zone": "Dwarka", "earnings": 3700, "hours": 8, "days": 6, "exp": 13, "vehicle": "two_wheeler"},
        {"name": "Mohammed Ali", "phone": "9876543227", "platform": "Amazon", "city": "Mumbai", "zone": "Powai", "earnings": 3300, "hours": 8, "days": 5, "exp": 5, "vehicle": "two_wheeler"},
        {"name": "Harish Chandra", "phone": "9876543228", "platform": "JioMart", "city": "Surat", "zone": "Ring Road", "earnings": 2900, "hours": 7, "days": 6, "exp": 8, "vehicle": "two_wheeler"},
        {"name": "Dinesh Babu", "phone": "9876543229", "platform": "Zomato", "city": "Nagpur", "zone": "Sitabuldi", "earnings": 2700, "hours": 7, "days": 5, "exp": 3, "vehicle": "bicycle"},
    ]
    
    created_workers = []
    for w in sample_workers:
        risk_result = risk_engine.calculate_risk_score(
            city=w["city"],
            platform=w["platform"],
            vehicle_type=w["vehicle"],
            avg_daily_hours=w["hours"],
            working_days_per_week=w["days"],
            experience_months=w["exp"],
            zone=w["zone"]
        )
        
        worker = Worker(
            full_name=w["name"],
            phone=w["phone"],
            email=f"{w['name'].lower().replace(' ', '.')}@demo.com",
            password_hash=pwd_context.hash("demo123"),
            platform=w["platform"],
            city=w["city"],
            zone=w["zone"],
            vehicle_type=w["vehicle"],
            avg_weekly_earnings=w["earnings"],
            avg_daily_hours=w["hours"],
            working_days_per_week=w["days"],
            experience_months=w["exp"],
            risk_score=risk_result["risk_score"],
            risk_level=risk_result["risk_level"],
            risk_factors=risk_result["risk_factors"],
            upi_id=f"{w['name'].lower().replace(' ', '')}@upi",
            status="active"
        )
        db.add(worker)
        created_workers.append(worker)
    
    db.commit()
    
    # Create policies for each worker (last 4 weeks + current week)
    today = date.today()
    current_week_start = today - timedelta(days=today.weekday())
    
    all_policies = []
    for worker in created_workers:
        db.refresh(worker)
        for week_offset in range(-4, 1):
            week_start = current_week_start + timedelta(weeks=week_offset)
            week_end = week_start + timedelta(days=6)
            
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
                weeks_subscribed=max(0, week_offset + 4)
            )
            
            status = "active" if week_offset == 0 else "expired"
            
            policy = Policy(
                policy_number=f"GS-{uuid.uuid4().hex[:8].upper()}",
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
                disruptions_covered=premium_result["disruptions_covered"],
                status=status,
                auto_renew=True
            )
            db.add(policy)
            all_policies.append((worker, policy, week_start))
    
    db.commit()
    
    # Create sample claims and payouts
    disruption_types = [
        "extreme_heat", "heavy_rain", "flood", "severe_pollution",
        "storm", "fog", "curfew", "strike"
    ]
    
    claim_count = 0
    for worker, policy, week_start in all_policies:
        db.refresh(policy)
        # 40% chance of a claim per policy-week
        if random.random() < 0.40:
            d_type = random.choice(disruption_types)
            severity = random.uniform(0.3, 0.9)
            hours = random.uniform(3, worker.avg_daily_hours)
            
            hourly_rate = worker.avg_weekly_earnings / (worker.working_days_per_week * worker.avg_daily_hours)
            income_loss = round(hourly_rate * hours, 2)
            
            # Fraud score - mostly low
            fraud_score = random.uniform(0.0, 0.3)
            status = "approved"
            if random.random() < 0.08:  # 8% fraud flagged
                fraud_score = random.uniform(0.7, 0.95)
                status = "fraud_flagged"
            
            payout_amount = round(income_loss * random.uniform(0.5, 0.85), 2)
            payout_amount = min(payout_amount, policy.max_payout)
            
            if status == "fraud_flagged":
                payout_amount = 0
            
            claim_date = week_start + timedelta(days=random.randint(0, 6))
            
            claim = Claim(
                claim_number=f"CLM-{uuid.uuid4().hex[:8].upper()}",
                worker_id=worker.id,
                policy_id=policy.id,
                disruption_type=d_type,
                disruption_severity=round(severity, 2),
                disruption_start=datetime.combine(claim_date, datetime.min.time()) + timedelta(hours=random.randint(6, 18)),
                disruption_hours=round(hours, 1),
                worker_city=worker.city,
                worker_zone=worker.zone,
                trigger_data={"source": "seed", "auto": random.random() < 0.7},
                trigger_source="automatic" if random.random() < 0.7 else "manual",
                estimated_income_loss=income_loss,
                approved_payout=payout_amount if status == "approved" else 0,
                payout_percentage=round(payout_amount / income_loss * 100, 1) if income_loss > 0 and status == "approved" else 0,
                fraud_score=round(fraud_score, 3),
                fraud_flags=["Suspicious pattern"] if status == "fraud_flagged" else [],
                fraud_checked=True,
                status="paid" if status == "approved" else status,
                created_at=datetime.combine(claim_date, datetime.min.time()) + timedelta(hours=random.randint(6, 18))
            )
            db.add(claim)
            db.flush()
            
            # Create payout for approved claims
            if status == "approved" and payout_amount > 0:
                payout = Payout(
                    payout_reference=f"PAY-{uuid.uuid4().hex[:10].upper()}",
                    worker_id=worker.id,
                    claim_id=claim.id,
                    amount=payout_amount,
                    payment_method="upi",
                    payment_details={"upi_id": worker.upi_id},
                    status="completed",
                    initiated_at=claim.created_at + timedelta(minutes=5),
                    completed_at=claim.created_at + timedelta(minutes=10),
                    transaction_id=f"TXN-{uuid.uuid4().hex[:12].upper()}"
                )
                db.add(payout)
            
            claim_count += 1
    
    # Create sample disruption events
    for i in range(15):
        d_type = random.choice(disruption_types)
        city = random.choice(SUPPORTED_CITIES)
        event_date = datetime.utcnow() - timedelta(days=random.randint(0, 28))
        
        event = DisruptionEvent(
            event_id=f"EVT-{city[:3].upper()}-{uuid.uuid4().hex[:8].upper()}",
            disruption_type=d_type,
            city=city,
            severity=round(random.uniform(0.4, 0.95), 2),
            description=f"{d_type.replace('_', ' ').title()} event detected in {city}",
            weather_data={"source": "seed"},
            started_at=event_date,
            detected_at=event_date,
            is_active=(i < 3),  # First 3 are active
            estimated_workers_affected=random.randint(5, 50)
        )
        db.add(event)
    
    db.commit()
    db.close()
    
    print(f"[OK] Seeded: {len(created_workers)} workers, {len(all_policies)} policies, {claim_count} claims, 15 disruption events")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    print("[STARTING] GigShield Insurance Platform...")
    init_db()
    seed_database()
    print("[OK] Server running at http://localhost:8000")
    print("[OK] Dashboard at http://localhost:5173")
    print("[OK] API Docs at http://localhost:8000/docs")
    yield
    # Shutdown
    print("[SHUTDOWN] GigShield shutting down...")


# Create FastAPI app
app = FastAPI(
    title="GigShield - AI-Powered Insurance Platform",
    description="""
    ## AI-Powered Parametric Insurance for India's Gig Economy Workers
    
    Protects delivery partners (Zomato, Swiggy, Zepto, Amazon, Dunzo etc.) 
    against income loss from external disruptions like extreme weather, 
    pollution, and social events.
    
    ### Key Features
    - AI-Powered Risk Assessment & Dynamic Premium Calculation
    - Intelligent Fraud Detection with Anomaly Detection
    - Automated Parametric Trigger Monitoring
    - Instant Payout Processing
    - Comprehensive Analytics Dashboard
    
    ### Coverage (Income Loss Only)
    - Extreme Heat | Heavy Rain | Floods | Cyclones
    - Severe Pollution | Dense Fog | Storms
    - Curfews | Strikes | Zone Closures
    
    **Weekly pricing model aligned with gig worker payout cycles**
    """,
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(workers.router)
app.include_router(policies.router)
app.include_router(claims.router)
app.include_router(triggers.router)
app.include_router(analytics.router)


@app.get("/")
async def root():
    return {
        "name": "GigShield Insurance Platform",
        "version": "1.0.0",
        "description": "AI-Powered Parametric Insurance for India's Gig Economy",
        "docs": "/docs",
        "endpoints": {
            "workers": "/api/workers",
            "policies": "/api/policies",
            "claims": "/api/claims",
            "triggers": "/api/triggers",
            "analytics": "/api/analytics"
        }
    }


@app.get("/api/health")
async def health_check():
    db = SessionLocal()
    try:
        worker_count = db.query(Worker).count()
        policy_count = db.query(Policy).count()
        claim_count = db.query(Claim).count()
        return {
            "status": "healthy",
            "database": "connected",
            "workers": worker_count,
            "policies": policy_count,
            "claims": claim_count,
            "timestamp": datetime.utcnow().isoformat()
        }
    finally:
        db.close()
