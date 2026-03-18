import math 

def distance(lat1, lon1, lat2, lon2):

    R = 6371

    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)

    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1))*math.cos(math.radians(lat2))*math.sin(dlon/2)**2

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

    return R * c

def get_angle(lat1, lon1, lat2, lon2):
    dlon = math.radians(lon2 - lon1) 
    
    lat1 = math.radians(lat1)
    lat2 = math.radians(lat2)
    
    x = math.sin(dlon) * math.cos(lat2)
    y = math.cos(lat1)* math.sin(lat2) - math.sin(lat1)*math.cos(lat2)*math.cos(dlon)

    bearing = math.degrees(math.atan2(x,y))

    return (bearing + 360) % 360 

def wind_alignment(fire_to_city_angle, wind_deg):
    diff = abs(fire_to_city_angle - wind_deg) 

    if diff > 180:
        diff = 360-diff 

    return math.cos(math.radians(diff))

def calculate_aqi_impact(group, city_lat, city_lon, wind_deg):
    total = 0
    for _,fire in group.iterrows():
        d = distance(city_lat, city_lon, fire.latitude, fire.longitude)

        if d < 600:
            angle = get_angle(fire.latitude, fire.longitude, city_lat, city_lon) 
            alignment = wind_alignment(angle, wind_deg)

            if alignment > 0:
                total += fire.frp * alignment /(d+1)

                
    return total

def time_to_reach(distance_km, wind_speed):
    wind_speed_kmh = wind_speed * 3.6

     
    if wind_speed_kmh == 0:
        return float("inf")  # no wind → no movement
    
    return distance_km / wind_speed_kmh

def get_earliest_arrival(group, city_lat, city_lon, wind_speed, wind_deg):
    min_time = float("inf")

    for _, fire in group.iterrows():
        d = distance(city_lat, city_lon, fire.latitude, fire.longitude)

        if d < 600:
            angle = get_angle(fire.latitude, fire.longitude, city_lat, city_lon)
            alignment = wind_alignment(angle, wind_deg)

            if alignment > 0:   # only consider relevant fires
                t = time_to_reach(d, wind_speed)

                if t < min_time:
                    min_time = t

    # handle case when no fire affects city
    if min_time == float("inf"):
        return None

    return min_time

def calculate_aqi_hike(group, city_lat, city_lon, wind_deg, wind_speed):
    pm25_total = 0

    for _, fire in group.iterrows():
        d = distance(city_lat, city_lon, fire.latitude, fire.longitude)

        if d < 600:
            angle = get_angle(fire.latitude, fire.longitude, city_lat, city_lon)
            alignment = wind_alignment(angle, wind_deg)

            if alignment > 0:
                pm25_total += (fire.frp * alignment) / ((d + 1) * (wind_speed + 1))

    # Convert to PM2.5 concentration (scaled)
    C = 0.02  
    pm25 = pm25_total * C

    # Convert PM2.5 → AQI (India approx)
    def pm25_to_aqi(pm):
        if pm <= 30:
            return pm * 50 / 30
        elif pm <= 60:
            return 50 + (pm - 30) * 50 / 30
        elif pm <= 90:
            return 100 + (pm - 60) * 100 / 30
        elif pm <= 120:
            return 200 + (pm - 90) * 100 / 30
        elif pm <= 250:
            return 300 + (pm - 120) * 100 / 130
        else:
            return 400 + (pm - 250) * 100 / 130

    aqi_hike = pm25_to_aqi(pm25)

<<<<<<< HEAD
    return pm25, aqi_hike
=======
    return pm25, aqi_hike
>>>>>>> 3e5ad85545c82cd8cd8c6001d67b7628eaca4837
