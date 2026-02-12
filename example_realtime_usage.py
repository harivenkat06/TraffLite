"""
Example Script: Using TraffLite Real-Time Traffic Features
==========================================================

This script demonstrates how to:
1. Fetch real-time traffic data
2. Calculate congestion scores
3. Get traffic insights
4. Use the system programmatically
"""

from realtime_traffic import RealTimeTrafficFeed, get_traffic_insights
from congestion_model import predict_congestion
from datetime import datetime


def example_basic_realtime_fetch():
    """Example 1: Basic real-time traffic fetch"""
    print("=" * 60)
    print("Example 1: Fetching Real-Time Traffic Data")
    print("=" * 60)
    
    # Example location: New York City
    lat, lon = 40.7128, -74.0060
    
    print(f"\nFetching traffic data for: ({lat}, {lon})")
    
    # Fetch all available real-time data
    realtime_data = RealTimeTrafficFeed.fetch_all_available(
        lat=lat,
        lon=lon,
        route_distance_km=5,
        vehicle_count=50
    )
    
    print(f"\nActive Data Sources: {realtime_data.get('sources', [])}")
    print(f"Timestamp: {realtime_data.get('timestamp')}")
    
    # Display available data
    for source in realtime_data.get('sources', []):
        if source == 'simulated' and 'simulated' in realtime_data:
            sim_data = realtime_data['simulated']
            print(f"\n✅ Simulated Traffic Data:")
            print(f"   - Current Speed: {sim_data.get('current_speed')} km/h")
            print(f"   - Congestion Level: {sim_data.get('congestion_level')}")
            print(f"   - Est. Time: {sim_data.get('estimated_time_minutes')} min")
        
        elif source == 'osrm' and 'osrm' in realtime_data:
            osrm_data = realtime_data['osrm']
            print(f"\n✅ OSRM Routing Data (Free):")
            print(f"   - Duration: {osrm_data.get('duration')} seconds")
            print(f"   - Distance: {osrm_data.get('distance')} meters")
        
        elif source == 'here_maps' and 'here_maps' in realtime_data:
            here_data = realtime_data['here_maps']
            print(f"\n✅ Here Maps Traffic Data:")
            print(f"   - Current Speed: {here_data.get('current_speed')} km/h")
            print(f"   - Jam Factor: {here_data.get('jam_factor')}")
        
        elif source == 'google_maps' and 'google_maps' in realtime_data:
            gm_data = realtime_data['google_maps']
            print(f"\n✅ Google Maps Traffic Data:")
            print(f"   - Duration: {gm_data.get('duration')} seconds")
            print(f"   - Duration in Traffic: {gm_data.get('duration_in_traffic')} seconds")
            print(f"   - Distance: {gm_data.get('distance')} meters")
        
        elif source == 'weather' and 'weather' in realtime_data:
            weather = realtime_data['weather']
            print(f"\n✅ Weather Impact Data:")
            print(f"   - Condition: {weather.get('condition')}")
            print(f"   - Visibility: {weather.get('visibility') / 1000:.1f} km")
            print(f"   - Wind Speed: {weather.get('wind_speed')} m/s")


def example_congestion_prediction():
    """Example 2: Predict congestion using real-time data"""
    print("\n" + "=" * 60)
    print("Example 2: Congestion Prediction with Real-Time Data")
    print("=" * 60)
    
    # Scenario: Route analysis with real-time data
    print("\n📍 Analyzing Route During Peak Hours...")
    
    # Get current hour
    hour = datetime.now().hour
    
    # Simulated image analysis data
    vehicle_count = 45
    gps_density = 0.65
    distance_km = 5.0
    
    print(f"\nInput Data:")
    print(f"  - Time: {hour}:00 (Peak hours: 8-10am, 5-8pm)")
    print(f"  - Vehicle Count (from image): {vehicle_count}")
    print(f"  - GPS Density: {gps_density}")
    print(f"  - Route Distance: {distance_km} km")
    
    # Fetch real-time traffic
    lat, lon = 40.7128, -74.0060
    realtime_data = RealTimeTrafficFeed.fetch_all_available(
        lat=lat,
        lon=lon,
        route_distance_km=distance_km,
        vehicle_count=vehicle_count
    )
    
    # Calculate congestion score WITHOUT real-time data
    score_without_realtime = predict_congestion(
        vehicle_count=vehicle_count,
        gps_density=gps_density,
        hour=hour,
        distance=distance_km
    )
    
    # Calculate congestion score WITH real-time data
    score_with_realtime = predict_congestion(
        vehicle_count=vehicle_count,
        gps_density=gps_density,
        hour=hour,
        distance=distance_km,
        realtime_data=realtime_data
    )
    
    print(f"\nResults:")
    print(f"  - Score WITHOUT real-time: {score_without_realtime}/100")
    print(f"  - Score WITH real-time: {score_with_realtime}/100")
    print(f"  - Difference: {abs(score_with_realtime - score_without_realtime):.1f} points")
    
    # Determine status
    if score_with_realtime < 30:
        status = "✅ LIGHT TRAFFIC - Go ahead!"
    elif score_with_realtime < 60:
        status = "⚠️  MODERATE TRAFFIC - Be careful"
    else:
        status = "❌ HEAVY TRAFFIC - Consider alternatives"
    
    print(f"\n  → Recommendation: {status}")


def example_traffic_insights():
    """Example 3: Get human-readable traffic insights"""
    print("\n" + "=" * 60)
    print("Example 3: Traffic Insights & Recommendations")
    print("=" * 60)
    
    # Fetch traffic data
    lat, lon = 40.7128, -74.0060
    realtime_data = RealTimeTrafficFeed.fetch_all_available(
        lat=lat,
        lon=lon,
        route_distance_km=5,
        vehicle_count=60
    )
    
    # Get insights
    insights = get_traffic_insights(realtime_data)
    
    print(f"\n🚦 Traffic Status: {insights['status']}")
    print(f"\n💡 Recommendation: {insights['recommendation']}")
    
    print(f"\n📊 Details:")
    for detail in insights['details']:
        print(f"   • {detail}")


def example_multiple_routes():
    """Example 4: Comparing multiple routes"""
    print("\n" + "=" * 60)
    print("Example 4: Multi-Route Analysis")
    print("=" * 60)
    
    # Three different routes to analyze
    routes = [
        {"name": "Route A (Highway)", "lat": 40.750, "lon": -74.000, "vehicles": 45},
        {"name": "Route B (Surface)", "lat": 40.745, "lon": -74.005, "vehicles": 30},
        {"name": "Route C (Local)", "lat": 40.755, "lon": -73.995, "vehicles": 55},
    ]
    
    hour = datetime.now().hour
    distance = 5.0
    gps_density = 0.65
    
    results = []
    
    for route in routes:
        print(f"\n🛣️  {route['name']}")
        
        # Fetch real-time data for this route
        realtime_data = RealTimeTrafficFeed.fetch_all_available(
            lat=route['lat'],
            lon=route['lon'],
            route_distance_km=distance,
            vehicle_count=route['vehicles']
        )
        
        # Predict congestion
        score = predict_congestion(
            vehicle_count=route['vehicles'],
            gps_density=gps_density,
            hour=hour,
            distance=distance,
            realtime_data=realtime_data
        )
        
        # Get insights
        insights = get_traffic_insights(realtime_data)
        
        results.append({
            "name": route['name'],
            "score": score,
            "status": insights['status'],
            "recommendation": insights['recommendation']
        })
        
        print(f"   Score: {score}/100")
        print(f"   Status: {insights['status']}")
    
    # Find best route
    print(f"\n" + "=" * 60)
    best_route = min(results, key=lambda x: x['score'])
    print(f"🏆 BEST ROUTE: {best_route['name']}")
    print(f"   Congestion Score: {best_route['score']}/100")
    print(f"   Status: {best_route['status']}")
    print("=" * 60)


def example_weather_impact():
    """Example 5: Weather impact on traffic"""
    print("\n" + "=" * 60)
    print("Example 5: Weather Impact Analysis")
    print("=" * 60)
    
    # Fetch combined traffic and weather data
    lat, lon = 40.7128, -74.0060
    
    print(f"\nAnalyzing weather impact on traffic...")
    
    realtime_data = RealTimeTrafficFeed.fetch_all_available(
        lat=lat,
        lon=lon,
        route_distance_km=5,
        vehicle_count=50
    )
    
    # Check if weather data is available
    if 'weather' in realtime_data:
        weather = realtime_data['weather']
        
        print(f"\n🌦️  Weather Conditions:")
        print(f"   - Status: {weather.get('condition')}")
        print(f"   - Visibility: {weather.get('visibility', 10000) / 1000:.1f} km")
        print(f"   - Wind Speed: {weather.get('wind_speed', 0):.1f} m/s")
        
        # Suggest adjustments
        visibility = weather.get('visibility', 10000)
        if visibility < 1000:
            print(f"\n⚠️  Low visibility detected! Add 15-20% extra time to journey")
        elif weather.get('condition') in ['Rain', 'Snow', 'Thunderstorm']:
            print(f"\n⚠️  Bad weather! Expect 10-15% slower traffic flow")
        else:
            print(f"\n✅ Good weather conditions")
    else:
        print(f"\n⚠️  Weather data not available (API not configured)")
        print(f"   To enable: Add OPENWEATHER_API_KEY to config.py")


if __name__ == "__main__":
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 58 + "║")
    print("║" + "  TRAFFLITE REAL-TIME TRAFFIC EXAMPLES".center(58) + "║")
    print("║" + " " * 58 + "║")
    print("╚" + "=" * 58 + "╝")
    print("\n")
    
    try:
        # Run all examples
        example_basic_realtime_fetch()
        example_congestion_prediction()
        example_traffic_insights()
        example_multiple_routes()
        example_weather_impact()
        
        print("\n" + "=" * 60)
        print("✅ All examples completed successfully!")
        print("=" * 60 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error running examples: {e}")
        print("\nTroubleshooting tips:")
        print("  1. Ensure all dependencies are installed: pip install -r requirements.txt")
        print("  2. Check internet connection for API calls")
        print("  3. See REALTIME_SETUP.md for API configuration")
