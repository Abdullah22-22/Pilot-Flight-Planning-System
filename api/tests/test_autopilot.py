import pytest

from factories import airport_north_of, fly_until_landing, make_airport, make_game


@pytest.mark.parametrize("km", [130, 300, 1000, 2550])
def test_autopilot_can_always_land(km):
    start = make_airport("START")
    game = make_game(start)
    game.handle_command({
        "action": "takeoff",
        "destination": airport_north_of(start, km)
    })

    assert fly_until_landing(game) is True