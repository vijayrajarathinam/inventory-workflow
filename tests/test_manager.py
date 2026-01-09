import pytest
import os
from src.manager import InventoryManager, InventoryError

TEST_DB = "test_inventory.db"


@pytest.fixture
def manager():
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)
    mgr = InventoryManager(TEST_DB)
    yield mgr
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)


def test_register_location(manager):
    manager.register_location("LOC1")
    with pytest.raises(InventoryError, match="already exists"):
        manager.register_location("LOC1")


def test_unregister_location(manager):
    manager.register_location("LOC1")
    manager.unregister_location("LOC1")
    with pytest.raises(InventoryError, match="does not exist"):
        manager.unregister_location("LOC1")


def test_unregister_location_with_inventory(manager):
    manager.register_location("LOC1")
    manager.increment_inventory("LOC1", "ITEM1", 10)
    with pytest.raises(InventoryError, match="has inventories"):
        manager.unregister_location("LOC1")


def test_increment_inventory(manager):
    manager.register_location("LOC1")
    manager.increment_inventory("LOC1", "ITEM1", 10)
    items = manager.observe_location("LOC1")
    assert items == [("ITEM1", 10)]

    manager.increment_inventory("LOC1", "ITEM1", 5)
    items = manager.observe_location("LOC1")
    assert items == [("ITEM1", 15)]


def test_decrement_inventory(manager):
    manager.register_location("LOC1")
    manager.increment_inventory("LOC1", "ITEM1", 10)
    manager.decrement_inventory("LOC1", "ITEM1", 4)
    items = manager.observe_location("LOC1")
    assert items == [("ITEM1", 6)]

    with pytest.raises(InventoryError, match="Insufficient quantity"):
        manager.decrement_inventory("LOC1", "ITEM1", 10)


def test_decrement_to_zero_removes_item(manager):
    manager.register_location("LOC1")
    manager.increment_inventory("LOC1", "ITEM1", 10)
    manager.decrement_inventory("LOC1", "ITEM1", 10)
    items = manager.observe_location("LOC1")
    assert items == []


def test_transfer_inventory(manager):
    manager.register_location("LOC1")
    manager.register_location("LOC2")
    manager.increment_inventory("LOC1", "ITEM1", 10)

    manager.transfer_inventory("LOC1", "LOC2", "ITEM1", 3)

    items1 = manager.observe_location("LOC1")
    items2 = manager.observe_location("LOC2")

    assert items1 == [("ITEM1", 7)]
    assert items2 == [("ITEM1", 3)]


def test_transfer_insufficient_source(manager):
    manager.register_location("LOC1")
    manager.register_location("LOC2")
    manager.increment_inventory("LOC1", "ITEM1", 5)

    with pytest.raises(InventoryError, match="Insufficient quantity"):
        manager.transfer_inventory("LOC1", "LOC2", "ITEM1", 10)


def test_observe_nonexistent_location(manager):
    with pytest.raises(InventoryError, match="does not exist"):
        manager.observe_location("NONEXISTENT")
