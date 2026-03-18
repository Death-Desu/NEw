import requests 
import geopandas as gpd 
from shapely.geometry import Point
import csv
import io
import reverse_geocoder as rg
import pandas as pd
import sys
from land_filter import *
from fire_math import calculate_aqi_impact, time_to_reach, distance, get_earliest_arrival, calculate_aqi_hike
from weather import get_weather

if __name__ == "__main__":
    if len(sys.argv) > 1:
        city = sys.argv[1]
    else:
        if sys.stdin.isatty():
            city = input("Enter the name of the city: ")
        else:
            city = "Delhi"

    print(f"Analyzing fire impact for: {city}")

    shp_path = "resources/ne_110m_admin_0_countries/ne_110m_admin_0_countries.shp"
    try:
        file = gpd.read_file(shp_path)
    except Exception as e:
        shp_path = "S_Hackathon/resources/ne_110m_admin_0_countries/ne_110m_admin_0_countries.shp"
        file = gpd.read_file(shp_path)

    india = file[file["ADMIN"] == "India"]
    polygon = india.geometry.iloc[0]

    fires_india = []
    api = "/api/area/csv/b5e1e510899bfadc8801b68bd982378c/VIIRS_SNPP_NRT/68,6,97,37/1"
    url = f"https://firms.modaps.eosdis.nasa.gov{api}"

    response = requests.get(url, timeout=60)
    csv_data = csv.DictReader(io.StringIO(response.text))

    if response.status_code == 200:
        for fire in csv_data:
            try:
                lon = float(fire["longitude"])
                lat = float(fire["latitude"])
                point = Point(lon, lat)
                if polygon.contains(point):
                    fires_india.append({
                        "longitude" : fire["longitude"],
                        "latitude" : fire["latitude"],
                        "brightness" : fire["bright_ti4"],
                        "firepower" : fire["frp"],
                        "daynight" : fire["daynight"]
                    })
            except:
                continue
    else: 
        print(f"Error occurred fetching FIRMS data: {response.status_code}")
        exit()

    if not fires_india:
        print("No active fires detected in India region.")
        exit()

    df = pd.DataFrame(fires_india)
    df["latitude"] = df["latitude"].astype(float)
    df["longitude"] = df["longitude"].astype(float)
    df["firepower"] = df["firepower"].astype(float)
    df["brightness"] = df["brightness"].astype(float)

    try:
        df["is_agri"] = df.apply(lambda row: is_agriculture(row["latitude"], row["longitude"]), axis=1)
        df = df[df["is_agri"] == True]
    except Exception as e:
        print(f"Warning: Agriculture filtering failed ({e}). Proceeding with all fires.")

    df["frp"] = df["firepower"]

    city_data = get_weather(city)
    if city_data is None:
        print("❌ Failed to fetch weather data. Check city name or API.")
        exit()

    city_lat = city_data.get("city_lat", 28.65)
    city_lon = city_data.get("city_lon", 77.23)
    wind_deg = city_data["wind_deg"]
    wind_speed = city_data["wind_speed"]

    arrival_time = get_earliest_arrival(df, city_lat, city_lon, wind_speed, wind_deg)

    if arrival_time is None:
        print("No fire impact expected based on current wind direction.")
    else:
        print("Earliest pollution arrival:", round(arrival_time, 2), "hours")
    
    pm, aqi_hike = calculate_aqi_hike(df, city_lat, city_lon, wind_deg, wind_speed)
    
    print("PM2.5 Increase:", round(pm, 2), "µg/m³")
    print("AQI Hike:", aqi_hike )
