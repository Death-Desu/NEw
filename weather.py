import requests 

def get_weather(city):
    token = "aec3901ebd406cbf3cc93c0a668bb0df"

    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={token}"

    try:

        response = requests.get(url, timeout= 5)

        data = response.json() 


        if response.status_code == 200:
            return {
            "city_lat" : data["coord"]["lat"],
            "city_lon" : data["coord"]["lon"],
            "wind_deg" : data["wind"]["deg"],
            "wind_speed" : data["wind"]["speed"]
            }
        else:
            return None
    except:
        return None