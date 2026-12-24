from functools import lru_cache

from db import get_cursor


# =========================
# QUERY HELPER
# Run a query and always close the connection
# =========================
def _fetch_all(query, params=()):
    conn, cursor = get_cursor()
    try:
        cursor.execute(query, params)
        return cursor.fetchall()
    finally:
        conn.close()


# =========================
# FETCH REFUEL AIRPORTS
# Cached: airports never change while the server runs
# =========================
@lru_cache(maxsize=1)
def fetch_refuel_airports():
    return _fetch_all("""
        SELECT
            ident,
            name,
            latitude_deg,
            longitude_deg,
            type
        FROM airport
        WHERE type IN ('large_airport', 'medium_airport')
    """)


# =========================
# FETCH AIRPORT BY CODE
# An exact ident match wins over gps_code and iata_code
# =========================
def fetch_airport_by_code(code: str):
    code = code.upper()

    rows = _fetch_all("""
        SELECT
            ident,
            name,
            type,
            latitude_deg,
            longitude_deg
        FROM airport
        WHERE
            ident = ?
            OR gps_code = ?
            OR iata_code = ?
        ORDER BY ident = ? DESC
        LIMIT 1
    """, (code, code, code, code))

    return rows[0] if rows else None


# =========================
# FETCH COUNTRIES (JOIN airport + country)
# =========================
def fetch_countries():
    return _fetch_all("""
        SELECT DISTINCT
            c.iso_country AS code,
            c.name,
            c.continent,
            c.url
        FROM airport a
        JOIN country c
            ON a.iso_country = c.iso_country
        ORDER BY c.name
    """)


# =========================
# FETCH AIRPORTS BY COUNTRY
# Largest airports first
# =========================
def fetch_airports_by_country(country_code: str):
    return _fetch_all("""
        SELECT
            ident,
            name,
            type,
            latitude_deg,
            longitude_deg
        FROM airport
        WHERE iso_country = ?
        ORDER BY
            CASE
                WHEN type = 'large_airport' THEN 1
                WHEN type = 'medium_airport' THEN 2
                ELSE 3
            END,
            name
    """, (country_code.upper(),))