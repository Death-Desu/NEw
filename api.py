from fastapi import FastAPI 
from pydantic import BaseModel

import requests
import geopandas as gpd
from shapely.geometry import Point
import csv, io
import pandas as pd

from weather import get_weather
from land_filter import is_agriculture
from fire_math import get_earliest_arrival, calculate_aqi_hike

file = gpd.read_file("S_Hackathon/resources/ne_110m_admin_0_countries/ne_110m_admin_0_countries.shp")
india = file[file["ADMIN"] == "India"]
polygon = india.geometry.iloc[0]


app = FastAPI()

class CityRequest(BaseModel):
    city : str


@app.post("/predict")
def predict(data: CityRequest):
    city = data.city

    
    city_data = get_weather(city)
    if city_data is None:
        return {"error": "Invalid city or weather API failed"}
    
    city_lat = city_data["city_lat"]
    city_lon = city_data["city_lon"]
    wind_deg = city_data["wind_deg"]
    wind_speed = city_data["wind_speed"]

    fires_india = []
    api = "/api/area/csv/b5e1e510899bfadc8801b68bd982378c/VIIRS_SNPP_NRT/68,6,97,37/1"
    url = f"https://firms.modaps.eosdis.nasa.gov{api}"

    response = requests.get(url, timeout=60)
    csv_data = csv.DictReader(io.StringIO(response.text))

    if response.status_code != 200:
        return {"error": "Fire data API failed"}
    
    for fire in csv_data:
        lon = float(fire["longitude"])
        lat = float(fire["latitude"])

        if polygon.contains(Point(lon, lat)):
            fires_india.append({
                "latitude": lat,
                "longitude": lon,
                "frp": float(fire["frp"])
            })

    df = pd.DataFrame(fires_india)

    if df.empty:
        return {
            "arrival_time": None,
            "pm25_increase": 0,
            "aqi_hike": 0,
            "message": "No active fires"
        }
    

    df["is_agri"] = df.apply(
        lambda row: is_agriculture(row["latitude"], row["longitude"]),
        axis=1
    )

    df = df[df["is_agri"] == True]

    if df.empty:
        return {
            "arrival_time": None,
            "pm25_increase": 0,
            "aqi_hike": 0,
            "message": "No relevant agricultural fires"
        }

    arrival_time = get_earliest_arrival(df, city_lat, city_lon, wind_speed, wind_deg)
    pm, aqi_hike = calculate_aqi_hike(df, city_lat, city_lon, wind_deg, wind_speed)

    return {
        "arrival_time": round(arrival_time, 2) if arrival_time else None,
        "pm25_increase": round(pm, 2),
        "aqi_hike": round(aqi_hike, 2)
    }