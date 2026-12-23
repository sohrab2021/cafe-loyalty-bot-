import json
from pathlib import Path

from i18n import SUPPORTED_LANGS, load_locale, t

ROOT = Path(__file__).resolve().parents[1]
LOCALES = ROOT / "locales"


def test_all_locales_have_the_same_keys():
    reference = set(json.loads((LOCALES / "fa.json").read_text(encoding="utf-8")))
    for language in SUPPORTED_LANGS:
        current = set(json.loads((LOCALES / f"{language}.json").read_text(encoding="utf-8")))
        assert current == reference, f"Locale key mismatch: {language}"


def test_translations_format_parameters():
    assert t("points_balance", "en", points=42) == "⭐ Your current points: 42"


def test_unknown_language_falls_back_to_persian():
    assert load_locale("xx")["choose_language"] == load_locale("fa")["choose_language"]


def test_cart_translations_exist_for_every_supported_language():
    required = {
        "cart_title",
        "cart_total",
        "cart_empty",
        "checkout_button",
        "clear_cart_button",
        "cart_added",
        "view_cart_button",
        "order_saved",
        "order_number",
        "payment_disclaimer",
    }
    for language in SUPPORTED_LANGS:
        locale = load_locale(language)
        assert required <= locale.keys(), f"Missing cart translations: {language}"


def test_cart_translations_format_parameters():
    assert t("cart_total", "en", amount="12.00 EUR") == "Total: 12.00 EUR"
    assert t("order_number", "de", number="KC-000001") == "Bestellnummer: KC-000001"
