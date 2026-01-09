import sqlite3
from contextlib import contextmanager

DEFAULT_DB_NAME = "warehouse_state.db"


class Database:
    def __init__(self, db_name=DEFAULT_DB_NAME):
        self.db_name = db_name
        self._init_db()

    def _init_db(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            # Locations table
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS locations (
                    name TEXT PRIMARY KEY
                )
            """
            )
            # Inventory table
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS inventory (
                    location_name TEXT,
                    item_id TEXT,
                    quantity INTEGER CHECK(quantity >= 0),
                    PRIMARY KEY (location_name, item_id),
                    FOREIGN KEY (location_name) REFERENCES locations (name)
                )
            """
            )
            conn.commit()

    @contextmanager
    def get_connection(self):
        # timeout=10 to allow for some waiting if locked by another process
        conn = sqlite3.connect(self.db_name, timeout=10.0)
        # Enable foreign keys
        conn.execute("PRAGMA foreign_keys = ON")
        try:
            yield conn
        finally:
            conn.close()
