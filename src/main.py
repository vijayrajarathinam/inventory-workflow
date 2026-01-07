import argparse, sqlite3, sys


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

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue

        parts = line.split()
        command = parts[0].upper()

        try:
            if command == "LOCATION":
                subcommand = parts[1].upper()
                if subcommand == "REGISTER":
                    # LOCATION REGISTER <LOCATION_ID>
                    pass
                elif subcommand == "UNREGISTER":
                    # LOCATION UNREGISTER <LOCATION_ID>
                    pass
                else:
                    pass

            elif command == "INVENTORY":
                subcommand = parts[1].upper()
                if subcommand == "INCREMENT":
                    # INVENTORY INCREMENT <LOCATION_ID> <ITEM_ID> <QUANTITY>
                    pass
                elif subcommand == "DECREMENT":
                    # INVENTORY DECREMENT <LOCATION_ID> <ITEM_ID> <QUANTITY>
                    pass
                elif subcommand == "TRANSFER":
                    # INVENTORY TRANSFER <SRC_LOCATION_ID> <DEST_LOCATION_ID> <ITEM_ID> <QUANTITY>
                    pass
                elif subcommand == "OBSERVE":
                    # INVENTORY OBSERVE <LOCATION_ID>
                    pass

        except ValueError:
            print("ERR: Invalid quantity format")
        except Exception as e:
            # Catch-all for unexpected errors to prevent crash
            print(f"ERR: Unexpected error: {e}")


if __name__ == "__main__":
    main()
