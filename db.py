import sqlite3
from utils import normalize

# Load unique values from DB for all relevant fields for fuzzy/alias matching
def get_lookup_values(conn):
    lookup = {}
    cur = conn.cursor()
    fields = ["make", "model", "badge", "transmission_type", "fuel_type", "drive_type"]
    for field in fields:
        cur.execute(f"SELECT DISTINCT {field} FROM vehicle")
        values = [normalize(row[0]) for row in cur.fetchall() if row[0]]
        lookup[field] = values
    return lookup

# Convert DB row into structured dictionary
def row_to_dict(row):
    return {
        "id": row[0],
        "make": row[1],
        "model": row[2],
        "badge": row[3],
        "transmission_type": row[4],
        "fuel_type": row[5],
        "drive_type": row[6],
        "listing_count": row[7]
    }