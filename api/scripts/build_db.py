"""Build data/airports.db from the free OurAirports dataset.

Run from the api folder:  python scripts/build_db.py
"""
import csv
import io
import sqlite3
import urllib.request
from pathlib import Path

BASE_URL = "https://davidmegginson.github.io/ourairports-data/"
DB_PATH = Path(__file__).resolve().parent.parent / "data" / "airports.db"
AIRPORT_TYPES = ("large_airport", "medium_airport")


def download_csv(name):
    print(f"Downloading {name} ...")
    with urllib.request.urlopen(BASE_URL + name) as response:
        text = response.read().decode("utf-8")
    return list(csv.DictReader(io.StringIO(text)))


def build(airports, countries, db_path=DB_PATH):
    db_path.parent.mkdir(exist_ok=True)
    db_path.unlink(missing_ok=True)

    conn = sqlite3.connect(db_path)
    conn.executescript("""
        CREATE TABLE country (
            iso_country TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            continent TEXT,
            url TEXT
        );
        CREATE TABLE airport (
            ident TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            type TEXT NOT NULL,
            latitude_deg REAL NOT NULL,
            longitude_deg REAL NOT NULL,
            iso_country TEXT,
            gps_code TEXT,
            iata_code TEXT
        );
        CREATE INDEX idx_airport_country ON airport (iso_country);
    """)

    conn.executemany(
        "INSERT INTO country VALUES (?, ?, ?, ?)",
        [(c["code"], c["name"], c["continent"], c["wikipedia_link"])
         for c in countries]
    )
    conn.executemany(
        "INSERT INTO airport VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        [(a["ident"], a["name"], a["type"],
          float(a["latitude_deg"]), float(a["longitude_deg"]),
          a["iso_country"], a["gps_code"], a["iata_code"])
         for a in airports if a["type"] in AIRPORT_TYPES]
    )
    conn.commit()

    count = conn.execute("SELECT COUNT(*) FROM airport").fetchone()[0]
    conn.close()
    print(f"Saved {count} airports to {db_path}")


if __name__ == "__main__":
    build(download_csv("airports.csv"), download_csv("countries.csv"))
