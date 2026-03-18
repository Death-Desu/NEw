<<<<<<< HEAD
import requests 
import geopandas as gpd 
from shapely.geometry import Point
import csv
import io
import reverse_geocoder as rg

if __name__ == "__main__":
    file = gpd.read_file("resources/ne_110m_admin_0_countries/ne_110m_admin_0_countries.shp")

    india = file[file["ADMIN"] == "India"]

    polygon = india.geometry.iloc[0]

    fires_india = []

    api = "/api/area/csv/b5e1e510899bfadc8801b68bd982378c/VIIRS_SNPP_NRT/68,6,97,37/1"
    url = f"https://firms.modaps.eosdis.nasa.gov{api}"

    response = requests.get(url, timeout=60)

    csv_data = csv.DictReader(io.StringIO(response.text))

    if response.status_code == 200:
        for fire in csv_data:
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
    else: 
        print("Error occured")

    place = []
    cd = []
    for fire in fires_india:
        lon, lat = float(fire["longitude"]), float(fire["latitude"])
        cd.append((lat,lon))


    data = rg.search(cd)
    for i in data:
        place.append({
            "location" : i["name"],
            "state" : i["admin1"]
        })

    print("Fires occured in: \n")
    print(place)
=======
import requests 
import geopandas as gpd 
from shapely.geometry import Point
import csv
import io
import reverse_geocoder as rg
import pandas as pd
from land_filter import *
from fire_math import calculate_aqi_impact, time_to_reach, distance, get_earliest_arrival,calculate_aqi_hike
from weather import get_weather

if __name__ == "__main__":
    city = input("Enter the name of the city: ") #placeholder, city to be taken from UI

    file = gpd.read_file("S_Hackathon/resources/ne_110m_admin_0_countries/ne_110m_admin_0_countries.shp")

    india = file[file["ADMIN"] == "India"]

    polygon = india.geometry.iloc[0]

    fires_india = []

    api = "/api/area/csv/b5e1e510899bfadc8801b68bd982378c/VIIRS_SNPP_NRT/68,6,97,37/1"
    url = f"https://firms.modaps.eosdis.nasa.gov{api}"

    response = requests.get(url, timeout=60)

    csv_data = csv.DictReader(io.StringIO(response.text))

    if response.status_code == 200:
        for fire in csv_data:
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
    else: 
        print("Error occured")

    df = pd.DataFrame(fires_india)

    df["latitude"] = df["latitude"].astype(float)
    df["longitude"] = df["longitude"].astype(float)
    df["firepower"] = df["firepower"].astype(float)
    df["brightness"] = df["brightness"].astype(float)

    df["is_agri"] = df.apply(lambda row: is_agriculture(row["latitude"], row["longitude"]), axis=1)

    df = df[df["is_agri"] == True]

    df["frp"] = df["firepower"].astype(float)

    city_data = get_weather(city)
    if city_data is None:
        print("❌ Failed to fetch weather data. Check city name or API.")
        exit()

    city_lat = city_data["city_lat"]
    city_lon = city_data["city_lon"]
    wind_deg = city_data["wind_deg"]
    wind_speed = city_data["wind_speed"]

    #have to pass coordinates of two cities to get the distance between them
    arrival_time = get_earliest_arrival(df, city_lat, city_lon,wind_speed, wind_deg)

    if arrival_time is None:
        print("No fire impact expected")
    else:
        print("Earliest pollution arrival:", round(arrival_time, 2), "hours")
    
    pm, aqi_hike = calculate_aqi_hike(df, city_lat, city_lon, wind_deg, wind_speed)
    
    print("PM2.5 Increase:", round(pm, 2), "µg/m³")
    print("AQI Hike:", aqi_hike )
>>>>>>> semi-complete
