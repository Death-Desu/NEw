import pandas as pd 
import requests
import json
import os
from math import radians, sin, cos, sqrt, atan2
from fire_math import calculate_aqi_hike

# Constants
CITY_JSON = "resources/cities.json"
FIRE_CSV = "resources/fire.csv"
OUTPUT_JSON = "resources/city_risk.json"
WEATHER_TOKEN = "aec3901ebd406cbf3cc93c0a668bb0df"

def distance(lat1, lon1, lat2, lon2):
    R = 6371
    dlat, dlon = radians(lat2 - lat1), radians(lon2 - lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1))*cos(radians(lat2))*sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    return R * c

def get_weather(lat, lon):
    url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={WEATHER_TOKEN}&units=metric"
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            return {
                "wind_speed": data["wind"]["speed"],
                "wind_deg": data["wind"]["deg"],
                "humidity": data["main"]["humidity"],
                "temperature": data["main"]["temp"],
                "description": data["weather"][0]["description"]
            }
    except Exception as e:
        print(f"Weather error for {lat},{lon}: {e}")
    return None

def calculate_risk():
    if not os.path.exists(CITY_JSON) or not os.path.exists(FIRE_CSV):
        print("Missing required files.")
        return

    # Load cities
    with open(CITY_JSON, "r") as f:
        cities = json.load(f)

    # Load fire data
    df = pd.read_csv(FIRE_CSV)
    df["acq_date"] = pd.to_datetime(df["acq_date"])
    df["latitude"] = df["latitude"].astype(float)
    df["longitude"] = df["longitude"].astype(float)
    df["frp"] = df["frp"].astype(float)
    
    latest_date = df["acq_date"].max()
    print(f"Calculating Risk for {latest_date.date()} across {len(cities)} cities...")
    
    group = df[df["acq_date"] == latest_date]
    risk_results = []

    for city in cities:
        cname, clat, clon = city["city"], city["lat"], city["lon"]
        fire_count, total_frp = 0, 0

        # Optimization: Filter fires within 600km first for aqi hike logic consistency
        for _, fire in group.iterrows():
            d = distance(clat, clon, fire.latitude, fire.longitude)
            if d < 600:
                fire_count += 1
                total_frp += fire.frp

        # Get live weather
        weather = get_weather(clat, clon)
        if weather:
            # Risk score calculation
            risk_score = round((fire_count * total_frp * (weather["wind_speed"] + 1)) / 1000, 2)
            
            # Predict AQI Hike based on latest fires
            _, aqi_hike = calculate_aqi_hike(group, clat, clon, weather["wind_deg"], weather["wind_speed"])
            
            risk_results.append({
                "city": cname,
                "lat": clat,
                "lon": clon,
                "date": str(latest_date.date()),
                "fire_count": fire_count,
                "total_frp": round(total_frp, 2),
                "temp": weather["temperature"],
                "wind": weather["wind_speed"],
                "humidity": weather["humidity"],
                "weather": weather["description"],
                "risk_score": risk_score,
                "predicted_hike": round(aqi_hike, 1)
            })
            print(f"City: {cname} | Risk: {risk_score} | Hike: {aqi_hike}")

    with open(OUTPUT_JSON, "w") as f:
        json.dump(risk_results, f)
    
    print("\nRisk calculation complete.")

if __name__ == "__main__":
    calculate_risk()
