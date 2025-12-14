import streamlit as st
import cv2
import tempfile
import pandas as pd
import folium
from streamlit_folium import st_folium
import joblib

from traffic_utils import detect_vehicles, get_density_level, log_result
from route_utils import LOCATIONS, get_osrm_route

# -----------------------------
# Page config
# -----------------------------
st.set_page_config(page_title="Chennai Traffic Optimizer", layout="wide")

# -----------------------------
# Dark theme styling
# -----------------------------
# -----------------------------
# Vehicle Detection Section (Multiple Images)
# -----------------------------
# -----------------------------
# Vehicle Detection Section (Multiple Images)
# -----------------------------
st.subheader("📷 Upload Traffic Images")

uploaded_files = st.file_uploader(
    "Upload traffic images", type=["jpg","jpeg","png"], accept_multiple_files=True
)

VEHICLE_CLASSES = ['car','bus','truck','motorcycle','bicycle']
VEHICLE_WEIGHTS = {
    'car': 1,
    'motorcycle': 0.5,
    'bus': 3,
    'truck': 4,
    'bicycle': 0.2
}

if uploaded_files:
    results_list = []

    for idx, uploaded_file in enumerate(uploaded_files, start=1):
        route_label = f"Route{idx}"
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".jpg")
        temp_file.write(uploaded_file.read())
        temp_file.close()

        st.write(f"Analyzing image: **{route_label} ({uploaded_file.name})** ...")
        try:
            processed_image, vehicle_counts, total_vehicles = detect_vehicles(temp_file.name)
            density = get_density_level(total_vehicles)

            processed_image = cv2.cvtColor(processed_image, cv2.COLOR_BGR2RGB)

            # Compute weighted score
            weighted_score = sum(vehicle_counts.get(v, 0) * VEHICLE_WEIGHTS[v] for v in VEHICLE_CLASSES)

            # Store results
            results_list.append({
                "route_label": route_label,
                "file_name": uploaded_file.name,
                "image": processed_image,
                "vehicle_counts": vehicle_counts,
                "total_vehicles": total_vehicles,
                "weighted_score": weighted_score,
                "density": density
            })

            col1, col2 = st.columns(2)
            with col1:
                st.image(processed_image, caption=f"{route_label}: {uploaded_file.name}", use_column_width=True)
            with col2:
                st.metric("Total Vehicles", total_vehicles)
                st.write("### Vehicle Counts by Type")
                for k, v in vehicle_counts.items():
                    st.write(f"- {k.capitalize()}: {v}")
                st.metric("Traffic Density", density)

            log_result(total_vehicles, density)

        except Exception as e:
            st.error(f"Error during vehicle detection: {e}")

    # -----------------------------
    # Suggest optimal route based on weighted traffic
    # -----------------------------
    if results_list:
        optimal_route = min(results_list, key=lambda x: x["weighted_score"])
        st.markdown("---")
        st.subheader(f"✅ Suggested Optimal Route: {optimal_route['route_label']}")
        st.image(optimal_route["image"], caption=f"{optimal_route['file_name']} (Weighted Score: {optimal_route['weighted_score']:.1f})")
        st.write("### Vehicle Counts")
        for k, v in optimal_route["vehicle_counts"].items():
            st.write(f"- {k.capitalize()}: {v}")
        st.metric("Traffic Density", optimal_route["density"])




# -----------------------------
# Route Optimization
# -----------------------------
st.subheader("🗺️ Route Optimization in Chennai")
col1, col2 = st.columns(2)
with col1:
    start_name = st.selectbox("🚩 Start Location", LOCATIONS.keys())
with col2:
    end_name = st.selectbox("🏁 Destination", LOCATIONS.keys())

avg_speed = st.slider("🚗 Average Speed (km/h)", 10, 80, 35)
hour = st.slider("⏰ Hour of Day", 0, 23, 17)

# Map initialization
m = folium.Map(location=[13.0827, 80.2707], zoom_start=11)
start = LOCATIONS[start_name]
end = LOCATIONS[end_name]
folium.Marker(start, tooltip=start_name, icon=folium.Icon(color="green")).add_to(m)
folium.Marker(end, tooltip=end_name, icon=folium.Icon(color="red")).add_to(m)

if start_name != end_name:
    route = get_osrm_route(start, end)
    if route:
        folium.PolyLine(route["path"], color="#00FFF5", weight=5, tooltip="Optimal Route").add_to(m)

        features = pd.DataFrame([{
            "avg_speed": avg_speed,
            "vehicle_density": total_vehicles,
            "hour": hour
        }])
        congestion = model.predict(features)[0]
        levels = {0:"🟢 Low",1:"🟡 Medium",2:"🔴 High"}

        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.subheader("📈 Route Analysis")
        c1,c2,c3,c4 = st.columns(4)
        c1.metric("📏 Distance (km)", f"{route['distance_km']:.2f}")
        c2.metric("⏱ Base ETA (min)", f"{route['duration_min']:.1f}")
        c3.metric("🚦 Traffic ETA (min)", f"{route['duration_min']*1.4:.1f}")
        c4.metric("🛑 Predicted Congestion", levels[congestion])
        st.markdown("</div>", unsafe_allow_html=True)

# Render map
st_folium(m, height=550, width=1200)
