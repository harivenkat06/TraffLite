# TraffLite 🚦  
### AI-Based Optimal Route & Traffic Congestion Prediction System

TraffLite is an intelligent traffic management system that leverages **computer vision and real-time traffic data** to predict vehicle congestion and optimize routing. The system combines live video analysis with real-time traffic feeds from multiple sources for intelligent route planning.

---

## 📌 Problem Statement
Urban traffic congestion leads to increased travel time, fuel consumption, and pollution. Traditional traffic systems rely on static signals and outdated data, which are often insufficient for real-time traffic control.

TraffLite addresses this by using **real-time vehicle detection, live traffic feeds, and AI-powered congestion analysis** to enable adaptive traffic management.

---

## 🚀 Features
- 🎥 **Real-time vehicle detection** using YOLOv8 computer vision
- 📡 **Multi-source traffic feeds** (Google Maps, Here Maps, OSRM, OpenWeather)
- 📊 **Intelligent congestion prediction** combining image + real-time data
- 🗺️ **Optimized route recommendations** based on live traffic
- ⚡ **Automatic fallback system** - always works even without APIs
- 🌦️ **Weather impact analysis** on traffic flow
- 📱 **Interactive Streamlit dashboard** for visualization

---

## 🧠 Tech Stack
- **Language:** Python 3.8+
- **Computer Vision:** YOLOv8, OpenCV
- **Web Framework:** Streamlit
- **Real-Time Data:** Multiple APIs (Google Maps, Here Maps, OSRM, OpenWeather)
- **Routing:** OSRM (Open Source Routing Machine)
- **Mapping:** Folium

---

## ⚙️ System Workflow
1. **Input:** Select start/end locations and upload traffic images
2. **Image Analysis:** Detect vehicles using YOLOv8 AI model
3. **Real-Time Data:** Fetch live traffic from available APIs
4. **Fusion:** Combine image data + real-time feeds for accuracy
5. **Prediction:** Calculate congestion scores with weather impact
6. **Output:** Recommend optimal route with live insights

---

## 🔄 Real-Time Traffic Integration

### Supported Data Sources
✅ **OSRM** - Free, always available, no API key needed  
✅ **Google Maps** - Paid, real-time traffic speeds  
✅ **Here Maps** - Paid, traffic flow data  
✅ **OpenWeather** - Free tier, weather impact on traffic  
✅ **Simulated Feed** - Built-in fallback, always works  

### Data Fusion Algorithm
- **60%** from image-based vehicle detection
- **40%** from real-time traffic feeds
- **Peak hour multiplier** (7x higher congestion weight)
- **Weather adjustment** for reduced visibility

For detailed setup instructions, see [REALTIME_SETUP.md](REALTIME_SETUP.md)

---

## 📊 Use Cases
- Smart traffic signal control
- Urban traffic monitoring dashboards
- Emergency vehicle route optimization
- Delivery route planning
- Smart city infrastructure
- Traffic congestion analysis

---

## 🛠️ Installation & Setup

### 1. Clone Repository
```bash
git clone https://github.com/harivenkat06/TraffLite.git
cd TraffLite
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Real-Time Traffic (Optional)
Edit `config.py` and add your API keys:
```python
GOOGLE_MAPS_API_KEY = "your_key_here"
HERE_MAPS_API_KEY = "your_key_here"
OPENWEATHER_API_KEY = "your_key_here"
```

**Note:** The system works perfectly without APIs - it will use simulated data automatically!

---

## ▶️ How to Run
```bash
streamlit run app.py
```

Open your browser to `http://localhost:8501`

---

## 📈 Congestion Score Calculation

The system calculates congestion on a **0-100 scale**:

| Score | Status | Recommendation |
|-------|--------|-----------------|
| 0-30 | ✅ Light Traffic | Safe to travel |
| 30-60 | ⚠️ Moderate Traffic | Monitor traffic |
| 60-100 | ❌ Heavy Traffic | Avoid/Find alternative |

### Factors Considered
- Vehicle count from images (car, bus, truck, bike)
- Real-time traffic speed data
- GPS density metrics
- Time of day (peak vs off-peak)
- Route distance
- Weather conditions
- Road jam factors

---

## 🔮 Future Enhancements
- Real-time video stream processing
- Predictive traffic modeling (24h forecast)
- Integration with traffic signals API
- Machine learning-based congestion prediction
- Mobile app for end users
- Multi-city deployment
- Cloud infrastructure scaling

---

## 📸 Usage Example

1. **Start the app** - `streamlit run app.py`
2. **Select locations** - Pick start point and destination
3. **Upload images** - Add traffic images (one per route)
4. **Get results** - View congestion scores and insights
5. **Choose route** - System recommends optimal path with live data

---

## 📝 Configuration

### Environment Variables (Optional)
```bash
export GOOGLE_MAPS_API_KEY="your_key"
export HERE_MAPS_API_KEY="your_key"
export OPENWEATHER_API_KEY="your_key"
```


---

## 🐛 Troubleshooting

**Issue:** "No image detected"
- Ensure image contains vehicles
- Try different image formats (JPG, PNG)

**Issue:** "No real-time traffic data"
- Simulated data will be used automatically
- Add API keys in `config.py` for live data

**Issue:** "API timeout"
- Check internet connection
- Verify API keys are valid
- Check service provider status

---

## 📄 License
[Add your license here]

---

## 🤝 Contributing
Contributions welcome! Please see contributing guidelines.

---


