"""Small JSON-backed message catalog for Persian and English."""
import json
from importlib.resources import files

_CACHE = {}


def get_message(key, language="fa", **values):
    lang = language if language in ("fa", "en") else "fa"
    if "fa" not in _CACHE:
        _CACHE["fa"] = json.loads(files("src.messages").joinpath("fa.json").read_text(encoding="utf-8"))
    if lang not in _CACHE:
        source = files("src.messages").joinpath(f"{lang}.json").read_text(encoding="utf-8")
        _CACHE[lang] = json.loads(source)
    template = _CACHE[lang].get(key) or _CACHE["fa"].get(key, key)
    return template.format(**values)
