from factories import (
    airport_north_of, make_airport, make_plane, make_row, no_refuel, refuel_from
)
from services.plane_service import plan_route


def codes(plan):
    return [airport.code for airport in plan["legs"]]


def test_direct_leg_keeps_fuel_reserve():
    start = make_airport("START")
    dest = airport_north_of(start, km=4000)

    plan = plan_route(make_plane(start), dest, find_refuel=no_refuel)

    # 4000 km burns 8000 of 10000 fuel, which leaves only 20% (the rule is 30%)
    assert plan["ok"] is False


def test_short_flight_is_direct():
    start = make_airport("START")
    dest = airport_north_of(start, km=1000)

    plan = plan_route(make_plane(start), dest, find_refuel=no_refuel)

    assert plan["ok"] is True
    assert codes(plan) == ["START", "DEST"]


def test_long_flight_gets_a_refuel_stop():
    start = make_airport("START", 0, 0)
    dest = make_airport("DEST", 0, 50)
    search = refuel_from([make_row("STOP", 0, 25)])

    plan = plan_route(make_plane(start), dest, find_refuel=search)

    assert plan["ok"] is True
    assert codes(plan) == ["START", "STOP", "DEST"]


def test_flight_is_denied_without_a_refuel_stop():
    start = make_airport("START", 0, 0)
    dest = make_airport("DEST", 0, 50)

    plan = plan_route(make_plane(start), dest, find_refuel=no_refuel)

    assert plan["ok"] is False
    assert "none found" in plan["reason"]


def test_flight_is_denied_when_it_needs_too_many_legs():
    start = make_airport("START", 0, 0)
    dest = make_airport("DEST", 0, 170)
    stops = [make_row(f"S{lon}", 0, lon) for lon in range(20, 170, 20)]

    plan = plan_route(make_plane(start), dest, find_refuel=refuel_from(stops))

    assert plan["ok"] is False
    assert plan["reason"] == "Too many legs needed"


def test_same_airport_is_denied():
    start = make_airport("START")

    plan = plan_route(make_plane(start), start, find_refuel=no_refuel)

    assert plan["ok"] is False


def test_first_leg_uses_the_fuel_that_is_left():
    start = make_airport("START")
    plane = make_plane(start)
    plane.fuel = 4000  # enough for 500 km while keeping the 3000 reserve

    plan = plan_route(plane, airport_north_of(start, km=1000), find_refuel=no_refuel)

    assert plan["ok"] is False
