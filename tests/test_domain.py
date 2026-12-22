from src.domain import get_product, parse_addpoints, format_toman


def test_parse_addpoints():
    assert parse_addpoints("123456 50 purchase 102") == (123456, 50, "purchase 102")


def test_parse_addpoints_rejects_zero():
    try:
        parse_addpoints("123 0")
    except ValueError:
        pass
    else:
        raise AssertionError("zero points must be rejected")


def test_pizza_price_is_server_selected():
    product = get_product("pizza", 0, "double")
    assert product["price"] == 700000
    assert product["key"] == "pizza_0_double"


def test_invalid_product_is_rejected():
    for args in [("unknown", 0, ""), ("food", 99, ""), ("pizza", 0, "")]:
        try:
            get_product(*args)
        except ValueError:
            continue
        raise AssertionError(f"expected invalid product rejection: {args}")


def test_format_toman():
    assert format_toman(1250000) == "1,250,000"
