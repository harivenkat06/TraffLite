def predict_congestion(vehicle_count, gps_density, hour, distance, realtime_data=None):
    """
    Predict congestion score combining multiple data sources
    
    Args:
        vehicle_count: Detected vehicles from image analysis
        gps_density: GPS density metric (0-1)
        hour: Current hour (0-23)
        distance: Route distance in km
        realtime_data: Real-time traffic feed data (optional)
    
    Returns:
        Normalized congestion score (0-100)
    """
    peak_factor = 1.3 if 8 <= hour <= 10 or 17 <= hour <= 20 else 1.0
    
    # Base score from image analysis and GPS
    base_score = (
        vehicle_count * 0.5 +
        gps_density * 10 +
        distance * 0.3
    ) * peak_factor
    
    # Incorporate real-time data if available
    if realtime_data:
        from realtime_traffic import calculate_realtime_congestion_score
        
        realtime_score = calculate_realtime_congestion_score(
            realtime_data, 
            vehicle_count, 
            distance, 
            hour
        )
        
        # Combine base score and real-time score (60% image, 40% real-time)
        score = (base_score * 0.6) + (realtime_score * 0.4)
    else:
        score = base_score
    
    # Normalize to 0-100 scale
    score = min(score, 100)
    
    return score
