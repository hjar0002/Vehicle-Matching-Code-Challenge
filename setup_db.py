import sqlite3
from logger import get_logger

logger = get_logger(__name__)

DB_FILE = "vehicles.db"
DATA_SQL = "data.sql"

def setup_database():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    logger.info("Dropping existing tables (if any)...")
    cursor.executescript("""
    DROP TABLE IF EXISTS listing;
    DROP TABLE IF EXISTS vehicle;
    """)

    logger.info("Reading and executing SQL from data.sql...")
    with open(DATA_SQL, "r") as f:
        sql = f.read()
        conn.executescript(sql)

    logger.info("SQLite DB created and initialized from data.sql")
    conn.close()

if __name__ == "__main__":
    setup_database()