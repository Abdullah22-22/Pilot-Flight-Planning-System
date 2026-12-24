from factories import airport_north_of, make_airport, make_plane, no_refuel
from services.plane_service import plan_route


def test_direct_leg_keeps_fuel_reserve():
    start = make_airport("START")
    dest = airport_north_of(start, km=4000)

    plan = plan_route(make_plane(start), dest, find_refuel=no_refuel)

    # 4000 km burns 8000 of 10000 fuel, which leaves only 20% (the rule is 30%)
    assert plan["ok"] is False
    