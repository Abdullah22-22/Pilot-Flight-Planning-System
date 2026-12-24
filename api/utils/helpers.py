import math

EARTH_RADIUS_KM = 6371


def calc_distance(lat1, lon1, lat2, lon2):

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    )

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return EARTH_RADIUS_KM * c


def initial_bearing(lat1, lon1, lat2, lon2):
    # Compass direction (radians) of the shortest path from point 1 to point 2
    lat1, lon1, lat2, lon2 = map(math.radians, (lat1, lon1, lat2, lon2))
    dlon = lon2 - lon1

    x = math.sin(dlon) * math.cos(lat2)
    y = (
        math.cos(lat1) * math.sin(lat2)
        - math.sin(lat1) * math.cos(lat2) * math.cos(dlon)
    )
    return math.atan2(x, y)


def move_point(lat, lon, bearing, distance_km):
    # New position after flying distance_km in the given direction
    lat = math.radians(lat)
    lon = math.radians(lon)
    angle = distance_km / EARTH_RADIUS_KM

    new_lat = math.asin(
        math.sin(lat) * math.cos(angle)
        + math.cos(lat) * math.sin(angle) * math.cos(bearing)
    )
    new_lon = lon + math.atan2(
        math.sin(bearing) * math.sin(angle) * math.cos(lat),
        math.cos(angle) - math.sin(lat) * math.sin(new_lat)
    )

    # Keep longitude between -180 and 180
    new_lon = (math.degrees(new_lon) + 180) % 360 - 180
    return math.degrees(new_lat), new_lon