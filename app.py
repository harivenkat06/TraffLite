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
from realtime_traffic import RealTimeTrafficFeed, get_traffic_insights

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
        
        # Get real-time traffic data
        start_lat, start_lon = routes[i]["path"][0]
        with st.spinner(f"🔄 Fetching real-time traffic data for Route {i+1}..."):
            realtime_data = RealTimeTrafficFeed.fetch_all_available(
                lat=start_lat,
                lon=start_lon,
                route_distance_km=distance,
                vehicle_count=sum(counts.values())
            )

        congestion_score = predict_congestion(
            vehicle_count=sum(counts.values()),
            gps_density=gps_density,
            hour=hour,
            distance=distance,
            realtime_data=realtime_data
        )
        
        # Get traffic insights
        traffic_insights = get_traffic_insights(realtime_data)

        route_scores.append({
            "route": routes[i],
            "score": congestion_score,
            "realtime_data": realtime_data,
            "insights": traffic_insights
        })

        st.subheader(f"Route {i+1}")
        st.image(cv2.cvtColor(image, cv2.COLOR_BGR2RGB), use_column_width=True)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Vehicle Count", sum(counts.values()))
        with col2:
            st.metric("GPS Density", gps_density)
        with col3:
            st.metric("Congestion Score", congestion_score)
        
        st.write("**Vehicle Breakdown:**", counts)
        st.write("**GPS Data:**", gps_data)
        
        # Display traffic insights
        st.write("**Traffic Status:**")
        left_col, right_col = st.columns(2)
        
        with left_col:
            st.write(f"🚦 Status: **{traffic_insights['status']}**")
            st.write(f"📋 Recommendation: {traffic_insights['recommendation']}")
        
        with right_col:
            for detail in traffic_insights['details']:
                st.write(f"• {detail}")
        
        # Show real-time data sources
        if realtime_data.get("sources"):
            st.write(f"**Data Sources:** {', '.join(realtime_data['sources'])}")

# --------------------------------
# OPTIMAL ROUTE
# --------------------------------
if route_scores:
    best = min(route_scores, key=lambda x: x["score"])
    
    with st.expander("📊 Detailed Analysis", expanded=True):
        analysis_col1, analysis_col2 = st.columns(2)
        
        with analysis_col1:
            st.write("### Selected Route Details")
            st.metric("Congestion Score", best["score"])
            st.write(f"**Status:** {best['insights']['status']}")
            st.write(f"**Recommendation:** {best['insights']['recommendation']}")
        
        with analysis_col2:
            st.write("### Additional Insights")
            for detail in best['insights']['details']:
                st.write(f"• {detail}")
            
            if best['realtime_data'].get('sources'):
                st.write(f"**Active Data Sources:** {', '.join(best['realtime_data']['sources'])}")
    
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
