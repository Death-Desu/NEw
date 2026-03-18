from flask import Flask, request, jsonify
from flask_cors import CORS
import subprocess

app = Flask(__name__)
CORS(app)

def run_script(cmd):
    try:
        # Run command and capture output
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        
        # Check if the process exited with an error
        if result.returncode != 0:
             return jsonify({
                 "success": False, 
                 "output": result.stdout, 
                 "error": result.stderr
             })
             
        return jsonify({
            "success": True, 
            "output": result.stdout
        })
    except subprocess.TimeoutExpired as e:
        return jsonify({"success": False, "error": f"Script timed out. Output so far: {e.stdout}"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

CITIES = {
    "Lucknow": (26.83928, 80.92313),
    "Jaipur": (26.9196, 75.7878),
    "Delhi" : (28.6520, 77.2315)
}

@app.route('/api/city-status', methods=['GET'])
def city_status():
    import requests
    token = "aec3901ebd406cbf3cc93c0a668bb0df"
    results = []
    # Load ML results if they exist for risk scores
    import json, os
    risk_data = {}
    if os.path.exists("resources/city_risk.json"):
        with open("resources/city_risk.json", "r") as f:
            for r in json.load(f):
                risk_data[r["city"]] = r["risk_score"]

    for city, (lat, lon) in CITIES.items():
        try:
            url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={token}&units=metric"
            resp = requests.get(url, timeout=5).json()
            results.append({
                "city": city,
                "lat": lat,
                "lon": lon,
                "temp": resp["main"]["temp"],
                "humidity": resp["main"]["humidity"],
                "wind": resp["wind"]["speed"],
                "weather": resp["weather"][0]["description"],
                "risk": risk_data.get(city, "Run ML to update")
            })
        except:
            results.append({ "city": city, "lat": lat, "lon": lon, "error": "Offline" })
    return jsonify(results)

@app.route('/run/fire', methods=['POST'])
def run_fire():
    return run_script(["python", "fire.py"])

@app.route('/run/weather', methods=['POST'])
def run_weather():
    city = request.json.get("city", "Delhi") if request.json else "Delhi"
    return run_script(["python", "weather.py", city])

@app.route('/run/ml', methods=['POST'])
def run_ml():
    return run_script(["python", "ml.py"])

@app.route('/run/aqi', methods=['POST'])
def run_aqi():
    return run_script(["python", "generate_aqi.py"])

if __name__ == '__main__':
    app.run(port=5000, debug=True)
