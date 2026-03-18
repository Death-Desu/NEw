import rasterio 

# Use relative path for the land cover dataset
try:
    land = rasterio.open("resources/land_cover.tif")
except Exception:
    try:
        land = rasterio.open("S_Hackathon/resources/land_cover.tif")
    except:
        land = None

def is_agriculture(lat, lon):
    if land is None:
        return True # Fallback if data missing
        
    try:
        row, col = land.index(lon, lat)
        value = land.read(1)[row, col]
        return value == 4  # Value 4 typically represents agriculture in this dataset
    except:
        return False
