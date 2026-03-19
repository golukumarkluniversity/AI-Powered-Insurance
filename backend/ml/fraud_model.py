"""
Intelligent Fraud Detection Engine for GigShield.

Detects fraudulent claims using:
- Anomaly detection in claim patterns
- Location and activity validation
- Duplicate claim prevention
- Behavioral analysis
- Cross-referencing with weather/disruption data
"""
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from config import FRAUD_SCORE_THRESHOLD, MAX_CLAIMS_PER_WEEK, CLAIM_COOLDOWN_HOURS


class FraudDetector:
    """AI-powered fraud detection for insurance claims."""

    def __init__(self):
        # Fraud signal weights
        self.weights = {
            "timing_anomaly": 0.20,
            "frequency_anomaly": 0.20,
            "location_mismatch": 0.20,
            "severity_inconsistency": 0.15,
            "pattern_anomaly": 0.15,
            "duplicate_detection": 0.10
        }
        self.threshold = FRAUD_SCORE_THRESHOLD

    def analyze_claim(
        self,
        claim_data: Dict,
        worker_history: Dict,
        weather_data: Optional[Dict] = None,
        active_disruption: Optional[Dict] = None
    ) -> Dict:
        """
        Comprehensive fraud analysis for a claim.

        Args:
            claim_data: Current claim information
            worker_history: Worker's historical claims and patterns
            weather_data: Current weather conditions at claim location
            active_disruption: Active disruption event data

        Returns:
            Dict with fraud_score, is_flagged, fraud_flags, confidence
        """
        fraud_signals = {}

        # 1. Timing anomaly detection
        fraud_signals["timing_anomaly"] = self._check_timing_anomaly(
            claim_data, worker_history
        )

        # 2. Claim frequency analysis
        fraud_signals["frequency_anomaly"] = self._check_frequency_anomaly(
            worker_history
        )

        # 3. Location validation
        fraud_signals["location_mismatch"] = self._check_location(
            claim_data, worker_history, active_disruption
        )

        # 4. Severity consistency check
        fraud_signals["severity_inconsistency"] = self._check_severity_consistency(
            claim_data, weather_data, active_disruption
        )

        # 5. Pattern anomaly detection
        fraud_signals["pattern_anomaly"] = self._check_pattern_anomaly(
            claim_data, worker_history
        )

        # 6. Duplicate claim detection
        fraud_signals["duplicate_detection"] = self._check_duplicate(
            claim_data, worker_history
        )

        # Calculate weighted fraud score
        fraud_score = sum(
            self.weights[signal] * score
            for signal, score in fraud_signals.items()
        )
        fraud_score = float(np.clip(fraud_score, 0.0, 1.0))

        # Generate human-readable fraud flags
        fraud_flags = self._generate_fraud_flags(fraud_signals)

        # Determine confidence level
        confidence = self._calculate_confidence(fraud_signals)

        return {
            "fraud_score": round(fraud_score, 4),
            "is_flagged": fraud_score >= self.threshold,
            "fraud_flags": fraud_flags,
            "fraud_signals": {k: round(v, 3) for k, v in fraud_signals.items()},
            "confidence": round(confidence, 2),
            "recommendation": self._get_recommendation(fraud_score)
        }

    def _check_timing_anomaly(self, claim_data: Dict, worker_history: Dict) -> float:
        """Check if claim timing is suspicious."""
        score = 0.0

        # Check if claim is during unusual hours (e.g., 2-5 AM)
        claim_hour = claim_data.get("claim_hour", 12)
        if 2 <= claim_hour <= 5:
            score += 0.4

        # Check cooldown period
        last_claim_time = worker_history.get("last_claim_time")
        if last_claim_time:
            if isinstance(last_claim_time, str):
                last_claim_time = datetime.fromisoformat(last_claim_time)
            hours_since_last = (datetime.utcnow() - last_claim_time).total_seconds() / 3600
            if hours_since_last < CLAIM_COOLDOWN_HOURS:
                score += 0.5

        # Claims right at policy start/end
        days_into_policy = claim_data.get("days_into_policy", 3)
        if days_into_policy <= 1:
            score += 0.3
        elif days_into_policy >= 6:
            score += 0.2

        return min(score, 1.0)

    def _check_frequency_anomaly(self, worker_history: Dict) -> float:
        """Check if claim frequency is abnormally high."""
        score = 0.0

        claims_this_week = worker_history.get("claims_this_week", 0)
        claims_this_month = worker_history.get("claims_this_month", 0)
        total_claims = worker_history.get("total_claims", 0)
        total_policies = max(worker_history.get("total_policies", 1), 1)

        # Weekly frequency check
        if claims_this_week >= MAX_CLAIMS_PER_WEEK:
            score += 0.6
        elif claims_this_week >= MAX_CLAIMS_PER_WEEK - 1:
            score += 0.3

        # Monthly frequency check
        if claims_this_month > 8:
            score += 0.3
        elif claims_this_month > 5:
            score += 0.15

        # Claim-to-policy ratio
        claim_ratio = total_claims / total_policies
        if claim_ratio > 3.0:
            score += 0.3
        elif claim_ratio > 2.0:
            score += 0.15

        return min(score, 1.0)

    def _check_location(
        self,
        claim_data: Dict,
        worker_history: Dict,
        active_disruption: Optional[Dict]
    ) -> float:
        """Validate claim location against worker's registered zone and disruption area."""
        score = 0.0

        claim_city = claim_data.get("city", "")
        registered_city = worker_history.get("registered_city", "")

        # City mismatch
        if claim_city and registered_city and claim_city.lower() != registered_city.lower():
            score += 0.8

        # Check if there's actually a disruption in the claimed area
        if active_disruption:
            disruption_city = active_disruption.get("city", "")
            if claim_city.lower() != disruption_city.lower():
                score += 0.6
        elif claim_data.get("trigger_source") == "manual":
            # Manual claims without active disruption are somewhat suspicious
            score += 0.3

        # GPS validation (if coordinates provided)
        worker_lat = claim_data.get("worker_lat")
        worker_lng = claim_data.get("worker_lng")
        if worker_lat and worker_lng:
            # Check if coordinates are within reasonable bounds for the city
            if not self._is_valid_india_coords(worker_lat, worker_lng):
                score += 0.5

        return min(score, 1.0)

    def _check_severity_consistency(
        self,
        claim_data: Dict,
        weather_data: Optional[Dict],
        active_disruption: Optional[Dict]
    ) -> float:
        """Check if claimed severity matches actual conditions."""
        score = 0.0

        claimed_hours = claim_data.get("disruption_hours", 0)
        disruption_type = claim_data.get("disruption_type", "")

        # If weather data available, cross-check
        if weather_data:
            actual_severity = weather_data.get("disruption_severity", 0)
            if actual_severity < 0.3 and claimed_hours > 6:
                score += 0.5  # Minor disruption but claiming many hours
            elif actual_severity < 0.5 and claimed_hours > 8:
                score += 0.4

        # If claiming environmental disruption but no weather data supports it
        env_disruptions = ["extreme_heat", "heavy_rain", "flood", "severe_pollution", "cyclone", "fog", "storm"]
        if disruption_type in env_disruptions and not active_disruption:
            score += 0.4

        # Unrealistic hours claimed
        if claimed_hours > 12:
            score += 0.4
        elif claimed_hours > 10:
            score += 0.2

        return min(score, 1.0)

    def _check_pattern_anomaly(self, claim_data: Dict, worker_history: Dict) -> float:
        """Detect unusual patterns in claim behavior."""
        score = 0.0

        # Always claims on same day of week
        claim_days = worker_history.get("claim_days_of_week", [])
        if len(claim_days) > 3:
            unique_days = len(set(claim_days))
            if unique_days <= 2:
                score += 0.4  # Always claims on same days

        # Always claims same disruption type
        disruption_types = worker_history.get("disruption_types", [])
        if len(disruption_types) > 3:
            unique_types = len(set(disruption_types))
            if unique_types == 1:
                score += 0.3

        # Claims always at max amount
        claim_amounts = worker_history.get("claim_amounts", [])
        if len(claim_amounts) > 2:
            max_amount = max(claim_amounts)
            near_max_count = sum(1 for a in claim_amounts if a > max_amount * 0.9)
            if near_max_count / len(claim_amounts) > 0.8:
                score += 0.4

        return min(score, 1.0)

    def _check_duplicate(self, claim_data: Dict, worker_history: Dict) -> float:
        """Check for duplicate or near-duplicate claims."""
        score = 0.0

        recent_claims = worker_history.get("recent_claims", [])
        current_type = claim_data.get("disruption_type", "")
        current_date = claim_data.get("disruption_start", "")

        for past_claim in recent_claims:
            # Same disruption type on same day
            if (past_claim.get("disruption_type") == current_type and
                past_claim.get("disruption_date") == current_date):
                score += 0.8
                break

            # Same type within cooldown period
            if past_claim.get("disruption_type") == current_type:
                past_date = past_claim.get("disruption_date")
                if past_date and current_date:
                    try:
                        if isinstance(past_date, str):
                            past_dt = datetime.fromisoformat(past_date)
                        else:
                            past_dt = past_date
                        if isinstance(current_date, str):
                            curr_dt = datetime.fromisoformat(current_date)
                        else:
                            curr_dt = current_date
                        diff_hours = abs((curr_dt - past_dt).total_seconds() / 3600)
                        if diff_hours < CLAIM_COOLDOWN_HOURS:
                            score += 0.6
                    except (ValueError, TypeError):
                        pass

        return min(score, 1.0)

    def _is_valid_india_coords(self, lat: float, lng: float) -> bool:
        """Check if coordinates are within India's bounding box."""
        return 6.0 <= lat <= 37.0 and 68.0 <= lng <= 97.5

    def _generate_fraud_flags(self, signals: Dict) -> List[str]:
        """Generate human-readable fraud flags from signals."""
        flags = []
        
        if signals.get("timing_anomaly", 0) > 0.5:
            flags.append("Suspicious claim timing detected")
        if signals.get("frequency_anomaly", 0) > 0.5:
            flags.append("Abnormally high claim frequency")
        if signals.get("location_mismatch", 0) > 0.5:
            flags.append("Location does not match registered zone")
        if signals.get("severity_inconsistency", 0) > 0.5:
            flags.append("Claimed severity inconsistent with actual conditions")
        if signals.get("pattern_anomaly", 0) > 0.5:
            flags.append("Unusual claim pattern detected")
        if signals.get("duplicate_detection", 0) > 0.5:
            flags.append("Potential duplicate claim")
        
        return flags

    def _calculate_confidence(self, signals: Dict) -> float:
        """Calculate confidence level of fraud detection."""
        # Higher confidence when multiple signals agree
        high_signals = sum(1 for v in signals.values() if v > 0.5)
        total_signals = len(signals)
        
        if high_signals >= 4:
            return 0.95
        elif high_signals >= 3:
            return 0.85
        elif high_signals >= 2:
            return 0.70
        elif high_signals >= 1:
            return 0.55
        else:
            return 0.40

    def _get_recommendation(self, fraud_score: float) -> str:
        """Get action recommendation based on fraud score."""
        if fraud_score >= 0.85:
            return "REJECT - High probability of fraud. Manual review required."
        elif fraud_score >= 0.70:
            return "FLAG - Moderate fraud indicators. Requires investigation."
        elif fraud_score >= 0.50:
            return "REVIEW - Some anomalies detected. Spot check recommended."
        elif fraud_score >= 0.30:
            return "MONITOR - Minor flags. Continue monitoring."
        else:
            return "APPROVE - Low fraud risk. Auto-approval eligible."


# Singleton instance
fraud_detector = FraudDetector()
