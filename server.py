from flask import Flask, request, jsonify
from flask_cors import CORS
import subprocess
import sys
import json
import os
import pandas as pd

app = Flask(__name__)
CORS(app)

def run_script(cmd):
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        return jsonify({"output": result.stdout, "error": result.stderr})
    except Exception as e:
        return jsonify({"error": str(e)})

@app.route('/api/city-status', methods=['GET'])
def city_status():
    risk_file = "resources/city_risk.json"
    aqi_file = "indian_city_aqi.csv"
    
    if not os.path.exists(risk_file):
        return jsonify([])
    
    # Load primary risk/prediction data
    try:
        with open(risk_file, "r") as f:
            risk_data = json.load(f)
            
        # Load Current AQI if it exists
        aqi_lookup = {}
        if os.path.exists(aqi_file):
            df = pd.read_csv(aqi_file)
            for _, row in df.iterrows():
                aqi_lookup[row["City Name"]] = row["AQI Value"]
        
        # Merge data
        results = []
        for city in risk_data:
            current_aqi = aqi_lookup.get(city["city"], 0)
            predicted_hike = city.get("predicted_hike", 0)
            
            results.append({
                "city": city["city"],
                "lat": city["lat"],
                "lon": city["lon"],
                "temp": city["temp"],
                "wind": city["wind"],
                "risk": city["risk_score"],
                "weather": city["weather"],
                "current_aqi": current_aqi,
                "future_aqi": round(current_aqi + predicted_hike, 1),
                "predicted_hike": predicted_hike
            })
        return jsonify(results)
    except:
        return jsonify([])

@app.route('/api/aqi-alerts', methods=['GET'])
def aqi_alerts():
    if not os.path.exists("indian_city_aqi.csv"):
        return jsonify([])
    try:
        df = pd.read_csv("indian_city_aqi.csv")
        # Find high AQI cities (Severe > 300)
        alerts = df[df["AQI Value"] > 300].to_dict('records')
        return jsonify(alerts)
    except:
        return jsonify([])

@app.route('/run/fire', methods=['POST'])
def run_fire():
    return run_script([sys.executable, "fire.py"])

@app.route('/run/weather', methods=['POST'])
def run_weather():
    city = request.json.get('city', 'Delhi')
    return run_script([sys.executable, "weather.py", city])

@app.route('/run/ml', methods=['POST'])
def run_ml():
    return run_script([sys.executable, "ml.py"])

@app.route('/run/aqi', methods=['POST'])
def run_aqi():
    return run_script([sys.executable, "generate_aqi.py"])

if __name__ == '__main__':
    app.run(port=5000, debug=True)
