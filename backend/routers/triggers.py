"""
Trigger Monitoring & Weather API Router.

Handles:
- Real-time weather checks
- Disruption monitoring
- Trigger status
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional

from models.database import DisruptionEvent, WeatherLog, get_db
from services.trigger_monitor import trigger_monitor
from services.weather_service import weather_service
from ml.disruption_predictor import disruption_predictor
from config import SUPPORTED_CITIES

router = APIRouter(prefix="/api/triggers", tags=["Triggers & Weather"])


@router.get("/weather/{city}", response_model=dict)
async def get_city_weather(city: str):
    """Get current weather conditions for a city."""
    if city not in SUPPORTED_CITIES:
        raise HTTPException(status_code=400, detail=f"City '{city}' not supported")

    weather_data = await weather_service.get_current_weather(city)
    disruption = weather_service.detect_disruption(weather_data)

    return {
        "city": city,
        "weather": weather_data,
        "disruption": disruption
    }


@router.get("/weather/forecast/{city}", response_model=dict)
async def get_weather_forecast(city: str, days: int = 5):
    """Get weather forecast for a city."""
    if city not in SUPPORTED_CITIES:
        raise HTTPException(status_code=400, detail=f"City '{city}' not supported")

    forecast = await weather_service.get_weather_forecast(city, days)
    return {
        "city": city,
        "forecast_days": days,
        "forecast": forecast
    }


@router.post("/check/{city}", response_model=dict)
async def check_city_triggers(city: str):
    """
    Check a specific city for disruption triggers.
    Will auto-initiate claims if disruption detected.
    """
    if city not in SUPPORTED_CITIES:
        raise HTTPException(status_code=400, detail=f"City '{city}' not supported")

    result = await trigger_monitor.check_city(city)
    return result


@router.post("/check-all", response_model=dict)
async def check_all_cities():
    """
    Check all cities for disruption triggers.
    Runs the full monitoring cycle.
    """
    disruptions = await trigger_monitor.check_all_cities()
    return {
        "cities_checked": len(SUPPORTED_CITIES),
        "disruptions_detected": len(disruptions),
        "disruptions": disruptions
    }


@router.get("/active", response_model=dict)
async def get_active_disruptions():
    """Get all currently active disruptions."""
    active = trigger_monitor.get_active_disruptions()
    return {
        "active_count": len(active),
        "disruptions": active
    }


@router.get("/predictions/{city}", response_model=dict)
async def get_disruption_predictions(city: str, days: int = 7):
    """
    Get AI-powered disruption predictions for a city.
    Uses historical patterns and seasonal data.
    """
    if city not in SUPPORTED_CITIES:
        raise HTTPException(status_code=400, detail=f"City '{city}' not supported")

    predictions = disruption_predictor.predict_disruptions(city, days_ahead=days)
    return predictions


@router.get("/events", response_model=dict)
async def get_disruption_events(
    city: Optional[str] = None,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get recent disruption events."""
    query = db.query(DisruptionEvent).order_by(DisruptionEvent.detected_at.desc())

    if city:
        query = query.filter(DisruptionEvent.city == city)

    events = query.limit(limit).all()

    return {
        "total_events": len(events),
        "events": [{
            "event_id": e.event_id,
            "disruption_type": e.disruption_type,
            "city": e.city,
            "severity": e.severity,
            "description": e.description,
            "started_at": e.started_at.isoformat(),
            "ended_at": e.ended_at.isoformat() if e.ended_at else None,
            "is_active": e.is_active,
            "estimated_workers_affected": e.estimated_workers_affected
        } for e in events]
    }


@router.get("/weather-history/{city}", response_model=dict)
async def get_weather_history(city: str, limit: int = 24, db: Session = Depends(get_db)):
    """Get recent weather logs for a city."""
    logs = db.query(WeatherLog).filter(
        WeatherLog.city == city
    ).order_by(WeatherLog.timestamp.desc()).limit(limit).all()

    return {
        "city": city,
        "records": len(logs),
        "history": [{
            "temperature": log.temperature,
            "humidity": log.humidity,
            "rainfall": log.rainfall,
            "wind_speed": log.wind_speed,
            "visibility": log.visibility,
            "aqi": log.aqi,
            "weather_condition": log.weather_condition,
            "is_disruption": log.is_disruption,
            "disruption_type": log.disruption_type,
            "timestamp": log.timestamp.isoformat()
        } for log in logs]
    }
