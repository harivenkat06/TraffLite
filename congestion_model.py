def predict_congestion(vehicle_count, gps_density, hour, distance):
    peak_factor = 1.3 if 8 <= hour <= 10 or 17 <= hour <= 20 else 1.0

    score = (
        vehicle_count * 0.5 +
        gps_density * 10 +
        distance * 0.3
    ) * peak_factor

    return score
