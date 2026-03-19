"""
Dynamic Premium Calculation Service for GigShield.

Calculates weekly premiums using AI-powered risk assessment:
- Base premium for the worker segment
- City-specific risk multipliers
- Seasonal adjustments (monsoon, heat waves, pollution season)
- Loyalty discounts for continuous subscribers
- Claims history adjustments
"""
from typing import Dict, Optional, List
from datetime import date, datetime
from config import (
    WEEKLY_PREMIUM_BASE, MAX_WEEKLY_PAYOUT,
    MIN_WEEKLY_PREMIUM, MAX_WEEKLY_PREMIUM
)
from ml.risk_model import risk_engine


class PremiumCalculator:
    """AI-powered dynamic weekly premium calculator."""

    # Coverage limits based on risk level
    PAYOUT_CAPS = {
        "low": 2500,       # ₹2500 max weekly payout
        "medium": 2000,    # ₹2000
        "high": 1800,      # ₹1800
        "very_high": 1500  # ₹1500
    }

    # Disruption-specific payout percentages (of daily earnings)
    DISRUPTION_PAYOUT_PCT = {
        "extreme_heat": {
            "low": 0.40, "moderate": 0.60, "high": 0.80, "severe": 1.00
        },
        "heavy_rain": {
            "low": 0.30, "moderate": 0.55, "high": 0.75, "severe": 0.90
        },
        "flood": {
            "low": 0.50, "moderate": 0.70, "high": 0.90, "severe": 1.00
        },
        "severe_pollution": {
            "low": 0.30, "moderate": 0.50, "high": 0.70, "severe": 0.85
        },
        "cyclone": {
            "low": 0.60, "moderate": 0.80, "high": 0.95, "severe": 1.00
        },
        "fog": {
            "low": 0.25, "moderate": 0.45, "high": 0.65, "severe": 0.80
        },
        "storm": {
            "low": 0.40, "moderate": 0.65, "high": 0.85, "severe": 1.00
        },
        "curfew": {
            "low": 0.50, "moderate": 0.70, "high": 0.90, "severe": 1.00
        },
        "strike": {
            "low": 0.40, "moderate": 0.60, "high": 0.80, "severe": 0.95
        },
        "zone_closure": {
            "low": 0.45, "moderate": 0.65, "high": 0.85, "severe": 0.95
        }
    }

    def calculate_premium(
        self,
        worker_data: Dict,
        weeks_subscribed: int = 0,
        claims_last_4_weeks: int = 0,
        reference_date: Optional[date] = None
    ) -> Dict:
        """
        Calculate personalized weekly premium for a gig worker.

        Args:
            worker_data: Worker profile data
            weeks_subscribed: Number of weeks continuously subscribed
            claims_last_4_weeks: Number of claims in last 4 weeks

        Returns:
            Detailed premium breakdown dict
        """
        if reference_date is None:
            reference_date = date.today()

        # Get AI risk assessment
        risk_result = risk_engine.calculate_risk_score(
            city=worker_data.get("city", "Delhi"),
            platform=worker_data.get("platform", "Zomato"),
            vehicle_type=worker_data.get("vehicle_type", "two_wheeler"),
            avg_daily_hours=worker_data.get("avg_daily_hours", 8.0),
            working_days_per_week=worker_data.get("working_days_per_week", 6),
            experience_months=worker_data.get("experience_months", 6),
            zone=worker_data.get("zone"),
            reference_date=reference_date
        )

        risk_score = risk_result["risk_score"]
        risk_level = risk_result["risk_level"]
        city_multiplier = risk_result["city_multiplier"]
        seasonal_multiplier = risk_result["seasonal_multiplier"]

        # 1. Base premium
        base_premium = WEEKLY_PREMIUM_BASE

        # 2. Risk multiplier (based on AI risk score)
        risk_multiplier = self._risk_to_multiplier(risk_score)

        # 3. Earnings-adjusted multiplier (higher earners pay slightly more)
        weekly_earnings = worker_data.get("avg_weekly_earnings", 3000)
        earnings_factor = min(1.3, max(0.8, weekly_earnings / 3000))

        # 4. Loyalty discount (reward continuous subscribers)
        loyalty_discount = self._calculate_loyalty_discount(weeks_subscribed)

        # 5. Claims adjustment (more claims = slightly higher premium)
        claims_surcharge = self._calculate_claims_surcharge(claims_last_4_weeks)

        # Calculate final premium
        raw_premium = (
            base_premium *
            risk_multiplier *
            city_multiplier *
            seasonal_multiplier *
            earnings_factor *
            (1 + claims_surcharge) *
            (1 - loyalty_discount)
        )

        # Clamp to min/max
        final_premium = round(max(MIN_WEEKLY_PREMIUM, min(MAX_WEEKLY_PREMIUM, raw_premium)))

        # Calculate max payout
        max_payout = self.PAYOUT_CAPS.get(risk_level, MAX_WEEKLY_PAYOUT)

        # Covered disruptions
        disruptions_covered = list(self.DISRUPTION_PAYOUT_PCT.keys())

        return {
            "base_premium": base_premium,
            "risk_multiplier": round(risk_multiplier, 2),
            "city_multiplier": round(city_multiplier, 2),
            "seasonal_multiplier": round(seasonal_multiplier, 2),
            "earnings_factor": round(earnings_factor, 2),
            "loyalty_discount": round(loyalty_discount, 2),
            "claims_surcharge": round(claims_surcharge, 2),
            "final_premium": final_premium,
            "max_payout": max_payout,
            "coverage_period": "weekly",
            "disruptions_covered": disruptions_covered,
            "risk_breakdown": {
                "risk_score": risk_score,
                "risk_level": risk_level,
                "risk_factors": risk_result["risk_factors"]
            },
            "value_metrics": {
                "premium_to_earnings_ratio": round(final_premium / weekly_earnings * 100, 2),
                "max_roi": round(max_payout / final_premium, 1),
                "daily_cost": round(final_premium / 7, 1)
            }
        }

    def calculate_payout(
        self,
        worker_data: Dict,
        disruption_type: str,
        disruption_severity: float,
        disruption_hours: float,
        max_payout: float
    ) -> Dict:
        """
        Calculate payout for a specific disruption event.

        Args:
            worker_data: Worker profile
            disruption_type: Type of disruption
            disruption_severity: Severity 0-1
            disruption_hours: Hours of lost work
            max_payout: Maximum payout from policy

        Returns:
            Payout breakdown dict
        """
        # Calculate daily earnings
        weekly_earnings = worker_data.get("avg_weekly_earnings", 3000)
        daily_hours = worker_data.get("avg_daily_hours", 8)
        hourly_rate = weekly_earnings / (worker_data.get("working_days_per_week", 6) * daily_hours)

        # Income lost
        estimated_income_loss = hourly_rate * disruption_hours

        # Severity category
        if disruption_severity >= 0.8:
            severity_cat = "severe"
        elif disruption_severity >= 0.6:
            severity_cat = "high"
        elif disruption_severity >= 0.4:
            severity_cat = "moderate"
        else:
            severity_cat = "low"

        # Get payout percentage for this disruption type and severity
        payout_pcts = self.DISRUPTION_PAYOUT_PCT.get(
            disruption_type,
            {"low": 0.30, "moderate": 0.50, "high": 0.70, "severe": 0.85}
        )
        payout_pct = payout_pcts.get(severity_cat, 0.50)

        # Calculate payout amount
        payout_amount = estimated_income_loss * payout_pct
        payout_amount = min(payout_amount, max_payout)
        payout_amount = round(max(payout_amount, 0), 2)

        return {
            "estimated_income_loss": round(estimated_income_loss, 2),
            "hourly_rate": round(hourly_rate, 2),
            "disruption_hours": disruption_hours,
            "severity_category": severity_cat,
            "payout_percentage": round(payout_pct * 100, 1),
            "calculated_payout": payout_amount,
            "max_payout": max_payout,
            "capped": payout_amount >= max_payout
        }

    def _risk_to_multiplier(self, risk_score: float) -> float:
        """Convert risk score to premium multiplier."""
        if risk_score < 0.3:
            return 0.85
        elif risk_score < 0.45:
            return 0.95
        elif risk_score < 0.55:
            return 1.00
        elif risk_score < 0.65:
            return 1.10
        elif risk_score < 0.75:
            return 1.25
        elif risk_score < 0.85:
            return 1.40
        else:
            return 1.55

    def _calculate_loyalty_discount(self, weeks_subscribed: int) -> float:
        """Calculate loyalty discount based on subscription tenure."""
        if weeks_subscribed >= 52:    # 1 year
            return 0.20
        elif weeks_subscribed >= 26:  # 6 months
            return 0.15
        elif weeks_subscribed >= 12:  # 3 months
            return 0.10
        elif weeks_subscribed >= 4:   # 1 month
            return 0.05
        return 0.0

    def _calculate_claims_surcharge(self, claims_last_4_weeks: int) -> float:
        """Calculate premium surcharge based on recent claims."""
        if claims_last_4_weeks >= 8:
            return 0.20
        elif claims_last_4_weeks >= 5:
            return 0.12
        elif claims_last_4_weeks >= 3:
            return 0.05
        return 0.0


# Singleton instance
premium_calculator = PremiumCalculator()
