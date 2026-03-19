import os
from functools import lru_cache

import yaml

LOCALES_DIR = os.path.join(os.path.dirname(__file__), "..", "locales")
SUPPORTED_LOCALES = ("uk", "en", "ru")
DEFAULT_LOCALE = "en"


@lru_cache(maxsize=8)
def _load_locale(locale: str) -> dict:
    path = os.path.join(LOCALES_DIR, f"{locale}.yaml")
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def t(key: str, locale: str = DEFAULT_LOCALE, **kwargs) -> str:
    if locale not in SUPPORTED_LOCALES:
        locale = DEFAULT_LOCALE

    data = _load_locale(locale)
    text = data.get(key, None)

    if text is None and locale != DEFAULT_LOCALE:
        text = _load_locale(DEFAULT_LOCALE).get(key, key)

    if text is None:
        text = key

    return text.format(**kwargs) if kwargs else text
