import sys, argparse
from .manager import InventoryManager, InventoryError


def main():
    parser = argparse.ArgumentParser(description="Inventory Management Tool")
    parser.add_argument(
        "--db", default="warehouse_state.db", help="Path to the database file"
    )
    args = parser.parse_args()

    manager = InventoryManager(db_name=args.db)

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
                    if len(parts) != 3:
                        raise InventoryError("Invalid arguments for LOCATION REGISTER")
                    manager.register_location(parts[2])
                    print("OK")
                elif subcommand == "UNREGISTER":
                    # LOCATION UNREGISTER <LOCATION_ID>
                    if len(parts) != 3:
                        raise InventoryError(
                            "Invalid arguments for LOCATION UNREGISTER"
                        )
                    manager.unregister_location(parts[2])
                    print("OK")
                else:
                    raise InventoryError(f"Unknown location subcommand: {subcommand}")

            elif command == "INVENTORY":
                subcommand = parts[1].upper()
                if subcommand == "INCREMENT":
                    # INVENTORY INCREMENT <LOCATION_ID> <ITEM_ID> <QUANTITY>
                    if len(parts) != 5:
                        raise InventoryError(
                            "Invalid arguments for INVENTORY INCREMENT"
                        )
                    manager.increment_inventory(parts[2], parts[3], int(parts[4]))
                    print("OK")
                elif subcommand == "DECREMENT":
                    # INVENTORY DECREMENT <LOCATION_ID> <ITEM_ID> <QUANTITY>
                    if len(parts) != 5:
                        raise InventoryError(
                            "Invalid arguments for INVENTORY DECREMENT"
                        )
                    manager.decrement_inventory(parts[2], parts[3], int(parts[4]))
                    print("OK")
                elif subcommand == "TRANSFER":
                    # INVENTORY TRANSFER <SRC_LOCATION_ID> <DEST_LOCATION_ID> <ITEM_ID> <QUANTITY>
                    if len(parts) != 6:
                        raise InventoryError("Invalid arguments for INVENTORY TRANSFER")
                    manager.transfer_inventory(
                        parts[2], parts[3], parts[4], int(parts[5])
                    )
                    print("OK")
                elif subcommand == "OBSERVE":
                    # INVENTORY OBSERVE <LOCATION_ID>
                    if len(parts) != 3:
                        raise InventoryError("Invalid arguments for INVENTORY OBSERVE")
                    items = manager.observe_location(parts[2])
                    if not items:
                        print("EMPTY")
                    else:
                        for item_id, qty in items:
                            print(f"ITEM {item_id} {qty}")
                else:
                    raise InventoryError(f"Unknown inventory subcommand: {subcommand}")
            else:
                raise InventoryError(f"Unknown command: {command}")

        except InventoryError as e:
            print(f"ERR: {e}")
        except ValueError:
            print("ERR: Invalid quantity format")
        except Exception as e:
            # Catch-all for unexpected errors to prevent crash
            print(f"ERR: Unexpected error: {e}")
            # In a real app we might want to log the stack trace to stderr
            # import traceback
            # traceback.print_exc(file=sys.stderr)


if __name__ == "__main__":
    main()
