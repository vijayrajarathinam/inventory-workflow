import argparse, sqlite3


def get_connection(db_name):
    conn = sqlite3.connect(db_name)
    try:
        return conn
    finally:
        conn.close()


def init_db(db_name):
    with get_connection(db_name) as conn:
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


def main():
    parser = argparse.ArgumentParser(description="Inventory Management Tool")
    parser.add_argument(
        "--db", default="warehouse_state.db", help="Path to the database file"
    )
    args = parser.parse_args()
    init_db(args.db)


if __name__ == "__main__":
    main()
