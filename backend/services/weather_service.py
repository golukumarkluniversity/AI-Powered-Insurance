"""
Weather & Environmental Data Service for GigShield.

Fetches real-time weather data and detects environmental disruptions.
Falls back to realistic mock data when API is unavailable.
"""
import httpx
import random
from datetime import datetime, timedelta
from typing import Dict, Optional, List
from config import (
    WEATHER_API_KEY, WEATHER_API_BASE,
    EXTREME_HEAT_THRESHOLD, HEAVY_RAIN_THRESHOLD,
    FLOOD_ALERT_THRESHOLD, AQI_SEVERE_THRESHOLD,
    WIND_SPEED_THRESHOLD, VISIBILITY_THRESHOLD,
    SUPPORTED_CITIES
)


# City coordinates for API calls
CITY_COORDS = {
    "Mumbai": {"lat": 19.076, "lon": 72.8777},
    "Delhi": {"lat": 28.6139, "lon": 77.209},
    "Bangalore": {"lat": 12.9716, "lon": 77.5946},
    "Hyderabad": {"lat": 17.385, "lon": 78.4867},
    "Chennai": {"lat": 13.0827, "lon": 80.2707},
    "Kolkata": {"lat": 22.5726, "lon": 88.3639},
    "Pune": {"lat": 18.5204, "lon": 73.8567},
    "Ahmedabad": {"lat": 23.0225, "lon": 72.5714},
    "Jaipur": {"lat": 26.9124, "lon": 75.7873},
    "Lucknow": {"lat": 26.8467, "lon": 80.9462},
    "Surat": {"lat": 21.1702, "lon": 72.8311},
    "Kanpur": {"lat": 26.4499, "lon": 80.3319},
    "Nagpur": {"lat": 21.1458, "lon": 79.0882},
    "Indore": {"lat": 22.7196, "lon": 75.8577},
    "Bhopal": {"lat": 23.2599, "lon": 77.4126},
}


class WeatherService:
    """Fetches weather data and detects environmental disruptions."""

    def __init__(self):
        self.api_key = WEATHER_API_KEY
        self.use_mock = (self.api_key == "demo_key")

    async def get_current_weather(self, city: str) -> Dict:
        """Get current weather conditions for a city."""
        if self.use_mock:
            return self._generate_mock_weather(city)

        try:
            coords = CITY_COORDS.get(city)
            if not coords:
                return self._generate_mock_weather(city)

            async with httpx.AsyncClient(timeout=10.0) as client:
                # Current weather
                weather_resp = await client.get(
                    f"{WEATHER_API_BASE}/weather",
                    params={
                        "lat": coords["lat"],
                        "lon": coords["lon"],
                        "appid": self.api_key,
                        "units": "metric"
                    }
                )

                if weather_resp.status_code == 200:
                    data = weather_resp.json()
                    return self._parse_weather_response(city, data)
                else:
                    return self._generate_mock_weather(city)

        except Exception:
            return self._generate_mock_weather(city)

    async def get_weather_forecast(self, city: str, days: int = 5) -> List[Dict]:
        """Get weather forecast for upcoming days."""
        if self.use_mock:
            return [self._generate_mock_weather(city, day_offset=i) for i in range(days)]

        try:
            coords = CITY_COORDS.get(city)
            if not coords:
                return [self._generate_mock_weather(city, day_offset=i) for i in range(days)]

            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(
                    f"{WEATHER_API_BASE}/forecast",
                    params={
                        "lat": coords["lat"],
                        "lon": coords["lon"],
                        "appid": self.api_key,
                        "units": "metric",
                        "cnt": days * 8  # 3-hourly data
                    }
                )

                if resp.status_code == 200:
                    data = resp.json()
                    forecasts = []
                    for item in data.get("list", [])[:days]:
                        forecasts.append(self._parse_forecast_item(city, item))
                    return forecasts
                else:
                    return [self._generate_mock_weather(city, day_offset=i) for i in range(days)]

        except Exception:
            return [self._generate_mock_weather(city, day_offset=i) for i in range(days)]

    def detect_disruption(self, weather_data: Dict) -> Dict:
        """
        Analyze weather data to detect if conditions constitute a disruption.

        Returns:
            Dict with is_disruption, disruption_type, severity, description
        """
        disruptions = []

        temp = weather_data.get("temperature", 30)
        rainfall = weather_data.get("rainfall", 0)
        wind_speed = weather_data.get("wind_speed", 0)
        visibility = weather_data.get("visibility", 10000)
        aqi = weather_data.get("aqi", 50)
        humidity = weather_data.get("humidity", 50)

        # Extreme heat check
        if temp >= EXTREME_HEAT_THRESHOLD:
            severity = min(1.0, (temp - EXTREME_HEAT_THRESHOLD) / 8 + 0.5)
            disruptions.append({
                "type": "extreme_heat",
                "severity": round(severity, 2),
                "description": f"Extreme heat: {temp}°C. Dangerous for outdoor work."
            })

        # Heavy rain check
        if rainfall >= HEAVY_RAIN_THRESHOLD:
            severity = min(1.0, (rainfall - HEAVY_RAIN_THRESHOLD) / 100 + 0.5)
            disruptions.append({
                "type": "heavy_rain",
                "severity": round(severity, 2),
                "description": f"Heavy rainfall: {rainfall}mm. Deliveries unsafe."
            })

        # Flood check
        if rainfall >= FLOOD_ALERT_THRESHOLD:
            severity = min(1.0, (rainfall - FLOOD_ALERT_THRESHOLD) / 150 + 0.6)
            disruptions.append({
                "type": "flood",
                "severity": round(severity, 2),
                "description": f"Flood alert: {rainfall}mm rainfall. Roads impassable."
            })

        # Severe pollution check
        if aqi >= AQI_SEVERE_THRESHOLD:
            severity = min(1.0, (aqi - AQI_SEVERE_THRESHOLD) / 200 + 0.5)
            disruptions.append({
                "type": "severe_pollution",
                "severity": round(severity, 2),
                "description": f"Severe pollution: AQI {aqi}. Health hazard for outdoor workers."
            })

        # Strong wind / storm check
        if wind_speed >= WIND_SPEED_THRESHOLD:
            severity = min(1.0, (wind_speed - WIND_SPEED_THRESHOLD) / 60 + 0.5)
            disruptions.append({
                "type": "storm",
                "severity": round(severity, 2),
                "description": f"Storm: Wind speed {wind_speed} km/h. Unsafe for two-wheelers."
            })

        # Fog check
        if visibility <= VISIBILITY_THRESHOLD:
            severity = min(1.0, 1.0 - (visibility / VISIBILITY_THRESHOLD) + 0.3)
            disruptions.append({
                "type": "fog",
                "severity": round(severity, 2),
                "description": f"Dense fog: Visibility {visibility}m. High accident risk."
            })

        if disruptions:
            # Return the most severe disruption
            most_severe = max(disruptions, key=lambda d: d["severity"])
            return {
                "is_disruption": True,
                "primary_disruption": most_severe,
                "all_disruptions": disruptions,
                "total_disruptions": len(disruptions)
            }

        return {
            "is_disruption": False,
            "primary_disruption": None,
            "all_disruptions": [],
            "total_disruptions": 0
        }

    def _parse_weather_response(self, city: str, data: Dict) -> Dict:
        """Parse OpenWeatherMap API response."""
        main = data.get("main", {})
        weather = data.get("weather", [{}])[0]
        wind = data.get("wind", {})
        rain = data.get("rain", {})

        return {
            "city": city,
            "temperature": main.get("temp", 30),
            "feels_like": main.get("feels_like", 30),
            "humidity": main.get("humidity", 50),
            "rainfall": rain.get("1h", 0),
            "wind_speed": wind.get("speed", 0) * 3.6,  # m/s to km/h
            "visibility": data.get("visibility", 10000),
            "aqi": random.randint(50, 200),  # AQI needs separate API
            "weather_condition": weather.get("main", "Clear"),
            "weather_description": weather.get("description", "clear sky"),
            "timestamp": datetime.utcnow().isoformat(),
            "source": "openweathermap"
        }

    def _parse_forecast_item(self, city: str, item: Dict) -> Dict:
        """Parse a single forecast item."""
        main = item.get("main", {})
        weather = item.get("weather", [{}])[0]
        wind = item.get("wind", {})
        rain = item.get("rain", {})

        return {
            "city": city,
            "temperature": main.get("temp", 30),
            "feels_like": main.get("feels_like", 30),
            "humidity": main.get("humidity", 50),
            "rainfall": rain.get("3h", 0),
            "wind_speed": wind.get("speed", 0) * 3.6,
            "visibility": item.get("visibility", 10000),
            "aqi": random.randint(50, 200),
            "weather_condition": weather.get("main", "Clear"),
            "weather_description": weather.get("description", "clear sky"),
            "forecast_time": item.get("dt_txt", ""),
            "source": "openweathermap_forecast"
        }

    def _generate_mock_weather(self, city: str, day_offset: int = 0) -> Dict:
        """
        Generate realistic mock weather data for Indian cities.
        Uses seasonal patterns and city-specific characteristics.
        """
        now = datetime.utcnow() + timedelta(days=day_offset)
        month = now.month

        # Base temperature by month (North India pattern)
        base_temps = {
            1: 15, 2: 18, 3: 25, 4: 32, 5: 38, 6: 36,
            7: 32, 8: 31, 9: 32, 10: 28, 11: 22, 12: 16
        }

        # City-specific adjustments
        city_temp_adj = {
            "Mumbai": 5, "Chennai": 5, "Bangalore": -3, "Delhi": 0,
            "Hyderabad": 2, "Kolkata": 3, "Pune": -1, "Ahmedabad": 2,
            "Jaipur": 1, "Lucknow": 0, "Surat": 3, "Kanpur": 0,
            "Nagpur": 2, "Indore": 0, "Bhopal": 0
        }

        base_temp = base_temps.get(month, 25) + city_temp_adj.get(city, 0)
        temp = base_temp + random.uniform(-3, 3)

        # Rainfall - higher in monsoon season
        rainfall_chance = 0.1
        if month in [6, 7, 8, 9]:
            rainfall_chance = 0.6
            if city in ["Mumbai", "Kolkata", "Chennai"]:
                rainfall_chance = 0.75
        elif month in [10, 11] and city == "Chennai":
            rainfall_chance = 0.65  # Northeast monsoon

        rainfall = 0
        if random.random() < rainfall_chance:
            if random.random() < 0.15:  # 15% chance of extreme rain
                rainfall = random.uniform(60, 200)
            else:
                rainfall = random.uniform(5, 50)

        # AQI - higher in winter for North India
        base_aqi = 80
        if month in [10, 11, 12, 1] and city in ["Delhi", "Lucknow", "Kanpur"]:
            base_aqi = random.choice([150, 250, 350, 420, 480])
        elif month in [10, 11]:
            base_aqi = random.randint(100, 250)
        else:
            base_aqi = random.randint(40, 150)

        # Wind speed
        wind = random.uniform(5, 25)
        if month in [5, 6] and city in ["Mumbai", "Chennai", "Kolkata"]:
            if random.random() < 0.1:  # Storm chance
                wind = random.uniform(50, 90)

        # Visibility
        visibility = random.randint(3000, 10000)
        if month in [12, 1] and city in ["Delhi", "Lucknow"]:
            if random.random() < 0.3:
                visibility = random.randint(50, 300)
            else:
                visibility = random.randint(500, 3000)

        # Determine weather condition
        if rainfall > 50:
            condition = "Thunderstorm"
            description = "heavy intensity rain"
        elif rainfall > 10:
            condition = "Rain"
            description = "moderate rain"
        elif rainfall > 0:
            condition = "Drizzle"
            description = "light rain"
        elif visibility < 300:
            condition = "Fog"
            description = "dense fog"
        elif base_aqi > 300:
            condition = "Haze"
            description = "severe haze from pollution"
        elif temp > 42:
            condition = "Clear"
            description = "extreme heat wave"
        else:
            condition = random.choice(["Clear", "Clouds", "Partly Cloudy"])
            description = random.choice(["clear sky", "few clouds", "scattered clouds"])

        # Sometimes simulate disruption scenarios for demo
        if random.random() < 0.08:  # 8% chance of extreme event
            scenario = random.choice(["extreme_heat", "flood", "pollution", "storm"])
            if scenario == "extreme_heat":
                temp = random.uniform(44, 48)
                condition = "Clear"
                description = "severe heat wave warning"
            elif scenario == "flood":
                rainfall = random.uniform(120, 250)
                condition = "Thunderstorm"
                description = "extremely heavy rainfall - flood warning"
            elif scenario == "pollution":
                base_aqi = random.randint(400, 500)
                condition = "Haze"
                description = "hazardous air quality"
            elif scenario == "storm":
                wind = random.uniform(70, 110)
                condition = "Thunderstorm"
                description = "severe storm warning"

        return {
            "city": city,
            "temperature": round(temp, 1),
            "feels_like": round(temp + random.uniform(1, 5), 1),
            "humidity": round(random.uniform(30, 95), 1),
            "rainfall": round(rainfall, 1),
            "wind_speed": round(wind, 1),
            "visibility": visibility,
            "aqi": base_aqi,
            "weather_condition": condition,
            "weather_description": description,
            "timestamp": now.isoformat(),
            "source": "mock_realistic"
        }


# Singleton instance
weather_service = WeatherService()
