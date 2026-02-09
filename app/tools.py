"""Weather tool using Open-Meteo API (free, no API key required)."""

import httpx
from langchain_core.tools import tool
from typing import Optional


@tool
def get_weather(city: str) -> str:
    """
    Get current weather for a city.
    
    Args:
        city: Name of the city to get weather for (e.g., "London", "New York", "Tokyo")
    
    Returns:
        Current weather information including temperature, humidity, and conditions.
    """
    # First, geocode the city to get coordinates
    geocode_url = "https://geocoding-api.open-meteo.com/v1/search"
    
    try:
        with httpx.Client(timeout=10.0) as client:
            # Get coordinates for the city
            geo_response = client.get(geocode_url, params={"name": city, "count": 1})
            geo_data = geo_response.json()
            
            if "results" not in geo_data or len(geo_data["results"]) == 0:
                return f"Could not find city: {city}. Please check the spelling and try again."
            
            location = geo_data["results"][0]
            lat = location["latitude"]
            lon = location["longitude"]
            city_name = location["name"]
            country = location.get("country", "Unknown")
            
            # Get current weather
            weather_url = "https://api.open-meteo.com/v1/forecast"
            weather_params = {
                "latitude": lat,
                "longitude": lon,
                "current": ["temperature_2m", "relative_humidity_2m", "apparent_temperature", 
                           "weather_code", "wind_speed_10m", "wind_direction_10m"],
                "timezone": "auto"
            }
            
            weather_response = client.get(weather_url, params=weather_params)
            weather_data = weather_response.json()
            
            current = weather_data.get("current", {})
            units = weather_data.get("current_units", {})
            
            # Decode weather code to description
            weather_code = current.get("weather_code", 0)
            weather_description = _decode_weather_code(weather_code)
            
            # Format the response
            result = f"""
**Weather for {city_name}, {country}**

🌡️ Temperature: {current.get('temperature_2m', 'N/A')}{units.get('temperature_2m', '°C')}
🤔 Feels like: {current.get('apparent_temperature', 'N/A')}{units.get('apparent_temperature', '°C')}
💧 Humidity: {current.get('relative_humidity_2m', 'N/A')}{units.get('relative_humidity_2m', '%')}
🌬️ Wind: {current.get('wind_speed_10m', 'N/A')} {units.get('wind_speed_10m', 'km/h')} from {_degrees_to_direction(current.get('wind_direction_10m', 0))}
☁️ Conditions: {weather_description}
            """.strip()
            
            return result
            
    except httpx.TimeoutException:
        return "Weather service timed out. Please try again."
    except Exception as e:
        return f"Error fetching weather: {str(e)}"


def _decode_weather_code(code: int) -> str:
    """Convert WMO weather code to human-readable description."""
    weather_codes = {
        0: "Clear sky ☀️",
        1: "Mainly clear 🌤️",
        2: "Partly cloudy ⛅",
        3: "Overcast ☁️",
        45: "Foggy 🌫️",
        48: "Depositing rime fog 🌫️",
        51: "Light drizzle 🌧️",
        53: "Moderate drizzle 🌧️",
        55: "Dense drizzle 🌧️",
        61: "Slight rain 🌧️",
        63: "Moderate rain 🌧️",
        65: "Heavy rain 🌧️",
        66: "Light freezing rain 🌨️",
        67: "Heavy freezing rain 🌨️",
        71: "Slight snow ❄️",
        73: "Moderate snow ❄️",
        75: "Heavy snow ❄️",
        77: "Snow grains ❄️",
        80: "Slight rain showers 🌦️",
        81: "Moderate rain showers 🌦️",
        82: "Violent rain showers ⛈️",
        85: "Slight snow showers 🌨️",
        86: "Heavy snow showers 🌨️",
        95: "Thunderstorm ⛈️",
        96: "Thunderstorm with slight hail ⛈️",
        99: "Thunderstorm with heavy hail ⛈️",
    }
    return weather_codes.get(code, f"Unknown ({code})")


def _degrees_to_direction(degrees: float) -> str:
    """Convert wind direction in degrees to compass direction."""
    if degrees is None:
        return "N/A"
    directions = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
                  "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]
    index = round(degrees / 22.5) % 16
    return directions[index]


# List of available tools for the agent
available_tools = [get_weather]