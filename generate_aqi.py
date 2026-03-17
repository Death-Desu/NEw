import csv
import random
from datetime import datetime

cities = [
    ("Delhi", "Delhi", 350, 450),
    ("Mumbai", "Maharashtra", 100, 200),
    ("Kolkata", "West Bengal", 150, 250),
    ("Chennai", "Tamil Nadu", 50, 150),
    ("Bengaluru", "Karnataka", 40, 120),
    ("Hyderabad", "Telangana", 60, 160),
    ("Pune", "Maharashtra", 80, 180),
    ("Ahmedabad", "Gujarat", 120, 220),
    ("Jaipur", "Rajasthan", 110, 210),
    ("Lucknow", "Uttar Pradesh", 200, 350),
    ("Kanpur", "Uttar Pradesh", 220, 360),
    ("Nagpur", "Maharashtra", 70, 150),
    ("Indore", "Madhya Pradesh", 60, 140),
    ("Thane", "Maharashtra", 90, 190),
    ("Bhopal", "Madhya Pradesh", 80, 160),
    ("Visakhapatnam", "Andhra Pradesh", 50, 120),
    ("Patna", "Bihar", 250, 400),
    ("Vadodara", "Gujarat", 100, 180),
    ("Ghaziabad", "Uttar Pradesh", 300, 450),
    ("Ludhiana", "Punjab", 130, 230),
    ("Agra", "Uttar Pradesh", 180, 280),
    ("Nashik", "Maharashtra", 60, 130),
    ("Faridabad", "Haryana", 250, 420),
    ("Meerut", "Uttar Pradesh", 200, 340),
    ("Rajkot", "Gujarat", 90, 170)
]

def get_category(aqi):
    if aqi <= 50: return "Good"
    elif aqi <= 100: return "Satisfactory"
    elif aqi <= 200: return "Moderate"
    elif aqi <= 300: return "Poor"
    elif aqi <= 400: return "Very Poor"
    else: return "Severe"

def generate_data():
    date = datetime.now().strftime("%Y-%m-%d")
    data = []
    
    for city, state, min_aqi, max_aqi in cities:
        # Generate varied AQI per city characteristic ranges
        aqi = random.randint(min_aqi, max_aqi)
        category = get_category(aqi)
        
        # Approximate realistic pollutant distributions scaled by AQI
        pm25 = round(aqi * random.uniform(0.4, 0.7), 1)
        pm10 = round(aqi * random.uniform(0.7, 1.2), 1)
        no2 = round(aqi * random.uniform(0.1, 0.3), 1)
        so2 = round(aqi * random.uniform(0.05, 0.15), 1)
        co = round(aqi * random.uniform(0.005, 0.015), 2)
        o3 = round(aqi * random.uniform(0.1, 0.25), 1)
        
        data.append([city, state, date, aqi, category, pm25, pm10, no2, so2, co, o3])
        
    return data

data = generate_data()
data.sort(key=lambda x: x[3], reverse=True)

with open('d:/0_PROJ/Noida_hackathon/indian_city_aqi.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['City Name', 'State', 'Date', 'AQI Value', 'AQI Category', 'PM2.5 level', 'PM10 level', 'NO2 level', 'SO2 level', 'CO level', 'Ozone (O3) level'])
    writer.writerows(data)
