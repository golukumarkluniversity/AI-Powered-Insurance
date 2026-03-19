"""Application configuration."""
import os
from dotenv import load_dotenv

load_dotenv()

# Database
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./gigshield.db")

# Weather API (OpenWeatherMap free tier)
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY", "demo_key")
WEATHER_API_BASE = "https://api.openweathermap.org/data/2.5"

# JWT Authentication
SECRET_KEY = os.getenv("SECRET_KEY", "gigshield-secret-key-change-in-production-2024")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 1 week

# Insurance Parameters
WEEKLY_PREMIUM_BASE = 49  # ₹49 base weekly premium
MAX_WEEKLY_PAYOUT = 2000  # ₹2000 max weekly payout
MIN_WEEKLY_PREMIUM = 29   # ₹29 minimum weekly premium
MAX_WEEKLY_PREMIUM = 149  # ₹149 maximum weekly premium

# Disruption Thresholds
EXTREME_HEAT_THRESHOLD = 42      # °C
HEAVY_RAIN_THRESHOLD = 50        # mm/hour
FLOOD_ALERT_THRESHOLD = 100      # mm/day
AQI_SEVERE_THRESHOLD = 300       # AQI index
AQI_HAZARDOUS_THRESHOLD = 400    # AQI index
WIND_SPEED_THRESHOLD = 60        # km/h
VISIBILITY_THRESHOLD = 200       # meters (fog)

# Fraud Detection
FRAUD_SCORE_THRESHOLD = 0.7      # Above this = flagged
MAX_CLAIMS_PER_WEEK = 3          # Maximum claims per worker per week
CLAIM_COOLDOWN_HOURS = 12        # Minimum hours between claims

# Platform Cities
SUPPORTED_CITIES = [
    "Mumbai", "Delhi", "Bangalore", "Hyderabad", "Chennai",
    "Kolkata", "Pune", "Ahmedabad", "Jaipur", "Lucknow",
    "Surat", "Kanpur", "Nagpur", "Indore", "Bhopal"
]

# Gig Platforms
SUPPORTED_PLATFORMS = [
    "Zomato", "Swiggy", "Zepto", "Amazon", "Dunzo",
    "BigBasket", "Blinkit", "Flipkart", "JioMart", "Uber Eats"
]
