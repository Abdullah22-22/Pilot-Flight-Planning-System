from game.airport import Airport
from game.game import Game
from game.pilot import Pilot
from game.plane import Plane
from services.control_service import ai_next_move

KM_PER_DEGREE = 111.195  # length of one degree of latitude


def make_airport(code="TEST", lat=0.0, lon=0.0, airport_type="large_airport"):
    return Airport(code, f"{code} Airport", lat, lon, airport_type)


def airport_north_of(start, km, code="DEST"):
    return make_airport(code, start.latitude + km / KM_PER_DEGREE, start.longitude)


def make_plane(airport):
    return Plane("JET-TEST", airport)


def make_game(start):
    game = Game(Pilot(1, "Test Pilot"), make_plane(start))
    game.start()
    return game


def no_refuel(*args):
    # Fake search: there is never a refuel airport available
    return None


def fly_until_landing(game, max_ticks=100):
    # Run the autopilot like the game loop does, one tick at a time
    for _ in range(max_ticks):
        if game.can_land():
            return True
        command = ai_next_move(game.plane)
        if command:
            game.handle_command(command)
    return False