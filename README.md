<div align="center">

# ✈️ Pilot Flight Planning System

**Plan a flight between real airports, manage the fuel, and land the plane — by autopilot or by hand.**

[![Tests](https://github.com/Abdullah22-22/Pilot-Flight-Planning-System/actions/workflows/tests.yml/badge.svg)](https://github.com/Abdullah22-22/Pilot-Flight-Planning-System/actions/workflows/tests.yml)

[**Live demo**](https://pilot-flight-planning-system.vercel.app) · [**API**](https://pilot-flight-planning-system.onrender.com)

Python · Flask · SQLite · JavaScript · SVG · pytest

<img src="screenshots/gameplay.png" alt="Flight from Helsinki to Singapore" width="90%"/>

</div>

> **🎮 Manual control is limited on purpose.** With free control, a player could fly the wrong way, run out of fuel and lose the plane. So every arrow key moves the plane forward to the next airport. Left and right only turn it 5° from the course.

## Where it comes from

This project comes from **Private Jet**, a bigger project of mine. I took the flight planning part and made it a project of its own, with tests, CI and a live demo. The Private Jet repository is private.

<img src="screenshots/private-jet.png" alt="The private_jet repository on GitHub" width="75%"/>

---

## What it does

Pick a departure airport and a destination. The backend checks if the jet can make the trip and adds refuelling stops when the distance is too long. Then you fly it leg by leg on a world map.

- 🌍 **Real data** — 5,285 large and medium airports from OurAirports
- 🧭 **Route planning** — shortest path over the globe, with up to two refuelling stops
- ⛽ **Real fuel rules** — a 30% reserve is always kept, and unsafe trips are denied
- 🤖 **Autopilot** — a background loop flies the plane every second
- 🎮 **Manual mode** — fly with the arrow keys
- 🧪 **Tested** — 50 tests run on every push

## Screenshots

**Choose a country and an airport**

<img src="screenshots/country-select.png" alt="Country selection screen" width="85%"/>

**The planned route** — green is the departure, black dots are refuelling stops, red is the destination. The line is the shortest path over the globe, so it looks curved on a flat map.

<img src="screenshots/route-map.png" alt="Route with two refuelling stops" width="85%"/>

---

## How it works

```mermaid
flowchart LR
    UI["Browser<br/>JavaScript + SVG map"] --> API["Flask REST API"]
    API --> GS["Game service"]
    GS --> PS["Route planner"]
    LOOP["Game loop<br/>every 1 s"] --> CS["Control service<br/>AI / Manual"]
    API --> CS
    CS --> GAME["Game state"]
    GS --> GAME
    PS --> DB[("SQLite<br/>airports")]
```

| Rule | Value |
|:--|:--|
| Full tank | 10,000 units |
| Fuel burn | 2 units per km |
| Reserve | 30% (3,000 units) |
| Longest leg | 3,500 km = (10,000 − 3,000) ÷ 2 |
| Legs per trip | 3 at most |
| Landing distance | 50 km from the airport |
| Autopilot speed | 100 km per second |
| Manual speed | 5 km per key press |

### Controls

Press **Manual** first, then use the arrow keys.

| Key | Action |
|:--|:--|
| `↑` | Fly forward to the next airport |
| `←` | Fly forward, 5° to the left |
| `→` | Fly forward, 5° to the right |

---

## Run it locally

You need Python 3.10+. There is no database to install: the data is in `api/data/airports.db`.

**1. Start the API**

```bash
git clone https://github.com/Abdullah22-22/Pilot-Flight-Planning-System.git
cd Pilot-Flight-Planning-System/api

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
python app.py
```

**2. Point the client at your local API** in `client/js/api/baseApi.js`

```js
const BASE_URL = "http://127.0.0.1:5000";
```

**3. Start the client** in a second terminal, from the project folder

```bash
cd client
python -m http.server 5500
```

Open `http://127.0.0.1:5500/location.html`.

## Run the tests

```bash
cd api
pip install -r requirements.txt -r requirements-dev.txt
python -m pytest --cov=services --cov=game --cov=utils
```

50 tests, 83% coverage of the game logic.

### What testing found

The first planner test failed, and it was right to fail. The planner compared **fuel units** with **kilometres**, so it approved legs of 4,200 km that used part of the reserve. It now converts fuel to kilometres first, and the longest leg is 3,500 km.

The tests also covered flights across the 180° line. Before the fix, they went the long way around the world and ran out of fuel.

---

## Design decisions

- **SQLite, not a database server.** The airport data is small and never changes during a game, so one read-only file is enough.
- **The planner receives its airport search as a parameter.** Tests can pass in a simple function instead of a database.
- **One error handler.** The game raises clear error types, and `app.py` turns them into JSON in one place.
- **The game loop starts with the first request.** With `gunicorn --preload`, a thread started at import is lost, and the autopilot never moved.

**Known limits:** games are kept in memory, so a server restart ends them. Some long routes over the ocean are denied because a trip has at most three legs.

---

## API

| Method | Endpoint | Description |
|:--|:--|:--|
| `GET` | `/locations/countries` | Countries that have airports |
| `GET` | `/locations/airports/<country_code>` | Airports in a country |
| `POST` | `/game/<pilot_id>/start` | Start a game |
| `POST` | `/game/<pilot_id>/preview` | Plan a route without taking off |
| `POST` | `/game/<pilot_id>/takeoff` | Take off |
| `POST` | `/game/<pilot_id>/land` | Land |
| `GET` | `/game/<pilot_id>/status` | Game state |
| `GET` | `/game/<pilot_id>/route` | Route points for the map |
| `POST` | `/game/<pilot_id>/mode/ai` | Switch to autopilot |
| `POST` | `/game/<pilot_id>/mode/manual` | Switch to manual |
| `POST` | `/game/<pilot_id>/manual/move` | Move one step |
| `DELETE` | `/game/<pilot_id>` | End the game |

Errors return `{ "error": "..." }` with `400` (bad request or denied flight), `404` (not found) or `409` (not allowed in the current state).

## Project structure

```
api/
├── app.py         # Flask app and error handler
├── routes/        # Endpoints
├── services/      # Route planner, controls, game loop, SQL
├── game/          # Game, plane, pilot, airport
├── utils/         # Distance maths and error types
├── data/          # airports.db
├── scripts/       # Rebuilds airports.db from OurAirports
└── tests/         # 50 tests

client/
├── location.html  # Country and airport selection
├── index.html     # Map and cockpit
├── css/
└── js/
```

---

Airport data: [OurAirports](https://ourairports.com/data/)

Built by [Abdullah Al-Tameemi](https://github.com/Abdullah22-22), Software Engineering student at Metropolia UAS, Helsinki