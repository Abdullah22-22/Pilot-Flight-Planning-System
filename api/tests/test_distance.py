import math

import pytest

from utils.helpers import calc_distance, initial_bearing, move_point

HELSINKI = (60.3172, 24.9633)
STOCKHOLM = (59.6519, 17.9186)


def test_same_point_is_zero():
    assert calc_distance(*HELSINKI, *HELSINKI) == 0


def test_helsinki_to_stockholm():
    assert calc_distance(*HELSINKI, *STOCKHOLM) == pytest.approx(398, abs=5)


def test_distance_is_the_same_both_ways():
    there = calc_distance(*HELSINKI, *STOCKHOLM)
    back = calc_distance(*STOCKHOLM, *HELSINKI)

    assert there == pytest.approx(back)


def test_distance_across_the_180_degree_line():
    # 179 and -179 are only 2 degrees apart, not 358
    assert calc_distance(0, 179, 0, -179) == pytest.approx(222, abs=1)


@pytest.mark.parametrize("lat, lon, degrees", [
    (10, 0, 0),      # north
    (0, 10, 90),     # east
    (0, -10, -90),   # west
])
def test_bearing_from_the_equator(lat, lon, degrees):
    assert math.degrees(initial_bearing(0, 0, lat, lon)) == pytest.approx(degrees)


def test_move_point_travels_the_given_distance():
    heading = initial_bearing(*HELSINKI, *STOCKHOLM)
    new_position = move_point(*HELSINKI, heading, 100)

    assert calc_distance(*HELSINKI, *new_position) == pytest.approx(100)
