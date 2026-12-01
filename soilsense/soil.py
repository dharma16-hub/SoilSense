"""Module A logic: classify soil test values against reference ranges and derive
soil-limitation codes used by the recommendation engine.

Only measured chemistry is interpreted here. Nothing in this module says anything
about the microbial composition of the farmer's soil — that cannot be inferred
from NPK / pH / OC.
"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from . import lang as _lang

PARAM_META = {
    #  key: (english name, kannada name, unit)
    "ph": ("Soil pH", "ಮಣ್ಣಿನ ರಸಸಾರ (pH)", ""),
    "ec": ("Electrical conductivity", "ವಿದ್ಯುತ್ ವಾಹಕತೆ (EC)", "dS/m"),
    "oc": ("Organic carbon", "ಸಾವಯವ ಇಂಗಾಲ", "%"),
    "n": ("Available nitrogen", "ಲಭ್ಯ ಸಾರಜನಕ", "kg/ha"),
    "p": ("Available phosphorus", "ಲಭ್ಯ ರಂಜಕ", "kg/ha"),
    "k": ("Available potassium", "ಲಭ್ಯ ಪೊಟ್ಯಾಷ್", "kg/ha"),
    "s": ("Sulphur", "ಗಂಧಕ", "mg/kg"),
    "zn": ("Zinc", "ಸತು", "mg/kg"),
    "fe": ("Iron", "ಕಬ್ಬಿಣ", "mg/kg"),
    "mn": ("Manganese", "ಮ್ಯಾಂಗನೀಸ್", "mg/kg"),
    "cu": ("Copper", "ತಾಮ್ರ", "mg/kg"),
    "b": ("Boron", "ಬೋರಾನ್", "mg/kg"),
}
MACRO = ["ph", "ec", "oc", "n", "p", "k"]
MICRO = ["s", "zn", "fe", "mn", "cu", "b"]

# Plausibility bounds: values outside are almost certainly unit or typing errors.
PLAUSIBLE = {
    "ph": (2.5, 11.5), "ec": (0, 40), "oc": (0, 15), "n": (0, 2000), "p": (0, 500),
    "k": (0, 3000), "s": (0, 500), "zn": (0, 100), "fe": (0, 500), "mn": (0, 500),
    "cu": (0, 100), "b": (0, 20),
}

# (parameter, class) -> condition code consumed by the rule table
CONDITION_MAP = {
    ("oc", "low"): "OC_LOW", ("oc", "medium"): "OC_MEDIUM",
    ("n", "low"): "N_LOW", ("p", "low"): "P_LOW", ("k", "low"): "K_LOW",
    ("p", "high"): "P_HIGH",
    ("ph", "strongly_acidic"): ["PH_STRONG_ACIDIC", "PH_ACIDIC"],
    ("ph", "acidic"): "PH_ACIDIC",
    ("ph", "alkaline"): "PH_ALKALINE",
    ("ph", "strongly_alkaline"): ["PH_STRONG_ALKALINE", "PH_ALKALINE"],
    ("ec", "saline"): "EC_SALINE",
    ("s", "deficient"): "S_DEF", ("zn", "deficient"): "ZN_DEF", ("fe", "deficient"): "FE_DEF",
    ("mn", "deficient"): "MN_DEF", ("cu", "deficient"): "CU_DEF", ("b", "deficient"): "B_DEF",
}

CONDITION_LABELS = {
    "OC_LOW": ("Low organic carbon", "ಕಡಿಮೆ ಸಾವಯವ ಇಂಗಾಲ"),
    "OC_MEDIUM": ("Medium organic carbon", "ಮಧ್ಯಮ ಸಾವಯವ ಇಂಗಾಲ"),
    "N_LOW": ("Low available nitrogen", "ಕಡಿಮೆ ಸಾರಜನಕ"),
    "P_LOW": ("Low available phosphorus", "ಕಡಿಮೆ ರಂಜಕ"),
    "P_HIGH": ("High available phosphorus", "ಹೆಚ್ಚು ರಂಜಕ"),
    "K_LOW": ("Low available potassium", "ಕಡಿಮೆ ಪೊಟ್ಯಾಷ್"),
    "PH_ACIDIC": ("Acidic soil", "ಆಮ್ಲೀಯ ಮಣ್ಣು"),
    "PH_STRONG_ACIDIC": ("Strongly acidic soil", "ಬಲವಾದ ಆಮ್ಲೀಯ ಮಣ್ಣು"),
    "PH_ALKALINE": ("Alkaline soil", "ಕ್ಷಾರೀಯ ಮಣ್ಣು"),
    "PH_STRONG_ALKALINE": ("Strongly alkaline soil", "ಬಲವಾದ ಕ್ಷಾರೀಯ ಮಣ್ಣು"),
    "EC_SALINE": ("Saline soil", "ಲವಣಯುಕ್ತ ಮಣ್ಣು"),
    "S_DEF": ("Sulphur deficiency", "ಗಂಧಕ ಕೊರತೆ"),
    "ZN_DEF": ("Zinc deficiency", "ಸತು ಕೊರತೆ"),
    "FE_DEF": ("Iron deficiency", "ಕಬ್ಬಿಣ ಕೊರತೆ"),
    "MN_DEF": ("Manganese deficiency", "ಮ್ಯಾಂಗನೀಸ್ ಕೊರತೆ"),
    "CU_DEF": ("Copper deficiency", "ತಾಮ್ರ ಕೊರತೆ"),
    "B_DEF": ("Boron deficiency", "ಬೋರಾನ್ ಕೊರತೆ"),
}

# Advisory notes for conditions that need no intervention but do change advice.
CONDITION_NOTES = {
    "P_HIGH": ("Phosphorus is already high: extra phosphatic fertilizer (e.g. DAP) is unlikely to help. "
               "Discuss reducing it with your KVK.",
               "ರಂಜಕ ಈಗಾಗಲೇ ಹೆಚ್ಚು: ಹೆಚ್ಚುವರಿ ಡಿಎಪಿ ಉಪಯೋಗವಾಗುವ ಸಾಧ್ಯತೆ ಕಡಿಮೆ. ಕೆವಿಕೆ ಜೊತೆ ಚರ್ಚಿಸಿ."),
}

SEVERITY = {"low": 2, "deficient": 2, "strongly_acidic": 2, "strongly_alkaline": 2, "saline": 2,
            "acidic": 1, "alkaline": 1, "medium": 0, "neutral": 0, "normal": 0, "sufficient": 0,
            "high": 0}


@dataclass
class ParamResult:
    parameter: str
    value: float
    cls: str
    label_en: str
    label_kn: str
    unit: str
    source_id: str
    severity: int
    label_ta: str = ""

    def label(self, lang: str = "en") -> str:
        """Status word (Low, Deficient...) in `lang`, falling back to English."""
        return _lang.pick({"en": self.label_en, "kn": self.label_kn, "ta": self.label_ta}, lang)


class ValidationError(ValueError):
    pass


def validate_values(values: dict) -> dict:
    """Return cleaned numeric values; raise for implausible entries."""
    clean, errors = {}, []
    for p, v in values.items():
        if p not in PARAM_META or v is None or v == "":
            continue
        try:
            f = float(v)
        except (TypeError, ValueError):
            errors.append(f"{p}: not a number ({v!r})")
            continue
        if f != f:  # NaN
            continue
        lo, hi = PLAUSIBLE[p]
        if not lo <= f <= hi:
            errors.append(f"{PARAM_META[p][0]} = {f} is outside the plausible range {lo}–{hi} "
                          f"{PARAM_META[p][2]}. Check the unit.")
            continue
        clean[p] = f
    if errors:
        raise ValidationError("; ".join(errors))
    return clean


def classify(values: dict, ranges: pd.DataFrame) -> dict[str, ParamResult]:
    """Classify each provided value. Intervals are [min, max)."""
    values = validate_values(values)
    out = {}
    for p, v in values.items():
        rr = ranges[ranges.parameter == p]
        hit = rr[(rr["min"].astype(float) <= v) & (v < rr["max"].astype(float))]
        if hit.empty:
            continue
        r = hit.iloc[0]
        out[p] = ParamResult(p, v, r["class"], r["label_en"], r["label_kn"], r["unit"],
                             r["source_id"], SEVERITY.get(r["class"], 0),
                             label_ta=_lang.field(r, "label", "ta") if "label_ta" in r else "")
    return out


def conditions(classified: dict[str, ParamResult]) -> list[str]:
    codes: list[str] = []
    for p, r in classified.items():
        c = CONDITION_MAP.get((p, r.cls))
        if c is None:
            continue
        for code in ([c] if isinstance(c, str) else c):
            if code not in codes:
                codes.append(code)
    return codes


def percentile_in(reference: pd.Series, value: float) -> float | None:
    """Percent of reference samples with a value <= the farmer's value."""
    ref = pd.to_numeric(reference, errors="coerce").dropna()
    if len(ref) < 10:
        return None
    return float((ref <= value).mean() * 100)

# ---------------------------------------------------------------------------
# Tamil — FIRST DRAFT, NOT REVIEWED (D-32). Short labels only.
# PARAM_META stays a 3-tuple (en, kn, unit), so Tamil lives alongside it rather
# than extending that tuple, which would put a language where the unit is.
# ---------------------------------------------------------------------------
PARAM_TA = {
    "ph": "மண் கார-அமிலத்தன்மை (pH)",
    "ec": "மின் கடத்துத்திறன் (EC)",
    "oc": "கரிமக் கரிமம்",
    "n": "கிடைக்கும் தழைச்சத்து",
    "p": "கிடைக்கும் மணிச்சத்து",
    "k": "கிடைக்கும் சாம்பல் சத்து",
    "s": "கந்தகம்",
    "zn": "துத்தநாகம்",
    "fe": "இரும்பு",
    "mn": "மாங்கனீசு",
    "cu": "செம்பு",
    "b": "போரான்",
}

CONDITION_LABELS_TA = {
    "OC_LOW": "குறைந்த கரிமக் கரிமம்",
    "OC_MEDIUM": "நடுத்தர கரிமக் கரிமம்",
    "N_LOW": "குறைந்த தழைச்சத்து",
    "P_LOW": "குறைந்த மணிச்சத்து",
    "P_HIGH": "அதிக மணிச்சத்து",
    "K_LOW": "குறைந்த சாம்பல் சத்து",
    "PH_ACIDIC": "அமிலத்தன்மை கொண்ட மண்",
    "PH_STRONG_ACIDIC": "கடும் அமிலத்தன்மை கொண்ட மண்",
    "PH_ALKALINE": "காரத்தன்மை கொண்ட மண்",
    "PH_STRONG_ALKALINE": "கடும் காரத்தன்மை கொண்ட மண்",
    "EC_SALINE": "உப்புத்தன்மை கொண்ட மண்",
    "S_DEF": "கந்தகக் குறைபாடு",
    "ZN_DEF": "துத்தநாகக் குறைபாடு",
    "FE_DEF": "இரும்புக் குறைபாடு",
    "MN_DEF": "மாங்கனீசுக் குறைபாடு",
    "CU_DEF": "செம்புக் குறைபாடு",
    "B_DEF": "போரான் குறைபாடு",
}

CONDITION_NOTES_TA = {
    "P_HIGH": "மணிச்சத்து ஏற்கனவே அதிகமாக உள்ளது: கூடுதல் மணிச்சத்து உரம் (எ.கா. DAP) "
              "பயன் தரும் வாய்ப்பு குறைவு. குறைப்பது குறித்து உங்கள் கே.வி.கே.-வுடன் கலந்தாலோசியுங்கள்.",
}

# Promote the legacy 2-tuples to dicts so `lang.pick` can serve any language.
for _k, _ta in CONDITION_LABELS_TA.items():
    _cur = CONDITION_LABELS.get(_k)
    if isinstance(_cur, tuple):
        CONDITION_LABELS[_k] = {"en": _cur[0], "kn": _cur[1], "ta": _ta}
for _k, _ta in CONDITION_NOTES_TA.items():
    _cur = CONDITION_NOTES.get(_k)
    if isinstance(_cur, tuple):
        CONDITION_NOTES[_k] = {"en": _cur[0], "kn": _cur[1], "ta": _ta}


def param_name(key: str, lang: str = "en") -> str:
    """Display name of a soil parameter in `lang`, falling back to English."""
    en, kn, _unit = PARAM_META[key]
    return _lang.pick({"en": en, "kn": kn, "ta": PARAM_TA.get(key)}, lang)


def param_unit(key: str) -> str:
    return PARAM_META[key][2]
