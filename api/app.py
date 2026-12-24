from flask import Flask
from flask_cors import CORS

from routes.game_routes import game_bp
from routes.Location_Routes import location_bp
from services.game_loop import ensure_game_loop
from utils.errors import GameError

app = Flask(__name__)

allowed_origins = [
    "http://localhost:3000",
    "http://localhost:5500",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5500",
    "https://pilot-flight-planning-system.vercel.app",
    "https://pilot-flight-planning-system-14ahqbglv-abs-projects-05ca1b34.vercel.app",
]

CORS(
    app,
    resources={r"/*": {"origins": allowed_origins}},
    methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
    supports_credentials=True
)


@app.route("/")
def home():
    return {
        "status": "ok",
        "message": "Pilot Flight Planning System API is running"
    }


@app.errorhandler(GameError)
def handle_game_error(error):
    # One place turns every game error into a JSON response
    return {"error": str(error)}, error.status_code


app.register_blueprint(game_bp)
app.register_blueprint(location_bp)

# Start the loop inside the process that serves requests.
# With "gunicorn --preload" a thread started at import is lost after the fork.
app.before_request(ensure_game_loop)

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True,
        use_reloader=False
    )