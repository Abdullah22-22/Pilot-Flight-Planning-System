import pytest

from app import app
from game.game_manager import game_manager
from services import control_service, game_loop

START = {"pilot_name": "Test", "plane_id": "JET", "airport_code": "EFHK"}


@pytest.fixture
def client(monkeypatch):
    # No background thread: the tests move the plane themselves
    monkeypatch.setattr(game_loop, "_loop", lambda: None)
    game_manager._games.clear()
    control_service._control_modes.clear()
    return app.test_client()


@pytest.fixture
def started(client):
    client.post("/game/1/start", json=START)
    return client


def fly_and_land(client):
    game = game_manager.get(1)
    while not game.can_land():
        game.handle_command(control_service.ai_next_move(game.plane))
    return client.post("/game/1/land")


# ---------- locations ----------

def test_countries(client):
    response = client.get("/locations/countries")

    assert response.status_code == 200
    assert "Finland" in [country["name"] for country in response.json]


def test_airports_of_a_country(client):
    response = client.get("/locations/airports/fi")

    assert response.json[0]["ident"] == "EFHK"


# ---------- full flight ----------

def test_full_flight(started):
    takeoff = started.post("/game/1/takeoff", json={"destination_code": "ESSA"})
    assert takeoff.status_code == 200

    landing = fly_and_land(started)

    assert landing.status_code == 200
    assert landing.json["airport"] == "ESSA"
    assert landing.json["status"]["trip_status"]["completed"] is True


def test_preview_during_a_stop_does_not_break_the_trip(started):
    started.post("/game/1/takeoff", json={"destination_code": "KJFK"})
    fly_and_land(started)

    preview = started.post("/game/1/preview", json={"destination_code": "KJFK"})
    started.post("/game/1/takeoff")

    assert preview.status_code == 409
    assert game_manager.get(1).plane.destination.code == "KJFK"


def test_new_game_starts_in_ai_mode(started):
    started.post("/game/1/mode/manual")
    started.delete("/game/1")
    started.post("/game/1/start", json=START)

    assert control_service.get_mode(1) == control_service.MODE_AI


# ---------- errors ----------

def test_start_without_data_is_400(client):
    assert client.post("/game/1/start", json={}).status_code == 400


def test_start_with_unknown_airport_is_404(client):
    data = {**START, "airport_code": "NOPE"}

    assert client.post("/game/1/start", json=data).status_code == 404


def test_start_twice_is_409(started):
    assert started.post("/game/1/start", json=START).status_code == 409


def test_flight_too_long_is_400(started):
    response = started.post("/game/1/preview", json={"destination_code": "NZAA"})

    assert response.status_code == 400
    assert "Flight denied" in response.json["error"]


def test_land_while_parked_is_409(started):
    assert started.post("/game/1/land").status_code == 409


@pytest.mark.parametrize("method, path", [
    ("get", "/game/99/status"),
    ("get", "/game/99/route"),
    ("post", "/game/99/land"),
    ("post", "/game/99/takeoff"),
    ("post", "/game/99/mode/manual"),
    ("delete", "/game/99"),
])
def test_unknown_game_is_404(client, method, path):
    assert getattr(client, method)(path).status_code == 404
