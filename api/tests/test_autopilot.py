import pytest

from factories import airport_north_of, fly_until_landing, make_airport, make_game


def take_off(start, dest):
    game = make_game(start)
    game.handle_command({"action": "takeoff", "destination": dest})
    return game


@pytest.mark.parametrize("km", [130, 300, 1000, 2550])
def test_autopilot_can_always_land(km):
    start = make_airport("START")
    game = take_off(start, airport_north_of(start, km))

    assert fly_until_landing(game) is True


def test_autopilot_crosses_the_180_degree_line():
    fiji = make_airport("NFFN", lat=-17.76, lon=177.44)
    samoa = make_airport("NSTU", lat=-14.33, lon=-170.71)
    game = take_off(fiji, samoa)

    assert fly_until_landing(game) is True


def test_autopilot_keeps_fuel_reserve_near_the_pole():
    start = make_airport("START", lat=70, lon=0)
    dest = make_airport("DEST", lat=70, lon=100)
    game = take_off(start, dest)

    assert fly_until_landing(game) is True
    assert game.plane.fuel >= 3000
