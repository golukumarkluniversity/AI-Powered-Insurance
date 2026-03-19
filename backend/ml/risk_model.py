"""
AI-Powered Risk Assessment Engine for GigShield.

Calculates risk scores for gig workers based on:
- City-level weather risk (historical disruption frequency)
- Platform risk (delivery model exposure)
- Vehicle type exposure
- Working hours & patterns
- Zone-level micro risk factors
- Seasonal risk adjustments
"""
import numpy as np
from datetime import datetime, date
from typing import Dict, List, Optional, Tuple


# ─── City Risk Profiles ─────────────────────────────────────────────────────
# Based on historical weather patterns, flood risk, pollution levels, social factors

CITY_RISK_MAP = {
    "Mumbai": {
        "base_risk": 0.72,
        "flood_risk": 0.85,
        "heat_risk": 0.55,
        "rain_risk": 0.90,
        "pollution_risk": 0.45,
        "social_risk": 0.40,
        "cyclone_risk": 0.60,
        "monsoon_months": [6, 7, 8, 9],
        "heat_months": [3, 4, 5],
        "multiplier": 1.35
    },
    "Delhi": {
        "base_risk": 0.70,
        "flood_risk": 0.40,
        "heat_risk": 0.90,
        "rain_risk": 0.50,
        "pollution_risk": 0.95,
        "social_risk": 0.55,
        "cyclone_risk": 0.05,
        "fog_risk": 0.80,
        "monsoon_months": [7, 8, 9],
        "heat_months": [4, 5, 6],
        "multiplier": 1.40
    },
    "Bangalore": {
        "base_risk": 0.50,
        "flood_risk": 0.55,
        "heat_risk": 0.35,
        "rain_risk": 0.65,
        "pollution_risk": 0.30,
        "social_risk": 0.25,
        "cyclone_risk": 0.10,
        "monsoon_months": [6, 7, 8, 9, 10],
        "heat_months": [3, 4, 5],
        "multiplier": 1.10
    },
    "Hyderabad": {
        "base_risk": 0.55,
        "flood_risk": 0.60,
        "heat_risk": 0.75,
        "rain_risk": 0.60,
        "pollution_risk": 0.35,
        "social_risk": 0.30,
        "cyclone_risk": 0.35,
        "monsoon_months": [6, 7, 8, 9],
        "heat_months": [3, 4, 5],
        "multiplier": 1.15
    },
    "Chennai": {
        "base_risk": 0.68,
        "flood_risk": 0.80,
        "heat_risk": 0.70,
        "rain_risk": 0.75,
        "pollution_risk": 0.35,
        "social_risk": 0.35,
        "cyclone_risk": 0.70,
        "monsoon_months": [10, 11, 12],
        "heat_months": [4, 5, 6],
        "multiplier": 1.30
    },
    "Kolkata": {
        "base_risk": 0.65,
        "flood_risk": 0.70,
        "heat_risk": 0.65,
        "rain_risk": 0.75,
        "pollution_risk": 0.60,
        "social_risk": 0.50,
        "cyclone_risk": 0.55,
        "monsoon_months": [6, 7, 8, 9],
        "heat_months": [4, 5, 6],
        "multiplier": 1.25
    },
    "Pune": {
        "base_risk": 0.48,
        "flood_risk": 0.50,
        "heat_risk": 0.45,
        "rain_risk": 0.60,
        "pollution_risk": 0.30,
        "social_risk": 0.25,
        "cyclone_risk": 0.15,
        "monsoon_months": [6, 7, 8, 9],
        "heat_months": [3, 4, 5],
        "multiplier": 1.05
    },
    "Ahmedabad": {
        "base_risk": 0.58,
        "flood_risk": 0.40,
        "heat_risk": 0.85,
        "rain_risk": 0.45,
        "pollution_risk": 0.45,
        "social_risk": 0.40,
        "cyclone_risk": 0.35,
        "monsoon_months": [7, 8, 9],
        "heat_months": [3, 4, 5, 6],
        "multiplier": 1.20
    },
    "Jaipur": {
        "base_risk": 0.52,
        "flood_risk": 0.30,
        "heat_risk": 0.90,
        "rain_risk": 0.35,
        "pollution_risk": 0.40,
        "social_risk": 0.30,
        "cyclone_risk": 0.05,
        "monsoon_months": [7, 8, 9],
        "heat_months": [4, 5, 6],
        "multiplier": 1.15
    },
    "Lucknow": {
        "base_risk": 0.55,
        "flood_risk": 0.45,
        "heat_risk": 0.80,
        "rain_risk": 0.50,
        "pollution_risk": 0.70,
        "social_risk": 0.35,
        "cyclone_risk": 0.05,
        "fog_risk": 0.65,
        "monsoon_months": [7, 8, 9],
        "heat_months": [4, 5, 6],
        "multiplier": 1.18
    },
    "Surat": {
        "base_risk": 0.54,
        "flood_risk": 0.65,
        "heat_risk": 0.60,
        "rain_risk": 0.55,
        "pollution_risk": 0.35,
        "social_risk": 0.25,
        "cyclone_risk": 0.30,
        "monsoon_months": [6, 7, 8, 9],
        "heat_months": [3, 4, 5],
        "multiplier": 1.12
    },
    "Kanpur": {
        "base_risk": 0.53,
        "flood_risk": 0.40,
        "heat_risk": 0.80,
        "rain_risk": 0.45,
        "pollution_risk": 0.75,
        "social_risk": 0.40,
        "cyclone_risk": 0.05,
        "monsoon_months": [7, 8, 9],
        "heat_months": [4, 5, 6],
        "multiplier": 1.15
    },
    "Nagpur": {
        "base_risk": 0.50,
        "flood_risk": 0.35,
        "heat_risk": 0.85,
        "rain_risk": 0.50,
        "pollution_risk": 0.40,
        "social_risk": 0.30,
        "cyclone_risk": 0.10,
        "monsoon_months": [6, 7, 8, 9],
        "heat_months": [3, 4, 5],
        "multiplier": 1.10
    },
    "Indore": {
        "base_risk": 0.45,
        "flood_risk": 0.30,
        "heat_risk": 0.70,
        "rain_risk": 0.45,
        "pollution_risk": 0.35,
        "social_risk": 0.25,
        "cyclone_risk": 0.05,
        "monsoon_months": [7, 8, 9],
        "heat_months": [4, 5, 6],
        "multiplier": 1.05
    },
    "Bhopal": {
        "base_risk": 0.47,
        "flood_risk": 0.35,
        "heat_risk": 0.75,
        "rain_risk": 0.50,
        "pollution_risk": 0.40,
        "social_risk": 0.30,
        "cyclone_risk": 0.05,
        "monsoon_months": [7, 8, 9],
        "heat_months": [4, 5, 6],
        "multiplier": 1.08
    }
}

# Default for unknown cities
DEFAULT_CITY_RISK = {
    "base_risk": 0.50,
    "flood_risk": 0.40,
    "heat_risk": 0.50,
    "rain_risk": 0.50,
    "pollution_risk": 0.40,
    "social_risk": 0.30,
    "cyclone_risk": 0.20,
    "monsoon_months": [7, 8, 9],
    "heat_months": [4, 5, 6],
    "multiplier": 1.10
}

# Platform exposure factors (how much outdoor exposure)
PLATFORM_RISK = {
    "Zomato": {"exposure": 0.80, "peak_risk": 0.75, "demand_volatility": 0.65},
    "Swiggy": {"exposure": 0.80, "peak_risk": 0.75, "demand_volatility": 0.65},
    "Zepto": {"exposure": 0.85, "peak_risk": 0.70, "demand_volatility": 0.60},
    "Amazon": {"exposure": 0.75, "peak_risk": 0.60, "demand_volatility": 0.50},
    "Dunzo": {"exposure": 0.85, "peak_risk": 0.80, "demand_volatility": 0.70},
    "BigBasket": {"exposure": 0.70, "peak_risk": 0.55, "demand_volatility": 0.45},
    "Blinkit": {"exposure": 0.85, "peak_risk": 0.70, "demand_volatility": 0.60},
    "Flipkart": {"exposure": 0.65, "peak_risk": 0.55, "demand_volatility": 0.45},
    "JioMart": {"exposure": 0.70, "peak_risk": 0.55, "demand_volatility": 0.50},
    "Uber Eats": {"exposure": 0.80, "peak_risk": 0.75, "demand_volatility": 0.65}
}

DEFAULT_PLATFORM_RISK = {"exposure": 0.75, "peak_risk": 0.65, "demand_volatility": 0.55}

# Vehicle type risk factor
VEHICLE_RISK = {
    "two_wheeler": 0.80,   # Most exposed to weather
    "bicycle": 0.90,        # Highest exposure
    "on_foot": 0.95         # Most vulnerable
}


class RiskEngine:
    """AI Risk Assessment Engine for gig worker insurance."""

    def __init__(self):
        self.weights = {
            "city_weather": 0.30,
            "platform_exposure": 0.15,
            "vehicle_type": 0.10,
            "seasonal": 0.20,
            "working_pattern": 0.15,
            "experience": 0.10
        }

    def calculate_risk_score(
        self,
        city: str,
        platform: str,
        vehicle_type: str,
        avg_daily_hours: float,
        working_days_per_week: int,
        experience_months: int,
        zone: Optional[str] = None,
        reference_date: Optional[date] = None
    ) -> Dict:
        """
        Calculate comprehensive risk score for a gig worker.
        
        Returns dict with:
        - risk_score (0-1)
        - risk_level (low/medium/high/very_high)
        - risk_factors (detailed breakdown)
        - city_multiplier
        - seasonal_multiplier
        """
        if reference_date is None:
            reference_date = date.today()

        current_month = reference_date.month

        # 1. City weather risk
        city_profile = CITY_RISK_MAP.get(city, DEFAULT_CITY_RISK)
        city_risk = city_profile["base_risk"]

        # 2. Platform exposure risk
        platform_profile = PLATFORM_RISK.get(platform, DEFAULT_PLATFORM_RISK)
        platform_risk = (
            platform_profile["exposure"] * 0.5 +
            platform_profile["peak_risk"] * 0.3 +
            platform_profile["demand_volatility"] * 0.2
        )

        # 3. Vehicle type risk
        vehicle_risk = VEHICLE_RISK.get(vehicle_type, 0.80)

        # 4. Seasonal risk
        seasonal_risk = self._calculate_seasonal_risk(city_profile, current_month)

        # 5. Working pattern risk (more hours + more days = more exposure)
        hours_factor = min(avg_daily_hours / 12.0, 1.0)
        days_factor = working_days_per_week / 7.0
        working_risk = (hours_factor * 0.6 + days_factor * 0.4)

        # 6. Experience factor (less experience = higher risk)
        experience_risk = max(0.3, 1.0 - (experience_months / 48.0))

        # Weighted composite score
        risk_score = (
            self.weights["city_weather"] * city_risk +
            self.weights["platform_exposure"] * platform_risk +
            self.weights["vehicle_type"] * vehicle_risk +
            self.weights["seasonal"] * seasonal_risk +
            self.weights["working_pattern"] * working_risk +
            self.weights["experience"] * experience_risk
        )

        # Normalize to 0-1
        risk_score = np.clip(risk_score, 0.0, 1.0)

        # Determine risk level
        risk_level = self._score_to_level(risk_score)

        # Calculate multipliers
        city_multiplier = city_profile.get("multiplier", 1.10)
        seasonal_multiplier = self._get_seasonal_multiplier(seasonal_risk)

        # Identify top risk factors
        risk_factors = {
            "city_weather_risk": round(city_risk, 3),
            "platform_exposure_risk": round(platform_risk, 3),
            "vehicle_risk": round(vehicle_risk, 3),
            "seasonal_risk": round(seasonal_risk, 3),
            "working_pattern_risk": round(working_risk, 3),
            "experience_risk": round(experience_risk, 3),
            "top_risks": self._identify_top_risks(city_profile, current_month),
            "monsoon_active": current_month in city_profile.get("monsoon_months", []),
            "heat_season": current_month in city_profile.get("heat_months", [])
        }

        return {
            "risk_score": round(float(risk_score), 4),
            "risk_level": risk_level,
            "risk_factors": risk_factors,
            "city_multiplier": city_multiplier,
            "seasonal_multiplier": round(seasonal_multiplier, 2)
        }

    def _calculate_seasonal_risk(self, city_profile: Dict, month: int) -> float:
        """Calculate seasonal risk based on month and city weather patterns."""
        seasonal_risk = 0.3  # Base

        if month in city_profile.get("monsoon_months", []):
            seasonal_risk += 0.35
            # Peak monsoon months have higher risk
            monsoon = city_profile.get("monsoon_months", [])
            if len(monsoon) > 2 and month in monsoon[1:-1]:
                seasonal_risk += 0.15

        if month in city_profile.get("heat_months", []):
            seasonal_risk += 0.25

        # Winter fog risk (Dec-Jan)
        if month in [12, 1] and city_profile.get("fog_risk", 0) > 0.5:
            seasonal_risk += 0.20

        # Pollution season (Oct-Nov for North India)
        if month in [10, 11] and city_profile.get("pollution_risk", 0) > 0.6:
            seasonal_risk += 0.20

        return min(seasonal_risk, 1.0)

    def _get_seasonal_multiplier(self, seasonal_risk: float) -> float:
        """Convert seasonal risk to premium multiplier."""
        if seasonal_risk < 0.3:
            return 0.90
        elif seasonal_risk < 0.5:
            return 1.00
        elif seasonal_risk < 0.7:
            return 1.15
        elif seasonal_risk < 0.85:
            return 1.30
        else:
            return 1.45

    def _score_to_level(self, score: float) -> str:
        """Convert risk score to risk level."""
        if score < 0.35:
            return "low"
        elif score < 0.55:
            return "medium"
        elif score < 0.75:
            return "high"
        else:
            return "very_high"

    def _identify_top_risks(self, city_profile: Dict, month: int) -> List[str]:
        """Identify the top risk factors for a city in given month."""
        risks = []
        
        if month in city_profile.get("monsoon_months", []):
            risks.append("Heavy rainfall & flooding")
        if month in city_profile.get("heat_months", []):
            risks.append("Extreme heat conditions")
        if city_profile.get("pollution_risk", 0) > 0.6 and month in [10, 11, 12, 1]:
            risks.append("Severe air pollution")
        if city_profile.get("cyclone_risk", 0) > 0.4 and month in [5, 6, 10, 11]:
            risks.append("Cyclone risk")
        if city_profile.get("fog_risk", 0) > 0.5 and month in [12, 1]:
            risks.append("Dense fog conditions")
        if city_profile.get("flood_risk", 0) > 0.6:
            risks.append("Flood-prone area")

        return risks[:4]  # Return top 4

    def assess_risk(self, worker_data: Dict) -> Dict:
        """
        Full risk assessment with detailed breakdown.
        Wrapper around calculate_risk_score that returns a richer response.
        """
        result = self.calculate_risk_score(
            city=worker_data.get("city", "Mumbai"),
            platform=worker_data.get("platform", "Zomato"),
            vehicle_type=worker_data.get("vehicle_type", "two_wheeler"),
            avg_daily_hours=worker_data.get("avg_daily_hours", 8),
            working_days_per_week=worker_data.get("working_days_per_week", 6),
            experience_months=worker_data.get("experience_months", 6),
            zone=worker_data.get("zone")
        )

        # Build factor breakdown for UI
        factors = {}
        rf = result["risk_factors"]
        factors["city_weather"] = rf.get("city_weather_risk", 0)
        factors["platform_exposure"] = rf.get("platform_exposure_risk", 0)
        factors["vehicle_type"] = rf.get("vehicle_risk", 0)
        factors["seasonal"] = rf.get("seasonal_risk", 0)
        factors["working_pattern"] = rf.get("working_pattern_risk", 0)
        factors["experience"] = rf.get("experience_risk", 0)

        # Seasonal risks
        seasonal_risks = rf.get("top_risks", [])

        # Recommendations
        recommendations = []
        if rf.get("seasonal_risk", 0) > 0.5:
            recommendations.append("High seasonal risk detected — consider reduced hours during peak disruption months")
        if rf.get("city_weather_risk", 0) > 0.6:
            recommendations.append("Your city has high weather risk — ensure parametric coverage is active")
        if rf.get("working_pattern_risk", 0) > 0.6:
            recommendations.append("Long working hours increase your exposure — take breaks during extreme conditions")
        if rf.get("experience_risk", 0) > 0.6:
            recommendations.append("Building more experience helps reduce risk and premiums over time")
        if not recommendations:
            recommendations = [
                "Monitor weather alerts in your city",
                "Keep your profile updated for accurate risk assessment",
                "Consider adjusting work hours during extreme weather"
            ]

        return {
            "composite_score": result["risk_score"],
            "risk_score": result["risk_score"],
            "risk_level": result["risk_level"],
            "factors": factors,
            "seasonal_risks": seasonal_risks,
            "recommendations": recommendations,
            "city_multiplier": result["city_multiplier"],
            "seasonal_multiplier": result["seasonal_multiplier"]
        }

    def update_risk_from_claims(
        self,
        current_risk_score: float,
        claims_last_month: int,
        approved_claims_ratio: float
    ) -> float:
        """
        Dynamically adjust risk score based on claim history.
        Workers with more approved claims are in higher-risk situations.
        """
        claim_adjustment = 0.0
        if claims_last_month >= 4:
            claim_adjustment = 0.10
        elif claims_last_month >= 2:
            claim_adjustment = 0.05
        
        # If most claims were approved, risk was real
        if approved_claims_ratio > 0.8:
            claim_adjustment *= 1.2
        
        new_score = current_risk_score + claim_adjustment
        return float(np.clip(new_score, 0.0, 1.0))


# Singleton instance
risk_engine = RiskEngine()
