from orderflow.inventory import Warehouse, allocate_order, release_order


def test_repeated_sku_can_use_exact_total_stock_and_release_it():
    warehouse = Warehouse({"A": 5})
    items = [{"sku": "A", "quantity": 2}, {"sku": "A", "quantity": 3}]

    assert allocate_order(warehouse, "ORDER-1", items)
    assert warehouse.available == {"A": 0}
    assert warehouse.reserved == {"ORDER-1": {"A": 5}}
    release_order(warehouse, "ORDER-1")
    assert warehouse.available == {"A": 5}
    assert warehouse.reserved == {}


def test_overallocation_of_repeated_sku_does_not_change_any_stock():
    warehouse = Warehouse({"A": 5, "B": 4})
    items = [{"sku": "B", "quantity": 2}, {"sku": "A", "quantity": 3},
             {"sku": "A", "quantity": 3}]

    assert not allocate_order(warehouse, "ORDER-2", items)
    assert warehouse.available == {"A": 5, "B": 4}
    assert warehouse.reserved == {}


def test_repeated_reference_is_idempotent_for_equivalent_items():
    warehouse = Warehouse({"A": 9})
    first = [{"sku": "A", "quantity": 3}]
    retried = [{"sku": "A", "quantity": 1}, {"sku": "A", "quantity": 2}]

    assert allocate_order(warehouse, "ORDER-3", first)
    assert allocate_order(warehouse, "ORDER-3", retried)
    assert warehouse.available == {"A": 6}
    assert warehouse.reserved == {"ORDER-3": {"A": 3}}
    release_order(warehouse, "ORDER-3")
    assert warehouse.available == {"A": 9}


def test_repeated_reference_with_different_items_is_rejected_without_state_change():
    warehouse = Warehouse({"A": 9, "B": 4})
    assert allocate_order(warehouse, "ORDER-4", [{"sku": "A", "quantity": 3}])
    assert not allocate_order(warehouse, "ORDER-4", [{"sku": "B", "quantity": 1}])
    assert warehouse.available == {"A": 6, "B": 4}
    assert warehouse.reserved == {"ORDER-4": {"A": 3}}

