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
