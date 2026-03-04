# Minimal province/district -> coordinates mapping.
# In production this should be replaced with a fuller dataset or an admin-uploadable CSV.

LOCATIONS = {
    "Copperbelt": {
        "Ndola": {"lat": -12.9580, "lon": 28.6378},
        "Kitwe": {"lat": -12.8014, "lon": 28.2134},
    },
    "Central": {
        "Kabwe": {"lat": -14.4447, "lon": 28.4456},
        "Chibombo": {"lat": -14.3833, "lon": 28.3833},
    },
    "Lusaka": {
        "Lusaka": {"lat": -15.3875, "lon": 28.3228}
    }
}


def get_coords(province: str, district: str):
    p = LOCATIONS.get(province)
    if not p:
        return None
    d = p.get(district)
    return d

