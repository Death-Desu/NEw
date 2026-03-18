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
    for _, fire in group.iterrows():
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
        return float("inf")
    return distance_km / wind_speed_kmh

def get_earliest_arrival(group, city_lat, city_lon, wind_speed, wind_deg):
    min_time = float("inf")
    for _, fire in group.iterrows():
        d = distance(city_lat, city_lon, fire.latitude, fire.longitude)
        if d < 600:
            angle = get_angle(fire.latitude, fire.longitude, city_lat, city_lon)
            alignment = wind_alignment(angle, wind_deg)
            if alignment > 0:
                t = time_to_reach(d, wind_speed)
                if t < min_time:
                    min_time = t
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
    
    C = 3.5  # Tuned for scientific realism vs. historical impact
    pm25 = pm25_total * C

    def pm25_to_aqi_hike(pm):
        # Realistic Hike: how many AQI points the PM hike adds
        if pm <= 12: return pm * 50 / 12
        elif pm <= 35: return 50 + (pm - 12) * 50 / 23
        elif pm <= 55: return 100 + (pm - 35) * 100 / 20
        else: return 200 + (pm - 55) * 200 / 100

    aqi_hike = pm25_to_aqi_hike(pm25)
    return pm25, aqi_hike
