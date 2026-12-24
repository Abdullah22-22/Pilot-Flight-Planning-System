from factories import make_row
from services.airport_service import choose_refuel_airport

# The plane is at (0, 0) and flies east to (0, 60). One degree is about 111 km.
START = (0, 0)
DEST = (0, 60)
MAX_RANGE_KM = 3500


def choose(rows):
    return choose_refuel_airport(rows, *START, *DEST, MAX_RANGE_KM)


def test_picks_the_airport_closest_to_the_destination():
    rows = [make_row("NEAR", 0, 10), make_row("FAR", 0, 25)]

    assert choose(rows)["ident"] == "FAR"


def test_ignores_airports_out_of_range():
    rows = [make_row("OK", 0, 20), make_row("TOO_FAR", 0, 50)]

    assert choose(rows)["ident"] == "OK"


def test_no_airports_returns_none():
    assert choose([]) is None


def test_never_picks_the_current_airport():
    assert choose([make_row("HERE", 0, 0)]) is None


def test_never_picks_an_airport_in_the_wrong_direction():
    assert choose([make_row("BEHIND", 0, -10)]) is None
