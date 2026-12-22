from cart_core import add_item, checkout, get_cart, get_order, init_cart_db


def test_cart_checkout_persists_order_and_items(tmp_path):
    db_path = tmp_path / "data" / "loyalty.db"
    init_cart_db(db_path)
    product = add_item(db_path, 123, "food", 0)
    assert product["price"] > 0
    cart = get_cart(db_path, 123)
    assert len(cart["items"]) == 1
    assert cart["total_toman"] == product["price"]

    order = checkout(db_path, 123)
    assert order["status"] == "pending_payment"
    assert get_cart(db_path, 123)["items"] == []
    stored = get_order(db_path, 123, order["order_number"])
    assert stored is not None
    assert stored["items"][0]["product_name"] == product["name"]
