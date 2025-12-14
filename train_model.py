import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import joblib

data = pd.read_csv("traffic_data.csv")

X = data[["avg_speed", "vehicle_density", "hour"]]
y = data["congestion"]

model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X, y)

joblib.dump(model, "model.pkl")
print("Model trained successfully!")
