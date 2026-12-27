import json

import pytest

from cafe_config import load_config


def test_defaults_are_neutral():
    config = load_config({})
    assert config["cafe_name"] == "My Cafe"
    assert config["contact_phone"] == ""
    assert config["invite_link"] == ""
    assert "King" not in json.dumps(config, ensure_ascii=False)


def test_env_overrides_identity_and_menu():
    config = load_config({
        "CAFE_NAME": "Cafe Luna",
        "CAFE_CURRENCY": "EUR",
        "CAFE_PRICE_MULTIPLIER": "1000",
        "CAFE_MENU_JSON": '{"hot": {"title": "Hot", "items": [["Tea", 30]]}}',
        "CAFE_REWARDS_JSON": '{"1": {"name": "Cake", "points": 50}}',
    })
    assert config["cafe_name"] == "Cafe Luna"
    assert config["currency"] == "EUR"
    assert config["price_multiplier"] == 1000
    assert config["menu"]["hot"]["items"] == [("Tea", 30)]
    assert config["rewards"]["1"]["points"] == 50


def test_config_file_and_env_precedence(tmp_path):
    path = tmp_path / "cafe.config.json"
    path.write_text(json.dumps({"cafe_name": "From File", "currency": "GBP"}), encoding="utf-8")
    config = load_config({"CAFE_CONFIG_PATH": str(path), "CAFE_NAME": "From Env"})
    assert config["cafe_name"] == "From Env"
    assert config["currency"] == "GBP"


def test_invalid_menu_and_rewards_rejected():
    with pytest.raises(ValueError):
        load_config({"CAFE_MENU_JSON": '{"hot": {"items": [["Tea", 0]]}}'})
    with pytest.raises(ValueError):
        load_config({"CAFE_REWARDS_JSON": '{"1": {"name": "Cake", "points": -1}}'})
    with pytest.raises(ValueError):
        load_config({"CAFE_CONFIG_PATH": "/nonexistent/cafe.config.json"})
