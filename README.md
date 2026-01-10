# Inventory Management Tool

A robust, concurrent-safe command-line tool for managing warehouse locations and inventory.

## Design Decisions

### Persistence: SQLite

I chose **SQLite** (`sqlite3`) for the persistence layer.

- **Concurrency**: The requirements stated that the tool must support multiple instances running concurrently. SQLite handles file locking and concurrency natively and robustly, preventing data corruption that can easily occur with flat files (JSON/CSV) without complex manual locking mechanisms.
- **Reliability**: ACID properties ensure that operations like transfers (decrement source + increment dest) are atomic.
- **Simplicity**: Python has built-in support for SQLite, requiring no external dependencies.

### Architecture

- **`src/database.py`**: Handles database connection and schema initialization.
- **`src/manager.py`**: Contains the core business logic. It enforces all the rules (e.g., no negative inventory, location existence checks) and raises `InventoryError` for the CLI to handle.
- **`src/main.py`**: The entry point. It reads from stdin, parses commands, calls the manager, and formats the output.

### Testing

- **Unit Tests**: `pytest` is used to verify all logic paths and error conditions.
- **Concurrency Tests**: A custom script spawns multiple subprocesses to hammer the database simultaneously, verifying that no updates are lost.

## How to Run

### Prerequisites

- Python 3.8+

### Setup

No external dependencies are required for the tool itself.
To run tests, install `pytest`:

```bash
pip install pytest
```

### Running the Tool

You can run the tool interactively or by piping input.

**Interactive Mode:**

```bash
python -m src.main
```

(Type commands, press Enter. Ctrl+C to exit)

**File Input:**

```bash
# Windows PowerShell
Get-Content example_input.txt | python -m src.main

# Linux/Mac/Git Bash
python -m src.main < example_input.txt
```

### Running Tests

**Unit Tests:**

```bash
python -m pytest tests
```

**Concurrency Test:**

```bash
python tests/test_concurrency.py
```

## Command Reference

- `LOCATION REGISTER <ID>`
- `LOCATION UNREGISTER <ID>`
- `INVENTORY INCREMENT <LOC_ID> <ITEM_ID> <QTY>`
- `INVENTORY DECREMENT <LOC_ID> <ITEM_ID> <QTY>`
- `INVENTORY TRANSFER <SRC_ID> <DEST_ID> <ITEM_ID> <QTY>`
- `INVENTORY OBSERVE <LOC_ID>`
