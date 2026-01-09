import subprocess
import sys
import os

sys.path.append(os.getcwd())
import time
from src.manager import InventoryManager

DB_NAME = "concurrency_test.db"
LOCATION = "CONC_LOC"
ITEM = "ITEM_X"
NUM_PROCESSES = 5
INCREMENTS_PER_PROCESS = 20


def worker():
    # Each worker increments the item 20 times
    # We use the CLI to simulate real usage
    input_str = ""
    for _ in range(INCREMENTS_PER_PROCESS):
        input_str += f"INVENTORY INCREMENT {LOCATION} {ITEM} 1\n"

    # Run the CLI tool
    process = subprocess.Popen(
        [sys.executable, "-m", "src.main", "--db", DB_NAME],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    stdout, stderr = process.communicate(input=input_str)
    if process.returncode != 0:
        print(f"Worker failed: {stderr}")


def main():
    if os.path.exists(DB_NAME):
        os.remove(DB_NAME)

    # Setup: Register location
    mgr = InventoryManager(DB_NAME)
    mgr.register_location(LOCATION)

    print(
        f"Starting {NUM_PROCESSES} processes, each incrementing {INCREMENTS_PER_PROCESS} times..."
    )

    processes = []
    for _ in range(NUM_PROCESSES):
        p = subprocess.Popen(
            [sys.executable, "tests/test_concurrency.py", "worker"],
            env={**os.environ, "PYTHONPATH": os.getcwd()},
        )
        processes.append(p)

    for p in processes:
        p.wait()

    # Verify
    items = mgr.observe_location(LOCATION)
    print(f"Final items: {items}")

    expected_qty = NUM_PROCESSES * INCREMENTS_PER_PROCESS
    actual_qty = items[0][1] if items else 0

    if actual_qty == expected_qty:
        print("SUCCESS: Concurrency test passed!")
    else:
        print(f"FAILURE: Expected {expected_qty}, got {actual_qty}")
        sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "worker":
        worker()
    else:
        main()
