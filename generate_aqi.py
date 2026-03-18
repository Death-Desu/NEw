import csv
import random
import json
import os
from datetime import datetime

# Load the master city list
CITY_JSON = "resources/cities.json"

def get_category(aqi):
    if aqi <= 50: return "Good"
    elif aqi <= 100: return "Satisfactory"
    elif aqi <= 200: return "Moderate"
    elif aqi <= 300: return "Poor"
    elif aqi <= 400: return "Very Poor"
    else: return "Severe"

def load_cities():
    if not os.path.exists(CITY_JSON):
        print("Error: resources/cities.json not found.")
        return []
    with open(CITY_JSON, "r") as f:
        return json.load(f)

def generate_data():
    date = datetime.now().strftime("%Y-%m-%d")
    data = []
    cities = load_cities()
    
    # Define characteristic ranges for specific cities to keep them realistic
    ranges = {
        "Delhi": (350, 480),
        "Mumbai": (100, 200),
        "Ghaziabad": (320, 480),
        "Lucknow": (220, 380),
        "Patna": (250, 420),
        "Kolkata": (150, 280),
        "Varanasi": (200, 350) # Added specific range for Varanasi
    }
    
    for city_obj in cities:
        name = city_obj["city"]
        state = city_obj.get("state", "India")
        
        # Use specific range or a sensible default
        min_aqi, max_aqi = ranges.get(name, (80, 250))
        
        aqi = random.randint(min_aqi, max_aqi)
        category = get_category(aqi)
        
        pm25 = round(aqi * random.uniform(0.4, 0.7), 1)
        pm10 = round(aqi * random.uniform(0.7, 1.2), 1)
        no2 = round(aqi * random.uniform(0.1, 0.3), 1)
        so2 = round(aqi * random.uniform(0.05, 0.15), 1)
        co = round(aqi * random.uniform(0.005, 0.015), 2)
        o3 = round(aqi * random.uniform(0.1, 0.25), 1)
        
        data.append([name, state, date, aqi, category, pm25, pm10, no2, so2, co, o3])
    return data

data = generate_data()
data.sort(key=lambda x: x[3], reverse=True)

with open('indian_city_aqi.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['City Name', 'State', 'Date', 'AQI Value', 'AQI Category', 'PM2.5 level', 'PM10 level', 'NO2 level', 'SO2 level', 'CO level', 'Ozone (O3) level'])
    writer.writerows(data)

print(f"AQI data generation complete for {len(data)} cities: indian_city_aqi.csv")
