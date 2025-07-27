import sqlite3
import argparse
from db import get_lookup_values, row_to_dict
from matcher import extract_keywords, score_match

DB_FILE = "vehicles.db"
INPUT_FILE = "inputs.txt"

def run_matching(descriptions):
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    lookup = get_lookup_values(conn)

    cur.execute("""
        SELECT v.*, COUNT(l.id) as listing_count
        FROM vehicle v
        LEFT JOIN listing l ON l.vehicle_id = v.id
        GROUP BY v.id
    """)
    rows = cur.fetchall()
    vehicles = [row_to_dict(row) for row in rows]

    for desc in descriptions:
        extracted = extract_keywords(desc, lookup)

        best_vehicle = None
        best_score = 0
        best_listings = -1

        for v in vehicles:
            score = score_match(v, extracted)
            if score > best_score or (score == best_score and v["listing_count"] > best_listings):
                best_vehicle = v
                best_score = score
                best_listings = v["listing_count"]

        print(f"Input: {desc}")
        print(f"Vehicle ID: {best_vehicle['id'] if best_score > 0 else 'None'}")
        print(f"Confidence: {best_score}\n")

    conn.close()

def main():
    parser = argparse.ArgumentParser(description="Match vehicle descriptions to DB entries.")
    parser.add_argument('--input', help="Input description string (optional, overrides file)")
    args = parser.parse_args()

    if args.input:
        descriptions = [args.input.strip()]
    else:
        with open(INPUT_FILE, "r") as f:
            descriptions = [line.strip() for line in f if line.strip()]

    run_matching(descriptions)

if __name__ == "__main__":
    main()