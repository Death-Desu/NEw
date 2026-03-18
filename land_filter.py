import rasterio 

land = rasterio.open("S_Hackathon/resources/land_cover.tif")

#print(set(land.read(1).flatten()))

def is_agriculture(lat,lon):
    try:
        row, col = land.index(lon,lat)
        value = land.read(1)[row,col]

        return value == 4 #agriculture
    
    except:
        return False 
