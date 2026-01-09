from .database import Database
import sqlite3


class InventoryError(Exception):
    pass


class InventoryManager:
    def __init__(self, db_name=None):
        if db_name:
            self.db = Database(db_name)
        else:
            self.db = Database()

    def register_location(self, name):
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute("INSERT INTO locations (name) VALUES (?)", (name,))
                conn.commit()
            except sqlite3.IntegrityError:
                raise InventoryError(f"Location '{name}' already exists")

    def unregister_location(self, name):
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            # Check if location exists
            cursor.execute("SELECT 1 FROM locations WHERE name = ?", (name,))
            if not cursor.fetchone():
                raise InventoryError(f"Location '{name}' does not exist")

            # Check if location has inventory
            cursor.execute(
                "SELECT 1 FROM inventory WHERE location_name = ? AND quantity > 0",
                (name,),
            )
            if cursor.fetchone():
                raise InventoryError(f"Location '{name}' has inventories")

            # Delete
            cursor.execute("DELETE FROM locations WHERE name = ?", (name,))
            conn.commit()

    def increment_inventory(self, location_name, item_id, quantity):
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            # Check location exists
            cursor.execute("SELECT 1 FROM locations WHERE name = ?", (location_name,))
            if not cursor.fetchone():
                raise InventoryError(f"Location '{location_name}' does not exist")

            # Upsert inventory
            cursor.execute(
                """
                INSERT INTO inventory (location_name, item_id, quantity)
                VALUES (?, ?, ?)
                ON CONFLICT(location_name, item_id) DO UPDATE SET
                quantity = quantity + ?
            """,
                (location_name, item_id, quantity, quantity),
            )
            conn.commit()

    def decrement_inventory(self, location_name, item_id, quantity):
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            # Check location exists
            cursor.execute("SELECT 1 FROM locations WHERE name = ?", (location_name,))
            if not cursor.fetchone():
                raise InventoryError(f"Location '{location_name}' does not exist")

            # Check item and quantity
            cursor.execute(
                "SELECT quantity FROM inventory WHERE location_name = ? AND item_id = ?",
                (location_name, item_id),
            )
            row = cursor.fetchone()
            if not row:
                raise InventoryError(
                    f"Item {item_id} does not exist in location {location_name}"
                )

            current_qty = row[0]
            if current_qty < quantity:
                raise InventoryError(
                    f"Insufficient quantity of item {item_id} in location {location_name} (has {current_qty})"
                )

            new_qty = current_qty - quantity
            if new_qty == 0:
                cursor.execute(
                    "DELETE FROM inventory WHERE location_name = ? AND item_id = ?",
                    (location_name, item_id),
                )
            else:
                cursor.execute(
                    "UPDATE inventory SET quantity = ? WHERE location_name = ? AND item_id = ?",
                    (new_qty, location_name, item_id),
                )
            conn.commit()

    def transfer_inventory(self, src_location, dest_location, item_id, quantity):
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            # Check locations exist
            cursor.execute(
                "SELECT name FROM locations WHERE name IN (?, ?)",
                (src_location, dest_location),
            )
            found_locs = {row[0] for row in cursor.fetchall()}
            if src_location not in found_locs:
                raise InventoryError(f"Location '{src_location}' does not exist")
            if dest_location not in found_locs:
                raise InventoryError(f"Location '{dest_location}' does not exist")

            # Check source quantity
            cursor.execute(
                "SELECT quantity FROM inventory WHERE location_name = ? AND item_id = ?",
                (src_location, item_id),
            )
            row = cursor.fetchone()
            if not row:
                raise InventoryError(
                    f"Item {item_id} does not exist in location {src_location}"
                )

            current_src_qty = row[0]
            if current_src_qty < quantity:
                raise InventoryError(
                    f"Insufficient quantity of item {item_id} in location {src_location} (has {current_src_qty})"
                )

            # Perform transfer
            # Decrement source
            new_src_qty = current_src_qty - quantity
            if new_src_qty == 0:
                cursor.execute(
                    "DELETE FROM inventory WHERE location_name = ? AND item_id = ?",
                    (src_location, item_id),
                )
            else:
                cursor.execute(
                    "UPDATE inventory SET quantity = ? WHERE location_name = ? AND item_id = ?",
                    (new_src_qty, src_location, item_id),
                )

            # Increment dest
            cursor.execute(
                """
                INSERT INTO inventory (location_name, item_id, quantity)
                VALUES (?, ?, ?)
                ON CONFLICT(location_name, item_id) DO UPDATE SET
                quantity = quantity + ?
            """,
                (dest_location, item_id, quantity, quantity),
            )

            conn.commit()

    def observe_location(self, location_name):
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            # Check location exists
            cursor.execute("SELECT 1 FROM locations WHERE name = ?", (location_name,))
            if not cursor.fetchone():
                raise InventoryError(f"Location '{location_name}' does not exist")

            cursor.execute(
                "SELECT item_id, quantity FROM inventory WHERE location_name = ? ORDER BY item_id ASC",
                (location_name,),
            )
            items = cursor.fetchall()
            return items
