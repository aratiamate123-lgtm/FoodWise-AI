import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "foodwise.db"

def get_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection

def init_db():
    db = get_db()
    db.executescript("""

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

    CREATE TABLE IF NOT EXISTS food_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE
    );
    CREATE TABLE IF NOT EXISTS daily_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        food_id INTEGER NOT NULL,
        record_date TEXT NOT NULL,
        prepared_qty INTEGER NOT NULL,
        sold_qty INTEGER NOT NULL,
        leftover_qty INTEGER NOT NULL,
        FOREIGN KEY(food_id) REFERENCES food_items(id)
    );
    CREATE TABLE IF NOT EXISTS donations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        food_name TEXT NOT NULL,
        quantity INTEGER NOT NULL,
        deadline TEXT NOT NULL,
        donor_name TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Available',
        ngo_name TEXT
    );
    CREATE TABLE IF NOT EXISTS prediction_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    food_name TEXT NOT NULL,
    weekday INTEGER,
    previous_sales REAL,
    average_sales REAL,
    predicted_demand INTEGER,
    recommended_portions INTEGER,
    potential_surplus INTEGER,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

    """)
        columns = db.execute("PRAGMA table_info(daily_records)").fetchall()

    column_names = [column[1] for column in columns]

    if "user_id" not in column_names:
        db.execute("ALTER TABLE daily_records ADD COLUMN user_id INTEGER")


    db.commit()
    db.close()
