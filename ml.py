import pandas as pd 
import requests
from math import radians, sin, cos, sqrt, atan2

df = pd.read_csv("S_Hackathon/resources/fire.csv")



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
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={token}"

    response = requests.get(url, timeout= 5)

    data = response.json() 

    return {
            "wind_speed": data["wind"]["speed"],
            "wind_deg": data["wind"]["deg"],
            "humidity": data["main"]["humidity"],
            "temperature": data["main"]["temp"]
        }

for i, row in dataset.iterrows():

    lat, lon = cities[row["city"]]

    weather = get_weather(lat, lon)

    dataset.loc[i, "wind_speed"] = weather["wind_speed"]
    dataset.loc[i, "wind_deg"] = weather["wind_deg"]
    dataset.loc[i, "humidity"] = weather["humidity"]
    dataset.loc[i, "temperature"] = weather["temperature"]

