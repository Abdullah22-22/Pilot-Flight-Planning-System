import pytest

from factories import airport_north_of, make_airport, make_plane


@pytest.fixture
def start():
    return make_airport("START")


@pytest.fixture
def dest(start):
    return airport_north_of(start, km=500)


@pytest.fixture
def plane(start):
    return make_plane(start)


def test_new_plane_is_parked_with_full_fuel(plane):
    assert plane.status == "parked"
    assert plane.fuel == plane.max_fuel


def test_cannot_take_off_while_flying(plane, dest):
    plane.take_off(dest)

    with pytest.raises(Exception, match="not parked"):
        plane.take_off(dest)


def test_cannot_land_while_parked(plane):
    with pytest.raises(Exception, match="not flying"):
        plane.land()


def test_moving_burns_two_units_per_km(plane, dest):
    plane.take_off(dest)
    plane.apply_movement(dest.latitude, dest.longitude)

    assert plane.fuel == pytest.approx(10000 - 500 * 2, abs=1)


def test_parked_plane_does_not_move(plane, start):
    plane.apply_movement(10, 10)

    assert (plane.lat, plane.lon) == (start.latitude, start.longitude)
    assert plane.fuel == plane.max_fuel


def test_running_out_of_fuel_stops_the_plane(plane, dest):
    plane.take_off(dest)
    plane.fuel = 100

    with pytest.raises(Exception, match="Out of fuel"):
        plane.apply_movement(dest.latitude, dest.longitude)


def test_landing_parks_the_plane_at_the_destination(plane, dest):
    plane.take_off(dest)
    plane.land()

    assert plane.status == "parked"
    assert plane.current_airport is dest


def test_refuel_fills_the_tank(plane):
    plane.fuel = 1
    plane.refuel()

    assert plane.fuel == plane.max_fuel
