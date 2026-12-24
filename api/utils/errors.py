class GameError(Exception):
    # Base class: every game error knows its HTTP status code
    status_code = 400


class ValidationError(GameError):
    # The request is missing data or asks for something not allowed
    status_code = 400


class NotFoundError(GameError):
    # The game or airport does not exist
    status_code = 404


class ConflictError(GameError):
    # The action does not fit the current state, e.g. landing while parked
    status_code = 409