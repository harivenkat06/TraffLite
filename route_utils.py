import requests

LOCATIONS = {
    "T Nagar": (13.0418, 80.2341),
    "Anna Nagar": (13.0850, 80.2101),
    "Adyar": (13.0012, 80.2565),
    "Velachery": (12.9756, 80.2207),
    "Tambaram": (12.9249, 80.1000),
    "Guindy": (13.0108, 80.2121),
    "Porur": (13.0314, 80.1560),
    "Koyambedu": (13.0732, 80.1940),
    "OMR": (12.9605, 80.2450),
    "Mylapore": (13.0337, 80.2697)
}

def get_osrm_route(start, end):
    """
    Returns real road route from OSRM.
    start/end -> (lat, lon)
    """
    lat1, lon1 = start
    lat2, lon2 = end
    url = f"http://router.project-osrm.org/route/v1/driving/{lon1},{lat1};{lon2},{lat2}?overview=full&geometries=geojson"

    try:
        resp = requests.get(url, timeout=10)
        data = resp.json()
        if data["code"] != "Ok":
            return None
        route = data["routes"][0]
        coords = route["geometry"]["coordinates"]
        path = [(lat, lon) for lon, lat in coords]
        return {
            "path": path,
            "distance_km": route["distance"]/1000,
            "duration_min": route["duration"]/60
        }
    except Exception as e:
        print("OSRM Error:", e)
        return None
