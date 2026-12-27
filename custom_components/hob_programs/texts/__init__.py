"""Everything people read, one file per language. To add a language, copy en.py and list it here."""

from ..const import LANGUAGE_AUTO
from . import de, en, es, fr, it, nl, pl, ro, ru, sr, tr, uk

_ALL = {
    "en": en,
    "sr": sr,
    "de": de,
    "fr": fr,
    "it": it,
    "es": es,
    "pl": pl,
    "uk": uk,
    "ro": ro,
    "nl": nl,
    "tr": tr,
    "ru": ru,
}

LANGUAGES = tuple(_ALL)
MESSAGES = {code: module.MESSAGES for code, module in _ALL.items()}
ZONE_NAMES = {code: module.ZONES for code, module in _ALL.items()}
DISH_NAMES = {code: module.DISHES for code, module in _ALL.items()}


def pick_language(setting: str | None, system: str) -> str:
    """The chosen language, or the one Home Assistant uses, or English."""
    if setting in LANGUAGES:
        return setting
    code = system.split("-")[0].lower()
    return code if setting in (None, LANGUAGE_AUTO) and code in LANGUAGES else "en"
