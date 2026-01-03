import streamlit as st
import tempfile
import cv2
import folium
import numpy as np
from datetime import datetime
from streamlit_folium import st_folium

from traffic_utils import detect_vehicles, simulate_gps_density
from route_utils import LOCATIONS, get_osrm_routes
from congestion_model import predict_congestion

# --------------------------------
# PAGE CONFIG
# --------------------------------
st.set_page_config(page_title="AI Traffic Route Optimizer", layout="wide")

st.title("🚦 AI-Based Traffic Route Optimizer")

# --------------------------------
# LOCATION SELECTION
# --------------------------------
col1, col2 = st.columns(2)
with col1:
    start = st.selectbox("Start Location", list(LOCATIONS.keys()))
with col2:
    end = st.selectbox("Destination", list(LOCATIONS.keys()))

# --------------------------------
# MAP INITIALIZATION
# --------------------------------
m = folium.Map(location=LOCATIONS[start], zoom_start=12)

folium.Marker(LOCATIONS[start], icon=folium.Icon(color="green"), tooltip="Start").add_to(m)
folium.Marker(LOCATIONS[end], icon=folium.Icon(color="red"), tooltip="End").add_to(m)

# --------------------------------
# ROUTE FETCHING (FIXED)
# --------------------------------
routes = []
if start != end:
    routes = get_osrm_routes(LOCATIONS[start], LOCATIONS[end])

    colors = ["blue", "purple", "orange"]
    for i, r in enumerate(routes):
        folium.PolyLine(
            r["path"],
            color=colors[i],
            weight=4,
            tooltip=f"Route {i+1}"
        ).add_to(m)

# --------------------------------
# IMAGE UPLOAD
# --------------------------------
st.subheader("📷 Upload Traffic Images (One per Route)")
images = st.file_uploader(
    "Upload images", type=["jpg", "png"], accept_multiple_files=True
)

route_scores = []

# --------------------------------
# IMAGE + ML PROCESSING
# --------------------------------
if images and routes:
    for i, img in enumerate(images[:3]):
        temp = tempfile.NamedTemporaryFile(delete=False)
        temp.write(img.read())
        temp.close()

        image, counts, _ = detect_vehicles(temp.name)
        distance = routes[i]["distance"]
        gps_data = simulate_gps_density(distance)
        gps_density = gps_data["density"]
        hour = datetime.now().hour

        congestion_score = predict_congestion(
            vehicle_count=sum(counts.values()),
            gps_density=gps_density,
            hour=hour,
            distance=distance
        )

        route_scores.append({
            "route": routes[i],
            "score": congestion_score
        })

        st.subheader(f"Route {i+1}")
        st.image(cv2.cvtColor(image, cv2.COLOR_BGR2RGB), use_column_width=True)
        st.write("Vehicle Count:", counts)
        st.write("GPS Density:", gps_density)
        st.write("Congestion Score:", round(congestion_score, 2))

# --------------------------------
# OPTIMAL ROUTE
# --------------------------------
if route_scores:
    best = min(route_scores, key=lambda x: x["score"])
    folium.PolyLine(
        best["route"]["path"],
        color="green",
        weight=8,
        tooltip="Optimal Route"
    ).add_to(m)
    st.success("✅ Optimal Route Selected")

# --------------------------------
# MAP DISPLAY
# --------------------------------
st.subheader("🗺️ Route Map")
st_folium(m, height=550, width=1200)
