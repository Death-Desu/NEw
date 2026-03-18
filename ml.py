import pandas as pd 
import requests
from math import radians, sin, cos, sqrt, atan2

df = pd.read_csv("resources/fire.csv")



cities = {
    "Lucknow": (26.83928, 80.92313),
    "Jaipur": (26.9196, 75.7878),
    "Delhi" : (28.6520, 77.2315)
}


df["acq_date"] = pd.to_datetime(df["acq_date"])

def distance(lat1, lon1, lat2, lon2):

    R = 6371

    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)

    a = sin(dlat/2)**2 + cos(radians(lat1))*cos(radians(lat2))*sin(dlon/2)**2

    c = 2 * atan2(sqrt(a), sqrt(1-a))

    return R * c

rows = []

for date, group in df.groupby("acq_date"):

    for city, (clat, clon) in cities.items():

        fire_count = 0
        total_frp = 0

        for _, fire in group.iterrows():

            d = distance(clat, clon, fire.latitude, fire.longitude)

            if d < 500:   # fires within 500 km
                fire_count += 1
                total_frp += fire.frp

        rows.append({
            "date": date,
            "city": city,
            "fire_count": fire_count,
            "total_frp": total_frp
        })

dataset = pd.DataFrame(rows)

print(dataset.head())



token = "aec3901ebd406cbf3cc93c0a668bb0df"


def get_weather(lat, lon):
    url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={token}"

    response = requests.get(url, timeout= 5)

    data = response.json() 

    return {
            "wind_speed": data["wind"]["speed"],
            "wind_deg": data["wind"]["deg"],
            "humidity": data["main"]["humidity"],
            "temperature": data["main"]["temp"]
        }

import json

risk_results = []
for i, row in dataset.iterrows():
    lat, lon = cities[row["city"]]
    try:
        weather = get_weather(lat, lon)
        row_data = {
            "city": row["city"],
            "date": str(row["date"]),
            "fire_count": int(row["fire_count"]),
            "total_frp": float(row["total_frp"]),
            "temp": weather["temperature"],
            "wind": weather["wind_speed"],
            "humidity": weather["humidity"],
            "risk_score": round((row["fire_count"] * row["total_frp"] * (weather["wind_speed"] / 10)) / 100, 2)
        }
        risk_results.append(row_data)
    except Exception as e:
        print(f"Error processing {row['city']}: {e}")

with open("resources/city_risk.json", "w") as f:
    json.dump(risk_results, f)

print("\nRisk calculation complete. Saved to resources/city_risk.json")

