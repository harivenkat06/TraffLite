import requests

LOCATIONS = {
    "Chennai Central": [13.0827, 80.2707],
    "T Nagar": [13.0418, 80.2341],
    "Velachery": [12.9756, 80.2207],
    "Tambaram": [12.9249, 80.1000]
}

def get_osrm_routes(start, end):
    url = f"http://router.project-osrm.org/route/v1/driving/{start[1]},{start[0]};{end[1]},{end[0]}?overview=full&alternatives=true&geometries=geojson"

    try:
        res = requests.get(url).json()
        routes = []

        for i, r in enumerate(res["routes"]):
            routes.append({
                "name": f"Route {i+1}",
                "path": [[p[1], p[0]] for p in r["geometry"]["coordinates"]],
                "distance": r["distance"] / 1000
            })

        return routes
    except:
        return []
