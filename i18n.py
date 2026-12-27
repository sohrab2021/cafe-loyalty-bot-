"""Small JSON-based translations for the customer-facing bot commands."""
import json
import os
from functools import lru_cache
from pathlib import Path

SUPPORTED_LANGS = ("fa", "en", "ar", "ru", "zh", "es", "fr", "de", "tr", "hi")
LANGUAGE_NAMES = {
    "fa": "🇮🇷 فارسی",
    "en": "🇬🇧 English",
    "ar": "🇸🇦 العربية",
    "ru": "🇷🇺 Русский",
    "zh": "🇨🇳 中文",
    "es": "🇪🇸 Español",
    "fr": "🇫🇷 Français",
    "de": "🇩🇪 Deutsch",
    "tr": "🇹🇷 Türkçe",
    "hi": "🇮🇳 हिन्दी"
}

# An unsupported DEFAULT_LANG (for example a typo in .env) must not break
# startup or silently pick a missing locale file; fall back to Persian,
# the reference locale.
_env_default_lang = os.getenv("DEFAULT_LANG", "fa").strip().lower()
DEFAULT_LANG = _env_default_lang if _env_default_lang in SUPPORTED_LANGS else "fa"


@lru_cache(maxsize=10)
def load_locale(lang: str) -> dict:
    code = lang if lang in SUPPORTED_LANGS else DEFAULT_LANG
    path = Path(__file__).parent / "locales" / f"{code}.json"
    if not path.exists():
        path = Path(__file__).parent / "locales" / "fa.json"
    return json.loads(path.read_text(encoding="utf-8"))


def t(key: str, lang: str = DEFAULT_LANG, **kwargs) -> str:
    translations = load_locale(lang)
    template = translations.get(key, load_locale("fa").get(key, key))
    try:
        return template.format(**kwargs) if kwargs else template
    except (KeyError, ValueError):
        return template
