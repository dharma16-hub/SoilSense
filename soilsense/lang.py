"""Language registry and lookup with fallback.

Why this module exists
----------------------
v2 carried every piece of farmer-facing text as an ``(en, kn)`` pair: tuples in
``i18n.STRINGS``, ``engine.GRADE_LABEL`` and ``soil.CONDITION_LABELS``, and
``*_en`` / ``*_kn`` column pairs in the seed CSVs. Adding a third language that
way means editing every one of those by hand, and a fourth means doing it again.

This module makes a language a *data* decision rather than a code one:

  * register the language in ``LANGUAGES``
  * add ``<field>_<code>`` columns to the seed CSVs, or dict entries to the
    string tables
  * anything still missing falls back to English rather than failing

Nothing here replaces the existing pairs. ``pick()`` reads the legacy 2-tuples
and the new dicts alike, so v2 data keeps working untouched while new data can
carry any number of languages. See DECISIONS.md D-29.
"""
from __future__ import annotations

DEFAULT = "en"

#: Position of each language in a legacy ``(en, kn)`` tuple. Order is fixed:
#: appending a language here would silently re-map existing tuples.
LEGACY_ORDER = ("en", "kn")

LANGUAGES: dict[str, dict] = {
    "en": {"english_name": "English", "native_name": "English",
           "enabled": True, "reviewed": True},
    "kn": {"english_name": "Kannada", "native_name": "ಕನ್ನಡ",
           "enabled": True, "reviewed": False},
    # Enabled for the Tamil Nadu edition. All farmer-facing text has a Tamil
    # first draft (D-33, D-35); anything blank falls back to English. Not yet
    # reviewed by a Tamil-reading agronomist, so `reviewed` stays False.
    "ta": {"english_name": "Tamil", "native_name": "தமிழ்",
           "enabled": True, "reviewed": False},
}


def normalise(lang: str | None) -> str:
    """Return a known language code. Anything unrecognised becomes English."""
    if lang in LANGUAGES:
        return lang
    return DEFAULT


def enabled() -> list[str]:
    """Codes a farmer may choose, English first."""
    codes = [c for c, meta in LANGUAGES.items() if meta.get("enabled")]
    return sorted(codes, key=lambda c: (c != DEFAULT, c))


def is_reviewed(lang: str) -> bool:
    """True once a native-speaking agronomist has reviewed this language.

    Untrue for Kannada and Tamil today (D-20). The interface should say so
    rather than present unreviewed farmer-facing text as final.
    """
    return bool(LANGUAGES.get(normalise(lang), {}).get("reviewed"))


def pick(value, lang: str = DEFAULT) -> str:
    """Read one localized value, whatever shape it is stored in.

    Accepts the legacy ``(en, kn)`` tuple, a ``{code: text}`` dict, or a plain
    string. Falls back to English when the requested language is missing or
    blank, so a half-translated table degrades instead of breaking.
    """
    lang = normalise(lang)
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        text = value.get(lang) or value.get(DEFAULT)
        return text or ""
    if isinstance(value, (tuple, list)):
        if lang in LEGACY_ORDER:
            i = LEGACY_ORDER.index(lang)
            if i < len(value) and value[i]:
                return value[i]
        return value[0] if value else ""
    return str(value)


def field(row, base: str, lang: str = DEFAULT) -> str:
    """Read ``<base>_<lang>`` from a CSV row or DataFrame row, falling back.

    ``field(practice, "name", "ta")`` returns ``name_ta`` when that column
    exists and is non-empty, otherwise ``name_en``. Adding Tamil to a seed CSV
    therefore needs no change here or in any caller.
    """
    lang = normalise(lang)
    for code in (lang, DEFAULT):
        try:
            value = row[f"{base}_{code}"]
        except (KeyError, IndexError, TypeError, AttributeError):
            value = None
        if value is not None and str(value).strip() and str(value) != "nan":
            return str(value)
    return ""


def available_for(row, base: str) -> list[str]:
    """Which registered languages this row actually has text for."""
    out = []
    for code in LANGUAGES:
        try:
            value = row[f"{base}_{code}"]
        except (KeyError, IndexError, TypeError, AttributeError):
            continue
        if value is not None and str(value).strip() and str(value) != "nan":
            out.append(code)
    return out


def texts_for(row, bases) -> dict[str, dict[str, str]]:
    """Collect every language of every named field on one row.

    Used by the engine so a Recommendation carries its text in all available
    languages rather than in two fixed attributes.
    """
    return {
        base: {code: field(row, base, code) for code in available_for(row, base)}
        for base in bases
    }
