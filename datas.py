import pandas as pd 
import requests
from math import radians, sin, cos, sqrt, atan2
from land_filter import *

df = pd.read_csv("S_Hackathon/resources/fire.csv")
df = df.sample(n=5000, random_state=42)
df["acq_date"] = pd.to_datetime(df["acq_date"])
df = df[df.apply(lambda x: is_agriculture(x["latitude"], x["longitude"]), axis=1)]

cities = {
    "Jaipur": (26.9196, 75.7878),
    "Delhi" : (28.6520, 77.2315),
    "Ludhiana" : (30.91204, 75.85379),
    "Amritsar" : (31.62234, 74.87534),
    "Agra" : (27.18333, 78.01667), 
    "Kanpur" : (26.46523, 80.34975),
    "Patiala" : (30.33625, 76.3922),
    "Meerut" : (28.98002, 77.70636)
}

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

for i, row in dataset.iterrows():

    lat, lon = cities[row["city"]]

    weather = get_weather(lat, lon)

    dataset.loc[i, "wind_speed"] = weather["wind_speed"]
    dataset.loc[i, "wind_deg"] = weather["wind_deg"]
    dataset.loc[i, "humidity"] = weather["humidity"]
    dataset.loc[i, "temperature"] = weather["temperature"]


token_aqi = "bb581a44046b921ad7422f2a84e3c88adc8bac8b"

city_list = ["lucknow", "delhi", "jaipur"]
rows = []

for city in city_list:

    url = f"https://api.waqi.info/feed/{city}/?token={token_aqi}"

    data = requests.get(url).json()

    if data["status"] == "ok":

        forecast = data["data"]["forecast"]["daily"]["pm25"]

        for item in forecast:

            rows.append({
                "city": city.title(),
                "date": item["day"],
                "pm25": item["avg"]
            })

aqi_df = pd.DataFrame(rows)

aqi_df["date"] = pd.to_datetime(aqi_df["date"])

print(aqi_df.head())

dataset = dataset.merge(
    aqi_df,
    on=["date","city"],
    how="left"
)

dataset["pm25_next_day"] = dataset.groupby("city")["pm25"].shift(-1)

dataset.to_csv("final_dataset.csv", index=False)