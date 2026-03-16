import requests 
import geopandas as gpd 
from shapely.geometry import Point
import csv
import io
import reverse_geocoder as rg

if __name__ == "__main__":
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
