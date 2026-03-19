"""
Parametric Trigger Monitoring Service for GigShield.

Monitors real-time weather and environmental conditions to:
- Detect disruption events automatically
- Initiate claims for affected workers
- Track active disruptions
"""
import asyncio
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from models.database import (
    Worker, Policy, Claim, DisruptionEvent, WeatherLog,
    SessionLocal
)
from services.weather_service import weather_service
from ml.disruption_predictor import disruption_predictor
from config import SUPPORTED_CITIES


class TriggerMonitor:
    """Real-time parametric trigger monitoring system."""

    def __init__(self):
        self.active_disruptions: Dict[str, Dict] = {}
        self.monitoring = False

    async def check_all_cities(self) -> List[Dict]:
        """
        Check weather conditions across all supported cities.
        Returns list of detected disruptions.
        """
        detected_disruptions = []

        for city in SUPPORTED_CITIES:
            try:
                # Fetch current weather
                weather_data = await weather_service.get_current_weather(city)

                # Detect disruptions
                disruption_result = weather_service.detect_disruption(weather_data)

                # Log weather data
                self._log_weather(city, weather_data, disruption_result)

                if disruption_result["is_disruption"]:
                    primary = disruption_result["primary_disruption"]

                    # Get severity from predictor
                    severity = disruption_predictor.get_disruption_severity(
                        primary["type"],
                        weather_data
                    )

                    disruption_info = {
                        "city": city,
                        "disruption_type": primary["type"],
                        "severity": max(severity, primary["severity"]),
                        "description": primary["description"],
                        "weather_data": weather_data,
                        "all_disruptions": disruption_result["all_disruptions"],
                        "detected_at": datetime.utcnow().isoformat()
                    }

                    detected_disruptions.append(disruption_info)

                    # Create or update active disruption
                    await self._handle_disruption(city, disruption_info)

            except Exception as e:
                print(f"Error checking {city}: {str(e)}")

        return detected_disruptions

    async def check_city(self, city: str) -> Dict:
        """Check weather and disruptions for a specific city."""
        weather_data = await weather_service.get_current_weather(city)
        disruption_result = weather_service.detect_disruption(weather_data)

        self._log_weather(city, weather_data, disruption_result)

        result = {
            "city": city,
            "weather": weather_data,
            "disruption": disruption_result,
            "checked_at": datetime.utcnow().isoformat()
        }

        if disruption_result["is_disruption"]:
            primary = disruption_result["primary_disruption"]
            severity = disruption_predictor.get_disruption_severity(
                primary["type"], weather_data
            )
            result["severity"] = max(severity, primary["severity"])

            disruption_info = {
                "city": city,
                "disruption_type": primary["type"],
                "severity": result["severity"],
                "description": primary["description"],
                "weather_data": weather_data,
                "detected_at": datetime.utcnow().isoformat()
            }
            await self._handle_disruption(city, disruption_info)

        return result

    async def _handle_disruption(self, city: str, disruption_info: Dict):
        """Handle a detected disruption - create event and auto-initiate claims."""
        db = SessionLocal()
        try:
            event_id = f"EVT-{city[:3].upper()}-{uuid.uuid4().hex[:8].upper()}"

            # Create disruption event
            event = DisruptionEvent(
                event_id=event_id,
                disruption_type=disruption_info["disruption_type"],
                city=city,
                severity=disruption_info["severity"],
                description=disruption_info["description"],
                weather_data=disruption_info.get("weather_data"),
                started_at=datetime.utcnow(),
                detected_at=datetime.utcnow(),
                is_active=True
            )
            db.add(event)
            db.commit()

            # Track active disruption
            self.active_disruptions[f"{city}_{disruption_info['disruption_type']}"] = {
                "event_id": event_id,
                "city": city,
                "type": disruption_info["disruption_type"],
                "severity": disruption_info["severity"],
                "started_at": datetime.utcnow(),
                "weather_data": disruption_info.get("weather_data")
            }

            # Auto-initiate claims for affected workers
            affected_count = await self._auto_initiate_claims(
                db, city, disruption_info, event_id
            )

            # Update event with affected count
            event.estimated_workers_affected = affected_count
            db.commit()

        except Exception as e:
            db.rollback()
            print(f"Error handling disruption: {str(e)}")
        finally:
            db.close()

    async def _auto_initiate_claims(
        self,
        db: Session,
        city: str,
        disruption_info: Dict,
        event_id: str
    ) -> int:
        """Auto-initiate claims for all workers with active policies in affected city."""
        today = datetime.utcnow().date()

        # Find workers with active policies in the affected city
        active_policies = db.query(Policy).join(Worker).filter(
            Worker.city == city,
            Worker.status == "active",
            Policy.status == "active",
            Policy.start_date <= today,
            Policy.end_date >= today
        ).all()

        claims_created = 0
        severity = disruption_info["severity"]

        for policy in active_policies:
            worker = policy.worker

            # Check if claim already exists for this disruption type today
            existing_claim = db.query(Claim).filter(
                Claim.worker_id == worker.id,
                Claim.disruption_type == disruption_info["disruption_type"],
                Claim.created_at >= datetime.utcnow().replace(hour=0, minute=0, second=0)
            ).first()

            if existing_claim:
                continue

            # Calculate estimated hours lost based on severity
            if severity >= 0.8:
                estimated_hours = min(worker.avg_daily_hours, 10)
            elif severity >= 0.6:
                estimated_hours = worker.avg_daily_hours * 0.7
            elif severity >= 0.4:
                estimated_hours = worker.avg_daily_hours * 0.5
            else:
                estimated_hours = worker.avg_daily_hours * 0.3

            # Calculate income loss
            hourly_rate = worker.avg_weekly_earnings / (
                worker.working_days_per_week * worker.avg_daily_hours
            )
            estimated_loss = hourly_rate * estimated_hours

            # Create auto-initiated claim
            claim_number = f"CLM-{uuid.uuid4().hex[:8].upper()}"
            claim = Claim(
                claim_number=claim_number,
                worker_id=worker.id,
                policy_id=policy.id,
                disruption_type=disruption_info["disruption_type"],
                disruption_severity=severity,
                disruption_start=datetime.utcnow(),
                disruption_hours=round(estimated_hours, 1),
                worker_city=city,
                worker_zone=worker.zone,
                trigger_data={
                    "event_id": event_id,
                    "weather": disruption_info.get("weather_data"),
                    "auto_detected": True
                },
                trigger_source="automatic",
                estimated_income_loss=round(estimated_loss, 2),
                status="auto_initiated"
            )
            db.add(claim)
            claims_created += 1

        db.commit()
        return claims_created

    def get_active_disruptions(self) -> List[Dict]:
        """Get all currently active disruptions."""
        return list(self.active_disruptions.values())

    def get_disruption_for_city(self, city: str) -> Optional[Dict]:
        """Get active disruption for a specific city."""
        for key, disruption in self.active_disruptions.items():
            if disruption["city"] == city:
                return disruption
        return None

    def _log_weather(self, city: str, weather_data: Dict, disruption_result: Dict):
        """Log weather data to database."""
        db = SessionLocal()
        try:
            log = WeatherLog(
                city=city,
                temperature=weather_data.get("temperature"),
                feels_like=weather_data.get("feels_like"),
                humidity=weather_data.get("humidity"),
                rainfall=weather_data.get("rainfall"),
                wind_speed=weather_data.get("wind_speed"),
                visibility=weather_data.get("visibility"),
                aqi=weather_data.get("aqi"),
                weather_condition=weather_data.get("weather_condition"),
                weather_description=weather_data.get("weather_description"),
                raw_data=weather_data,
                is_disruption=disruption_result.get("is_disruption", False),
                disruption_type=(
                    disruption_result.get("primary_disruption", {}).get("type")
                    if disruption_result.get("is_disruption") else None
                )
            )
            db.add(log)
            db.commit()
        except Exception:
            db.rollback()
        finally:
            db.close()

    def clear_expired_disruptions(self, max_age_hours: int = 6):
        """Clear disruptions older than max_age_hours."""
        cutoff = datetime.utcnow() - timedelta(hours=max_age_hours)
        expired_keys = [
            key for key, d in self.active_disruptions.items()
            if d["started_at"] < cutoff
        ]
        for key in expired_keys:
            del self.active_disruptions[key]


# Singleton instance
trigger_monitor = TriggerMonitor()
