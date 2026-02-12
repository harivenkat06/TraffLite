import requests
import json
import os
from datetime import datetime
from typing import Dict, List, Optional

# Try to load API keys from config file
try:
    from config import (
        GOOGLE_MAPS_API_KEY,
        HERE_MAPS_API_KEY,
        TOMTOM_API_KEY,
        OPENWEATHER_API_KEY
    )
except ImportError:
    GOOGLE_MAPS_API_KEY = None
    HERE_MAPS_API_KEY = None
    TOMTOM_API_KEY = None
    OPENWEATHER_API_KEY = None

# Try to load from environment variables as fallback
GOOGLE_MAPS_API_KEY = GOOGLE_MAPS_API_KEY or os.getenv("GOOGLE_MAPS_API_KEY")
HERE_MAPS_API_KEY = HERE_MAPS_API_KEY or os.getenv("HERE_MAPS_API_KEY")
TOMTOM_API_KEY = TOMTOM_API_KEY or os.getenv("TOMTOM_API_KEY")
OPENWEATHER_API_KEY = OPENWEATHER_API_KEY or os.getenv("OPENWEATHER_API_KEY")

# Real-time Traffic API Integration
class RealTimeTrafficFeed:
    """
    Fetches real-time traffic data from multiple sources
    Supports: Google Maps, Here Maps, TomTom, and OpenWeatherMap
    """
    
    # API Keys loaded from config.py or environment variables
    GOOGLE_MAPS_KEY = GOOGLE_MAPS_API_KEY
    HERE_MAPS_KEY = HERE_MAPS_API_KEY
    TOMTOM_KEY = TOMTOM_API_KEY
    OPENWEATHER_KEY = OPENWEATHER_API_KEY
    
    def __init__(self):
        self.cache = {}
        self.last_update = {}
    
    @staticmethod
    def get_google_maps_traffic(lat: float, lon: float, radius: int = 500):
        """
        Fetch traffic data from Google Maps Places API
        Requires: GOOGLE_MAPS_API_KEY in environment
        """
        try:
            # Using Google Maps Directions API for traffic speed data
            url = "https://maps.googleapis.com/maps/api/directions/json"
            params = {
                "origin": f"{lat},{lon}",
                "destination": f"{lat + 0.01},{lon + 0.01}",
                "departure_time": "now",
                "traffic_model": "best_guess",
                "key": RealTimeTrafficFeed.GOOGLE_MAPS_KEY
            }
            
            if not RealTimeTrafficFeed.GOOGLE_MAPS_KEY:
                return None
            
            response = requests.get(url, params=params, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("routes"):
                    leg = data["routes"][0]["legs"][0]
                    return {
                        "source": "google_maps",
                        "duration_in_traffic": leg.get("duration_in_traffic", {}).get("value", 0),
                        "duration": leg.get("duration", {}).get("value", 0),
                        "distance": leg.get("distance", {}).get("value", 0),
                        "timestamp": datetime.now().isoformat()
                    }
        except Exception as e:
            print(f"Google Maps API Error: {e}")
        
        return None
    
    @staticmethod
    def get_here_maps_traffic(lat: float, lon: float, radius: int = 500):
        """
        Fetch traffic data from Here Maps Traffic API
        Requires: HERE_API_KEY in environment
        """
        try:
            url = "https://traffic.ls.hereapi.com/traffic/6.3/flow.json"
            params = {
                "apikey": RealTimeTrafficFeed.HERE_MAPS_KEY,
                "bbox": f"{lat - 0.01},{lon - 0.01},{lat + 0.01},{lon + 0.01}",
                "responseAttributes": "sh,fc"
            }
            
            if not RealTimeTrafficFeed.HERE_MAPS_KEY:
                return None
            
            response = requests.get(url, params=params, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("RWS"):
                    flow_data = data["RWS"][0]["RW"][0]
                    current_speed = flow_data["SPD"][0]["SP"]
                    jam_factor = flow_data["SPD"][0]["JF"]
                    
                    return {
                        "source": "here_maps",
                        "current_speed": current_speed,
                        "jam_factor": jam_factor,
                        "timestamp": datetime.now().isoformat()
                    }
        except Exception as e:
            print(f"Here Maps API Error: {e}")
        
        return None
    
    @staticmethod
    def get_osrm_isochrone(lat: float, lon: float, radius_seconds: int = 300):
        """
        Fetch traffic data from Open Source Routing Machine (OSRM) - Free & Open
        Returns reachability data
        """
        try:
            url = f"http://router.project-osrm.org/table/v1/car/{lon},{lat}"
            params = {
                "destinations": "0"
            }
            
            response = requests.get(url, params=params, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "source": "osrm",
                    "duration": data.get("durations", [[0]])[0][0] if data.get("durations") else 0,
                    "distance": data.get("distances", [[0]])[0][0] if data.get("distances") else 0,
                    "timestamp": datetime.now().isoformat()
                }
        except Exception as e:
            print(f"OSRM API Error: {e}")
        
        return None
    
    @staticmethod
    def get_weather_impact(lat: float, lon: float):
        """
        Fetch weather data affecting traffic
        Uses OpenWeatherMap (requires API key but has free tier)
        """
        try:
            url = "https://api.openweathermap.org/data/2.5/weather"
            params = {
                "lat": lat,
                "lon": lon,
                "appid": RealTimeTrafficFeed.OPENWEATHER_KEY,
                "units": "metric"
            }
            
            if not RealTimeTrafficFeed.OPENWEATHER_KEY:
                return None
            
            response = requests.get(url, params=params, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                weather = data.get("weather", [{}])[0]
                main = data.get("main", {})
                
                return {
                    "source": "openweather",
                    "condition": weather.get("main", "Unknown"),
                    "visibility": data.get("visibility", 10000),
                    "wind_speed": data.get("wind", {}).get("speed", 0),
                    "timestamp": datetime.now().isoformat()
                }
        except Exception as e:
            print(f"OpenWeather API Error: {e}")
        
        return None
    
    @staticmethod
    def simulate_realtime_feed(route_distance_km: float, vehicle_count: int = 0) -> Dict:
        """
        Simulates real-time feed when APIs are unavailable
        Provides realistic traffic metrics
        """
        import random
        
        # Simulate traffic speed based on vehicle count and distance
        base_speed = 50  # km/h
        speed_reduction = (vehicle_count / 100) * 30  # More vehicles = slower
        current_speed = max(10, base_speed - speed_reduction)
        
        # Calculate congestion indicator (0-1)
        congestion_level = min(1.0, (vehicle_count + random.randint(-10, 10)) / 150)
        
        # Estimated travel time
        estimated_time = (route_distance_km / max(current_speed, 1)) * 60  # minutes
        
        return {
            "source": "simulated",
            "current_speed": round(current_speed, 1),
            "congestion_level": round(congestion_level, 2),
            "estimated_time_minutes": round(estimated_time, 1),
            "vehicle_flow": vehicle_count,
            "timestamp": datetime.now().isoformat()
        }
    
    @classmethod
    def fetch_all_available(cls, lat: float, lon: float, route_distance_km: float = 5, 
                           vehicle_count: int = 0) -> Dict:
        """
        Tries to fetch from all available APIs and returns combined data
        Fallback to simulation if all APIs fail
        """
        results = {
            "timestamp": datetime.now().isoformat(),
            "sources": []
        }
        
        # Try Google Maps
        google_data = cls.get_google_maps_traffic(lat, lon)
        if google_data:
            results["google_maps"] = google_data
            results["sources"].append("google_maps")
        
        # Try Here Maps
        here_data = cls.get_here_maps_traffic(lat, lon)
        if here_data:
            results["here_maps"] = here_data
            results["sources"].append("here_maps")
        
        # Try OSRM (Free & Always Available)
        osrm_data = cls.get_osrm_isochrone(lat, lon)
        if osrm_data:
            results["osrm"] = osrm_data
            results["sources"].append("osrm")
        
        # Try Weather
        weather_data = cls.get_weather_impact(lat, lon)
        if weather_data:
            results["weather"] = weather_data
            results["sources"].append("weather")
        
        # Use simulation as fallback or supplement
        simulated = cls.simulate_realtime_feed(route_distance_km, vehicle_count)
        results["simulated"] = simulated
        
        if not results["sources"]:
            results["sources"].append("simulated")
        
        return results


def calculate_realtime_congestion_score(realtime_data: Dict, 
                                       vehicle_count_from_image: int,
                                       distance_km: float,
                                       hour: int) -> float:
    """
    Calculate congestion score incorporating real-time feed data
    """
    
    scores = []
    weights = []
    
    # Image-based vehicle detection score (weight: 0.3)
    image_score = min((vehicle_count_from_image / 100) * 100, 100)
    scores.append(image_score)
    weights.append(0.3)
    
    # Real-time data scores (weight: 0.7)
    realtime_score = 50  # Default middle value
    
    # From simulated feed (always available)
    if "simulated" in realtime_data:
        simulated = realtime_data["simulated"]
        realtime_score = simulated.get("congestion_level", 0.5) * 100
    
    # From Google Maps (if available)
    if "google_maps" in realtime_data:
        gm_data = realtime_data["google_maps"]
        duration = gm_data.get("duration_in_traffic", 300)
        normal_duration = gm_data.get("duration", 300)
        if normal_duration > 0:
            time_ratio = duration / normal_duration
            realtime_score = min(time_ratio * 50, 100)
    
    # From Here Maps (if available)
    elif "here_maps" in realtime_data:
        here_data = realtime_data["here_maps"]
        jam_factor = here_data.get("jam_factor", 0)
        realtime_score = jam_factor * 100
    
    # Peak hour factor (weight: 0.2, included in total)
    peak_factor = 1.3 if (8 <= hour <= 10 or 17 <= hour <= 20) else 1.0
    
    scores.append(realtime_score)
    weights.append(0.7)
    
    # Calculate weighted score
    final_score = sum(s * w for s, w in zip(scores, weights)) / sum(weights)
    final_score *= peak_factor
    
    # Normalize to 0-100
    final_score = min(final_score, 100)
    
    return round(final_score, 2)


def get_traffic_insights(realtime_data: Dict) -> Dict:
    """
    Generate human-readable traffic insights from real-time data
    """
    insights = {
        "status": "Unknown",
        "recommendation": "",
        "details": []
    }
    
    # Determine status from available data sources
    congestion_values = []
    
    if "simulated" in realtime_data:
        sim_data = realtime_data["simulated"]
        congestion_values.append(sim_data.get("congestion_level", 0.5))
        insights["details"].append(
            f"Current Speed: {sim_data.get('current_speed', 'N/A')} km/h"
        )
        insights["details"].append(
            f"Est. Time: {sim_data.get('estimated_time_minutes', 'N/A')} minutes"
        )
    
    if "here_maps" in realtime_data:
        here = realtime_data["here_maps"]
        jam_factor = here.get("jam_factor", 0)
        congestion_values.append(jam_factor)
        insights["details"].append(
            f"Jam Factor (Here): {jam_factor}"
        )
    
    if "weather" in realtime_data:
        weather = realtime_data["weather"]
        condition = weather.get("condition", "Clear")
        visibility = weather.get("visibility", 10000) / 1000  # Convert to km
        insights["details"].append(
            f"Weather: {condition} (Visibility: {visibility:.1f}km)"
        )
    
    # Status determination
    if congestion_values:
        avg_congestion = sum(congestion_values) / len(congestion_values)
        
        if avg_congestion < 0.3:
            insights["status"] = "Light Traffic"
            insights["recommendation"] = "✅ Safe to travel - Consider this route"
        elif avg_congestion < 0.6:
            insights["status"] = "Moderate Traffic"
            insights["recommendation"] = "⚠️ Moderate congestion - Monitor traffic"
        else:
            insights["status"] = "Heavy Traffic"
            insights["recommendation"] = "❌ Severe congestion - Avoid or consider alternatives"
    
    return insights
