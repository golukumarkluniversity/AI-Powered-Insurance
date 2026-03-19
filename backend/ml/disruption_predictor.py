"""
Disruption Prediction Engine for GigShield.

Predicts likelihood of various disruptions based on:
- Weather forecasts
- Historical patterns
- Seasonal trends
- Real-time data
"""
import numpy as np
from datetime import datetime, date, timedelta
from typing import Dict, List, Optional
from ml.risk_model import CITY_RISK_MAP, DEFAULT_CITY_RISK


class DisruptionPredictor:
    """Predicts disruption likelihood for cities."""

    # Monthly disruption probability modifiers (India-specific)
    MONTHLY_PATTERNS = {
        1:  {"rain": 0.10, "heat": 0.05, "pollution": 0.60, "fog": 0.80, "cyclone": 0.05, "flood": 0.05, "storm": 0.10},
        2:  {"rain": 0.10, "heat": 0.10, "pollution": 0.40, "fog": 0.50, "cyclone": 0.05, "flood": 0.05, "storm": 0.10},
        3:  {"rain": 0.10, "heat": 0.40, "pollution": 0.30, "fog": 0.10, "cyclone": 0.05, "flood": 0.05, "storm": 0.15},
        4:  {"rain": 0.15, "heat": 0.70, "pollution": 0.25, "fog": 0.05, "cyclone": 0.10, "flood": 0.10, "storm": 0.20},
        5:  {"rain": 0.20, "heat": 0.85, "pollution": 0.20, "fog": 0.05, "cyclone": 0.25, "flood": 0.15, "storm": 0.30},
        6:  {"rain": 0.65, "heat": 0.60, "pollution": 0.15, "fog": 0.05, "cyclone": 0.30, "flood": 0.40, "storm": 0.40},
        7:  {"rain": 0.85, "heat": 0.40, "pollution": 0.10, "fog": 0.05, "cyclone": 0.15, "flood": 0.65, "storm": 0.50},
        8:  {"rain": 0.85, "heat": 0.35, "pollution": 0.10, "fog": 0.05, "cyclone": 0.10, "flood": 0.60, "storm": 0.45},
        9:  {"rain": 0.70, "heat": 0.40, "pollution": 0.15, "fog": 0.05, "cyclone": 0.15, "flood": 0.50, "storm": 0.35},
        10: {"rain": 0.40, "heat": 0.30, "pollution": 0.55, "fog": 0.10, "cyclone": 0.30, "flood": 0.30, "storm": 0.25},
        11: {"rain": 0.25, "heat": 0.15, "pollution": 0.80, "fog": 0.30, "cyclone": 0.25, "flood": 0.20, "storm": 0.15},
        12: {"rain": 0.10, "heat": 0.05, "pollution": 0.70, "fog": 0.70, "cyclone": 0.10, "flood": 0.10, "storm": 0.10},
    }

    def predict_disruptions(
        self,
        city: str,
        target_date: Optional[date] = None,
        days_ahead: int = 7
    ) -> Dict:
        """
        Predict disruption probabilities for a city over the next week.

        Returns:
            Dict with daily disruption predictions and overall risk.
        """
        if target_date is None:
            target_date = date.today()

        city_profile = CITY_RISK_MAP.get(city, DEFAULT_CITY_RISK)
        predictions = []

        for day_offset in range(days_ahead):
            pred_date = target_date + timedelta(days=day_offset)
            month = pred_date.month
            monthly = self.MONTHLY_PATTERNS.get(month, self.MONTHLY_PATTERNS[1])

            day_prediction = {
                "date": pred_date.isoformat(),
                "day_name": pred_date.strftime("%A"),
                "disruptions": {}
            }

            # Calculate probability for each disruption type
            disruption_probs = {}

            # Heavy rain
            rain_prob = monthly["rain"] * city_profile.get("rain_risk", 0.5)
            if month in city_profile.get("monsoon_months", []):
                rain_prob = min(rain_prob * 1.3, 0.95)
            disruption_probs["heavy_rain"] = round(rain_prob, 3)

            # Extreme heat
            heat_prob = monthly["heat"] * city_profile.get("heat_risk", 0.5)
            if month in city_profile.get("heat_months", []):
                heat_prob = min(heat_prob * 1.3, 0.95)
            disruption_probs["extreme_heat"] = round(heat_prob, 3)

            # Flood
            flood_prob = monthly["flood"] * city_profile.get("flood_risk", 0.4)
            if month in city_profile.get("monsoon_months", []):
                flood_prob = min(flood_prob * 1.4, 0.90)
            disruption_probs["flood"] = round(flood_prob, 3)

            # Severe pollution
            pollution_prob = monthly["pollution"] * city_profile.get("pollution_risk", 0.4)
            disruption_probs["severe_pollution"] = round(pollution_prob, 3)

            # Cyclone
            cyclone_prob = monthly["cyclone"] * city_profile.get("cyclone_risk", 0.2)
            disruption_probs["cyclone"] = round(cyclone_prob, 3)

            # Fog
            fog_prob = monthly.get("fog", 0) * city_profile.get("fog_risk", 0.2)
            disruption_probs["fog"] = round(fog_prob, 3)

            # Storm
            storm_prob = monthly["storm"] * 0.5
            disruption_probs["storm"] = round(storm_prob, 3)

            # Social disruptions (harder to predict - base rate)
            disruption_probs["curfew"] = round(city_profile.get("social_risk", 0.3) * 0.15, 3)
            disruption_probs["strike"] = round(city_profile.get("social_risk", 0.3) * 0.20, 3)

            # Overall daily risk
            max_prob = max(disruption_probs.values())
            avg_prob = np.mean(list(disruption_probs.values()))
            daily_risk = 0.6 * max_prob + 0.4 * avg_prob

            day_prediction["disruptions"] = disruption_probs
            day_prediction["daily_risk"] = round(float(daily_risk), 3)
            day_prediction["risk_level"] = self._prob_to_level(daily_risk)
            day_prediction["top_risks"] = sorted(
                disruption_probs.items(), key=lambda x: x[1], reverse=True
            )[:3]

            predictions.append(day_prediction)

        # Weekly summary
        weekly_risk = float(np.mean([p["daily_risk"] for p in predictions]))
        highest_risk_day = max(predictions, key=lambda p: p["daily_risk"])

        return {
            "city": city,
            "prediction_start": target_date.isoformat(),
            "prediction_days": days_ahead,
            "daily_predictions": predictions,
            "weekly_risk": round(weekly_risk, 3),
            "weekly_risk_level": self._prob_to_level(weekly_risk),
            "highest_risk_day": highest_risk_day["date"],
            "top_weekly_risks": self._aggregate_weekly_risks(predictions)
        }

    def get_disruption_severity(
        self,
        disruption_type: str,
        weather_data: Optional[Dict] = None
    ) -> float:
        """
        Calculate disruption severity based on actual conditions.

        Returns severity score 0-1.
        """
        if not weather_data:
            return 0.5  # Default moderate severity

        severity = 0.0

        if disruption_type == "extreme_heat":
            temp = weather_data.get("temperature", 30)
            if temp >= 48:
                severity = 1.0
            elif temp >= 45:
                severity = 0.85
            elif temp >= 42:
                severity = 0.65
            elif temp >= 40:
                severity = 0.45
            else:
                severity = 0.3

        elif disruption_type == "heavy_rain":
            rainfall = weather_data.get("rainfall", 0)
            if rainfall >= 200:
                severity = 1.0
            elif rainfall >= 100:
                severity = 0.85
            elif rainfall >= 50:
                severity = 0.65
            elif rainfall >= 30:
                severity = 0.45
            else:
                severity = 0.3

        elif disruption_type == "flood":
            rainfall = weather_data.get("rainfall", 0)
            if rainfall >= 200:
                severity = 0.95
            elif rainfall >= 150:
                severity = 0.80
            elif rainfall >= 100:
                severity = 0.65
            else:
                severity = 0.45

        elif disruption_type == "severe_pollution":
            aqi = weather_data.get("aqi", 100)
            if aqi >= 500:
                severity = 1.0
            elif aqi >= 400:
                severity = 0.85
            elif aqi >= 300:
                severity = 0.65
            elif aqi >= 200:
                severity = 0.45
            else:
                severity = 0.3

        elif disruption_type == "cyclone":
            wind_speed = weather_data.get("wind_speed", 0)
            if wind_speed >= 120:
                severity = 1.0
            elif wind_speed >= 90:
                severity = 0.85
            elif wind_speed >= 60:
                severity = 0.65
            else:
                severity = 0.45

        elif disruption_type == "fog":
            visibility = weather_data.get("visibility", 1000)
            if visibility <= 50:
                severity = 1.0
            elif visibility <= 100:
                severity = 0.80
            elif visibility <= 200:
                severity = 0.60
            else:
                severity = 0.35

        elif disruption_type == "storm":
            wind_speed = weather_data.get("wind_speed", 0)
            rainfall = weather_data.get("rainfall", 0)
            severity = min(1.0, (wind_speed / 100) * 0.5 + (rainfall / 100) * 0.5)

        elif disruption_type in ["curfew", "strike", "zone_closure"]:
            severity = 0.70  # Social disruptions are typically high severity

        return round(float(np.clip(severity, 0.0, 1.0)), 2)

    def _prob_to_level(self, prob: float) -> str:
        if prob < 0.2:
            return "low"
        elif prob < 0.4:
            return "moderate"
        elif prob < 0.6:
            return "high"
        else:
            return "very_high"

    def _aggregate_weekly_risks(self, predictions: List[Dict]) -> List[Dict]:
        """Aggregate disruption risks across the week."""
        aggregated = {}
        for pred in predictions:
            for dtype, prob in pred["disruptions"].items():
                if dtype not in aggregated:
                    aggregated[dtype] = []
                aggregated[dtype].append(prob)

        result = []
        for dtype, probs in aggregated.items():
            avg_prob = float(np.mean(probs))
            max_prob = float(np.max(probs))
            result.append({
                "disruption_type": dtype,
                "avg_probability": round(avg_prob, 3),
                "max_probability": round(max_prob, 3),
                "risk_level": self._prob_to_level(avg_prob)
            })

        return sorted(result, key=lambda x: x["avg_probability"], reverse=True)


# Singleton instance
disruption_predictor = DisruptionPredictor()
