import requests 

import sys

city = sys.argv[1] if len(sys.argv) > 1 else input("Enter the name of the city: ")

token = "aec3901ebd406cbf3cc93c0a668bb0df"

url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={token}"



response = requests.get(url, timeout= 5)

data = response.json() 

if response.status_code == 200:
    print("Country: ", data["sys"]["country"])
    print("City: ", city)
    print("Wind speed:", data["wind"]["speed"], "m/s")
    print("Wind Direction:", data["wind"]["deg"], "degrees")
    print("Temperature: ", data["main"]["temp"])

