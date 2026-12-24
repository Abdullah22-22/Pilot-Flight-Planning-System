from game.airport import Airport
from game.plane import Plane

KM_PER_DEGREE = 111.195  # length of one degree of latitude


def make_airport(code="TEST", lat=0.0, lon=0.0, airport_type="large_airport"):
    return Airport(code, f"{code} Airport", lat, lon, airport_type)


def airport_north_of(start, km, code="DEST"):
    return make_airport(code, start.latitude + km / KM_PER_DEGREE, start.longitude)


def make_plane(airport):
    return Plane("JET-TEST", airport)


def no_refuel(*args):
    # Fake search: there is never a refuel airport available
    return None
