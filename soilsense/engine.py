"""Module D: transparent, evidence-linked rule engine.

Pipeline:  soil conditions  ->  rule table (practice_conditions)
           -> crop compatibility filter -> attach study_results evidence
           -> rank by (rule priority, evidence grade, conditions covered)

Design constraints (from the project brief):
  * no black-box model; every output traces to a rule row and evidence rows
  * never invent a dose and never promise a yield increase
  * always state applicability and limitations
"""
from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from . import db
from . import lang as _lang
from .soil import CONDITION_LABELS, CONDITION_NOTES

ENGINE_VERSION = "rules-0.2.0"

GRADE_RANK = {"A": 1, "B": 2, "C": 3, "D": 4, "I": 5}
GRADE_LABEL = {
    "A": ("Strong — combined analysis of many studies",
          "ಬಲವಾದ — ಹಲವು ಅಧ್ಯಯನಗಳ ಸಂಯೋಜಿತ ವಿಶ್ಲೇಷಣೆ"),
    "B": ("Good — long-term replicated field trial",
          "ಉತ್ತಮ — ದೀರ್ಘಕಾಲೀನ ಪುನರಾವರ್ತಿತ ಕ್ಷೇತ್ರ ಪ್ರಯೋಗ"),
    "C": ("Limited — individual field trials",
          "ಸೀಮಿತ — ಪ್ರತ್ಯೇಕ ಕ್ಷೇತ್ರ ಪ್ರಯೋಗಗಳು"),
    "D": ("Preliminary — observational comparison",
          "ಪ್ರಾಥಮಿಕ — ವೀಕ್ಷಣಾ ಹೋಲಿಕೆ"),
    "I": ("Indirect — general evidence for this class of input, not this specific organism",
          "ಪರೋಕ್ಷ — ಈ ವರ್ಗದ ಒಳಸುರಿಗೆ ಸಾಮಾನ್ಯ ಪುರಾವೆ ಮಾತ್ರ"),
    None: ("No study curated yet — standard agronomic practice; confirm with a soil lab or KVK",
           "ಅಧ್ಯಯನ ಸೇರಿಸಿಲ್ಲ — ಮಣ್ಣು ಪ್ರಯೋಗಾಲಯ ಅಥವಾ ಕೆವಿಕೆ ಜೊತೆ ದೃಢಪಡಿಸಿ"),
}
PRIORITY_LABEL = {1: ("Primary", "ಪ್ರಮುಖ"), 2: ("Supporting", "ಪೂರಕ"), 3: ("Exploratory", "ಪರಿಶೀಲನಾತ್ಮಕ")}

# Tamil — FIRST DRAFT, NOT REVIEWED (D-32). Promoted into the tables above so
# `lang.pick` serves all three languages from one place.
_GRADE_TA = {
    "A": "வலுவானது — பல ஆய்வுகளின் ஒருங்கிணைந்த பகுப்பாய்வு",
    "B": "நல்லது — நீண்டகால மீள்சோதனை செய்யப்பட்ட வயல் சோதனை",
    "C": "குறைவானது — தனித்தனி வயல் சோதனைகள்",
    "D": "ஆரம்பநிலை — கண்காணிப்பு ஒப்பீடு",
    "I": "மறைமுகம் — இந்த வகை இடுபொருளுக்கான பொதுவான சான்று மட்டுமே, "
         "இந்தக் குறிப்பிட்ட உயிரினத்திற்கு அல்ல",
    None: "ஆய்வு எதுவும் சேர்க்கப்படவில்லை — வழக்கமான வேளாண் முறை; "
          "மண் ஆய்வகம் அல்லது கே.வி.கே.-வுடன் உறுதிப்படுத்துங்கள்",
}
_PRIORITY_TA = {1: "முதன்மை", 2: "துணை", 3: "ஆய்வுக்குரியது"}

for _k, _ta in _GRADE_TA.items():
    _cur = GRADE_LABEL.get(_k)
    if isinstance(_cur, tuple):
        GRADE_LABEL[_k] = {"en": _cur[0], "kn": _cur[1], "ta": _ta}
for _k, _ta in _PRIORITY_TA.items():
    _cur = PRIORITY_LABEL.get(_k)
    if isinstance(_cur, tuple):
        PRIORITY_LABEL[_k] = {"en": _cur[0], "kn": _cur[1], "ta": _ta}

#: What the farmer told us about their system. Only `organic` applies the
#: no-synthetic-inputs constraint (D-24); `transition` keeps every option open
#: because a farmer mid-conversion may still use them.
FARMING_SYSTEMS = ("conventional", "transition", "organic")
ORGANIC = "organic"

#: Shown only inside the natural farming pathway (D-28). A farmer choosing this
#: path is making an economic decision about their household and is owed the
#: number, however unflattering it is to the tradition.
ORGANIC_YIELD_NOTE = (
    "Published meta-analyses put organic yields roughly 20% lower on average than "
    "conventional. That is a global average and may not describe your field."
)

STANDING_LIMITS = [
    "SoilSense reads your soil chemistry only. It cannot tell which microbes are in your soil.",
    "Evidence comes from other locations and seasons; results in your field may differ.",
    "Organic management reliably increases soil microbial activity and biomass. Its effect on "
    "microbial diversity is not established by meta-analysis (see study S013).",
    "No dose is calculated here. Use your Soil Health Card, product label or UAS / KVK package of practices.",
]

# Kannada and Tamil for every sentence the engine generates itself (D-35).
# Keyed by the English text, so STANDING_LIMITS and ORGANIC_YIELD_NOTE stay plain
# English strings for existing callers and the PDF. First drafts, unreviewed.
_GENERATED_I18N: dict[str, dict[str, str]] = {
    STANDING_LIMITS[0]: {
        "kn": "SoilSense ನಿಮ್ಮ ಮಣ್ಣಿನ ರಸಾಯನಶಾಸ್ತ್ರವನ್ನು ಮಾತ್ರ ಓದುತ್ತದೆ. ನಿಮ್ಮ ಮಣ್ಣಿನಲ್ಲಿ ಯಾವ ಸೂಕ್ಷ್ಮಜೀವಿಗಳಿವೆ ಎಂದು ಅದು ಹೇಳಲಾರದು.",
        "ta": "SoilSense உங்கள் மண்ணின் வேதியியலை மட்டுமே படிக்கிறது. உங்கள் மண்ணில் எந்த நுண்ணுயிரிகள் உள்ளன என்பதை அதனால் சொல்ல முடியாது."},
    STANDING_LIMITS[1]: {
        "kn": "ಪುರಾವೆಗಳು ಬೇರೆ ಸ್ಥಳಗಳು ಮತ್ತು ಹಂಗಾಮುಗಳಿಂದ ಬಂದಿವೆ; ನಿಮ್ಮ ಹೊಲದ ಫಲಿತಾಂಶ ಬೇರೆಯಾಗಬಹುದು.",
        "ta": "சான்றுகள் வேறு இடங்கள் மற்றும் பருவங்களிலிருந்து வந்தவை; உங்கள் வயலில் முடிவுகள் வேறுபடலாம்."},
    STANDING_LIMITS[2]: {
        "kn": "ಸಾವಯವ ನಿರ್ವಹಣೆ ಮಣ್ಣಿನ ಸೂಕ್ಷ್ಮಜೀವಿ ಚಟುವಟಿಕೆ ಮತ್ತು ಜೀವರಾಶಿಯನ್ನು ವಿಶ್ವಾಸಾರ್ಹವಾಗಿ ಹೆಚ್ಚಿಸುತ್ತದೆ. "
              "ಸೂಕ್ಷ್ಮಜೀವಿ ವೈವಿಧ್ಯದ ಮೇಲಿನ ಅದರ ಪರಿಣಾಮ ಮೆಟಾ-ವಿಶ್ಲೇಷಣೆಯಿಂದ ಸ್ಥಾಪಿತವಾಗಿಲ್ಲ (ಅಧ್ಯಯನ S013 ನೋಡಿ).",
        "ta": "அங்கக மேலாண்மை மண் நுண்ணுயிர் செயல்பாட்டையும் உயிர்த்திரளையும் நம்பகமாக அதிகரிக்கிறது. "
              "நுண்ணுயிர் பன்முகத்தன்மையில் அதன் விளைவு மெட்டா-பகுப்பாய்வால் நிறுவப்படவில்லை (ஆய்வு S013 காண்க)."},
    STANDING_LIMITS[3]: {
        "kn": "ಇಲ್ಲಿ ಯಾವುದೇ ಪ್ರಮಾಣ ಲೆಕ್ಕಹಾಕಲಾಗುವುದಿಲ್ಲ. ನಿಮ್ಮ ಮಣ್ಣು ಆರೋಗ್ಯ ಕಾರ್ಡ್, ಉತ್ಪನ್ನದ ಲೇಬಲ್ ಅಥವಾ UAS / ಕೆವಿಕೆ ಬೇಸಾಯ ಕ್ರಮಗಳನ್ನು ಬಳಸಿ.",
        "ta": "இங்கு எந்த அளவும் கணக்கிடப்படுவதில்லை. உங்கள் மண் ஆரோக்கிய அட்டை, பொருளின் லேபிள் அல்லது UAS / கே.வி.கே. சாகுபடிப் பரிந்துரைகளைப் பயன்படுத்தவும்."},
    ORGANIC_YIELD_NOTE: {
        "kn": "ಪ್ರಕಟಿತ ಮೆಟಾ-ವಿಶ್ಲೇಷಣೆಗಳ ಪ್ರಕಾರ ಸಾವಯವ ಇಳುವರಿ ಸರಾಸರಿಯಾಗಿ ಸಾಂಪ್ರದಾಯಿಕಕ್ಕಿಂತ ಸುಮಾರು 20% ಕಡಿಮೆ. "
              "ಇದು ಜಾಗತಿಕ ಸರಾಸರಿ; ನಿಮ್ಮ ಹೊಲಕ್ಕೆ ಅನ್ವಯಿಸದಿರಬಹುದು.",
        "ta": "வெளியிடப்பட்ட மெட்டா-பகுப்பாய்வுகளின்படி அங்கக மகசூல் வழக்கமான முறையை விடச் சராசரியாகச் சுமார் 20% குறைவு. "
              "இது உலகச் சராசரி; உங்கள் வயலுக்குப் பொருந்தாமலும் இருக்கலாம்."},
}

# Phrases `_applicability` and `_limitations` assemble from.
_PHRASES: dict[str, dict[str, str]] = {
    "no_study": {
        "en": "No curated study. Treat as standard practice to confirm with your soil lab or KVK.",
        "kn": "ಸಂಗ್ರಹಿಸಿದ ಅಧ್ಯಯನ ಇಲ್ಲ. ಪ್ರಮಾಣಿತ ಪದ್ಧತಿಯೆಂದು ಪರಿಗಣಿಸಿ, ನಿಮ್ಮ ಮಣ್ಣು ಪರೀಕ್ಷಾ ಪ್ರಯೋಗಾಲಯ ಅಥವಾ ಕೆವಿಕೆ ಯೊಂದಿಗೆ ದೃಢಪಡಿಸಿ.",
        "ta": "தொகுக்கப்பட்ட ஆய்வு இல்லை. வழக்கமான நடைமுறையாகக் கருதி, உங்கள் மண் பரிசோதனை ஆய்வகம் அல்லது கே.வி.கே.-யிடம் உறுதிப்படுத்தவும்."},
    "ka_yes": {"en": "Includes evidence from Karnataka.",
               "kn": "ಕರ್ನಾಟಕದ ಪುರಾವೆಯನ್ನು ಒಳಗೊಂಡಿದೆ.",
               "ta": "கர்நாடகச் சான்றுகளை உள்ளடக்கியது."},
    "ka_no": {"en": "No Karnataka study curated yet.",
              "kn": "ಕರ್ನಾಟಕದ ಅಧ್ಯಯನ ಇನ್ನೂ ಸಂಗ್ರಹಿಸಿಲ್ಲ.",
              "ta": "கர்நாடக ஆய்வு இன்னும் தொகுக்கப்படவில்லை."},
    "crop": {"en": "Includes a study on your crop.",
             "kn": "ನಿಮ್ಮ ಬೆಳೆಯ ಮೇಲಿನ ಅಧ್ಯಯನ ಒಳಗೊಂಡಿದೆ.",
             "ta": "உங்கள் பயிர் குறித்த ஆய்வை உள்ளடக்கியது."},
    "local": {"en": "Requires local validation before scaling up.",
              "kn": "ವಿಸ್ತರಿಸುವ ಮೊದಲು ಸ್ಥಳೀಯ ದೃಢೀಕರಣ ಅಗತ್ಯ.",
              "ta": "விரிவுபடுத்துவதற்கு முன் உள்ளூர் சரிபார்ப்பு தேவை."},
    "unverified": {"en": "{sid}: bibliographic details pending verification.",
                   "kn": "{sid}: ಗ್ರಂಥಸೂಚಿ ವಿವರಗಳ ಪರಿಶೀಲನೆ ಬಾಕಿ ಇದೆ.",
                   "ta": "{sid}: நூல்விவரங்கள் இன்னும் சரிபார்க்கப்படவில்லை."},
}


def generated_text(english: str, lang: str = "en") -> str:
    """Translate one engine-generated English sentence; unknown text stays English."""
    return _lang.pick({"en": english, **_GENERATED_I18N.get(english, {})}, lang)


@dataclass
class Recommendation:
    practice_id: str
    name_en: str
    name_kn: str
    category: str
    priority: int
    conditions: list[str]
    rationales_en: list[str]
    rationales_kn: list[str]
    summary_en: str
    summary_kn: str
    guidance_en: str
    guidance_kn: str
    cautions_en: str
    evidence: list[dict] = field(default_factory=list)
    best_grade: str | None = None
    applicability: str = ""
    limitations: list[str] = field(default_factory=list)
    #: {field_base: {language_code: text}} for every language the practice row
    #: carries. Populated by `recommend`. Prefer `text()` over `name_en` /
    #: `name_kn`, which remain only so existing callers keep working (D-29).
    texts: dict[str, dict[str, str]] = field(default_factory=dict)
    #: One {language_code: text} per rule that matched, in rule order (D-35).
    rationale_texts: list[dict[str, str]] = field(default_factory=list)
    #: Keys into _PHRASES; `applicability` is these joined in English.
    applicability_keys: list[str] = field(default_factory=list)
    #: ("caution", "") | ("context", text) | ("unverified", study_id)
    limitation_parts: list[tuple[str, str]] = field(default_factory=list)

    def why(self, lang: str = "en") -> str:
        """The matched rules' rationales in `lang`, de-duplicated, as one paragraph."""
        return " ".join(dict.fromkeys(_lang.pick(r, lang) for r in self.rationale_texts))

    def applicability_for(self, lang: str = "en") -> str:
        return " ".join(_lang.pick(_PHRASES[k], lang) for k in self.applicability_keys)

    def limitations_for(self, lang: str = "en") -> list[str]:
        """Limitations in `lang`. Study context is curated from English-language
        papers and stays English; the caution and the verification flag translate."""
        out = []
        for kind, payload in self.limitation_parts:
            if kind == "caution":
                out.append(self.text("cautions", lang) or self.cautions_en)
            elif kind == "unverified":
                out.append(_lang.pick(_PHRASES["unverified"], lang).format(sid=payload))
            else:
                out.append(payload)
        return out

    def text(self, base: str, lang: str = "en") -> str:
        """One field of this recommendation in `lang`, falling back to English."""
        return _lang.pick(self.texts.get(base), lang)

    def evidence_label_for(self, lang: str = "en") -> str:
        return _lang.pick(GRADE_LABEL[self.best_grade], lang)

    def priority_label_for(self, lang: str = "en") -> str:
        return _lang.pick(PRIORITY_LABEL[self.priority], lang)

    @property
    def evidence_label(self):
        """Raw {code: text} mapping. Do NOT index positionally — call
        `evidence_label_for(lang)`. Kept only for callers that pass it to
        `lang.pick` themselves."""
        return GRADE_LABEL[self.best_grade]

    @property
    def priority_label(self):
        """Raw {code: text} mapping. Do NOT index positionally — call
        `priority_label_for(lang)`."""
        return PRIORITY_LABEL[self.priority]


@dataclass
class EngineResult:
    recommendations: list[Recommendation]
    notes: list[tuple[str, str, str]]          # (condition, en, kn)
    unaddressed: list[str]                     # conditions no rule covers
    standing_limits: list[str]
    #: Conditions a rule *does* cover, but only through practices the farmer's
    #: declared constraint excludes. Each entry is
    #: {"condition", "excluded", "remaining"}. An empty "remaining" means the
    #: limitation is not addressed at all within the constraint — which the plan
    #: must say out loud rather than drop (D-26).
    constrained: list[dict] = field(default_factory=list)
    system: str = "conventional"
    engine_version: str = ENGINE_VERSION

    def standing_limits_for(self, lang: str = "en") -> list[str]:
        return [generated_text(s, lang) for s in self.standing_limits]


class KnowledgeBase:
    """In-memory snapshot of the knowledge tables (cheap: a few hundred rows)."""

    def __init__(self, con):
        self.practices = db.table(con, "farming_practices").set_index("practice_id")
        self.rules = db.table(con, "practice_conditions")
        self.crops = db.table(con, "crops").set_index("crop_id")
        self.studies = db.table(con, "research_studies").set_index("study_id")
        self.results = db.table(con, "study_results")
        self.ranges = db.table(con, "reference_ranges")
        self.microbes = db.table(con, "microbes")
        self.functions = db.table(con, "microbial_functions")
        self.datasets = db.table(con, "sequencing_datasets")


def _compatible(applies_to: str, crop: pd.Series | None) -> bool:
    """Crop-type filter. Without a crop, only crop-agnostic practices are shown."""
    if applies_to in ("all", None):
        return True
    if crop is None:
        return False
    legume = str(crop["is_legume"]) == "1"
    if applies_to == "legume":
        return legume
    if applies_to == "non_legume":
        return not legume
    return True


def evidence_for(kb: KnowledgeBase, practice_id: str, crop_id: str | None = None) -> list[dict]:
    rows = kb.results[kb.results.practice_id == practice_id]
    ev = []
    for _, r in rows.iterrows():
        s = kb.studies.loc[r.study_id]
        crops = str(s.get("crops") or "")
        ev.append({
            "result_id": r.result_id, "study_id": r.study_id, "title": s.title,
            "citation": s.citation, "year": s.year, "journal": s.journal, "doi": s.doi,
            "pmid": s.pmid, "accession": s.accession, "url": s.url, "location": s.location,
            "in_karnataka": str(s.in_karnataka) == "1", "design": s.design,
            "grade": s.evidence_grade, "verified": str(s.metadata_verified) == "1",
            "crop_match": bool(crop_id) and crop_id in crops.split(";"),
            "treatment": r.treatment, "comparison": r.comparison, "outcome": r.outcome,
            "direction": r.direction, "scope": r.evidence_scope, "microbial_evidence": r.microbial_evidence,
            "finding": r.finding, "context": r.context,
        })
    ev.sort(key=lambda e: (e["scope"] != "direct", GRADE_RANK.get(e["grade"], 9),
                           not e["crop_match"], not e["in_karnataka"]))
    return ev


def _excluded_practices(kb: KnowledgeBase, system: str) -> set[str]:
    """Practices unavailable under the farmer's declared constraint (D-24).

    Only the organic / natural farming system excludes anything. Lime, gypsum
    and the other mineral amendments are permitted under most organic standards
    and are marked requires_synthetic = 0, so they survive the filter (D-07).
    """
    if system != ORGANIC or "requires_synthetic" not in kb.practices.columns:
        return set()
    flags = kb.practices["requires_synthetic"].astype(str)
    return set(kb.practices.index[flags.isin(("1", "1.0", "True", "true"))])


def recommend(kb: KnowledgeBase, conditions: list[str], crop_id: str | None = None,
              system: str = "conventional") -> EngineResult:
    system = system if system in FARMING_SYSTEMS else "conventional"
    crop = kb.crops.loc[crop_id] if crop_id in kb.crops.index else None
    hits = kb.rules[kb.rules.condition.isin(conditions)]
    excluded = _excluded_practices(kb, system)

    # Recorded before filtering, so a condition that loses its only option can be
    # reported rather than silently vanishing from the plan (D-26).
    offered: dict[str, list[str]] = {}
    for _, rule in hits.iterrows():
        offered.setdefault(rule.condition, []).append(rule.practice_id)

    grouped: dict[str, Recommendation] = {}
    for _, rule in hits.sort_values("priority").iterrows():
        pid = rule.practice_id
        p = kb.practices.loc[pid]
        if pid in excluded:
            continue
        if not _compatible(p.applies_to, crop):
            continue
        rec = grouped.get(pid)
        if rec is None:
            rec = grouped[pid] = Recommendation(
                practice_id=pid, name_en=p.name_en, name_kn=p.name_kn, category=p.category,
                priority=int(rule.priority), conditions=[], rationales_en=[], rationales_kn=[],
                summary_en=p.summary_en, summary_kn=p.summary_kn, guidance_en=p.guidance_en,
                guidance_kn=p.guidance_kn, cautions_en=p.cautions_en,
                texts=_lang.texts_for(p, ("name", "summary", "mechanism", "guidance", "cautions")),
            )
        rec.priority = min(rec.priority, int(rule.priority))
        rec.conditions.append(rule.condition)
        rec.rationales_en.append(rule.rationale_en)
        rec.rationales_kn.append(rule.rationale_kn)
        rec.rationale_texts.append(_lang.texts_for(rule, ("rationale",))["rationale"])

    for rec in grouped.values():
        rec.evidence = evidence_for(kb, rec.practice_id, crop_id)
        direct = [e["grade"] for e in rec.evidence if e["grade"] in GRADE_RANK and e["scope"] == "direct"]
        if direct:
            rec.best_grade = min(direct, key=GRADE_RANK.get)
        elif rec.evidence:
            rec.best_grade = "I"          # only indirect evidence: never shown as strong
        else:
            rec.best_grade = None
        rec.applicability_keys = _applicability_keys(rec.evidence)
        rec.applicability = rec.applicability_for("en")
        rec.limitation_parts = _limitation_parts(rec)
        rec.limitations = rec.limitations_for("en")

    recs = sorted(grouped.values(), key=lambda r: (
        r.priority, GRADE_RANK.get(r.best_grade, 9), -len(r.conditions), r.name_en))

    covered = {c for r in recs for c in r.conditions}
    # CONDITION_NOTES entries may be legacy (en, kn) tuples or {code: text}
    # dicts; splatting a dict would yield its keys. Build the tuple explicitly
    # and keep the (code, en, kn) shape existing callers expect.
    notes = [(c, _lang.pick(CONDITION_NOTES[c], "en"), _lang.pick(CONDITION_NOTES[c], "kn"))
             for c in conditions if c in CONDITION_NOTES]
    unaddressed = [c for c in conditions if c not in covered and c not in CONDITION_NOTES]

    # D-26. A condition is reported only when the exclusion leaves a real gap:
    #   * "remaining" lists practices that are actually in this farmer's plan,
    #     so crop-filtered ones (Rhizobium for paddy) are not offered as options;
    #   * a condition is skipped when a strong primary option survives (grade A
    #     or B at priority 1) — losing INM does not leave nitrogen unaddressed,
    #     and a warning box that cries wolf teaches farmers to ignore it.
    constrained = []
    for cond in conditions:
        blocked = [pid for pid in offered.get(cond, []) if pid in excluded]
        if not blocked:
            continue
        remaining = [pid for pid in dict.fromkeys(offered[cond]) if pid in grouped]
        strong = [pid for pid in remaining
                  if grouped[pid].priority == 1 and grouped[pid].best_grade in ("A", "B")]
        if strong:
            continue
        constrained.append({"condition": cond, "excluded": blocked, "remaining": remaining})

    limits = list(STANDING_LIMITS)
    if system == ORGANIC:
        limits.append(ORGANIC_YIELD_NOTE)

    return EngineResult(recs, notes, unaddressed, limits, constrained, system)


def _applicability_keys(evidence: list[dict]) -> list[str]:
    if not evidence:
        return ["no_study"]
    keys = ["ka_yes" if any(e["in_karnataka"] for e in evidence) else "ka_no"]
    if any(e["crop_match"] for e in evidence):
        keys.append("crop")
    keys.append("local")
    return keys


def _applicability(evidence: list[dict]) -> str:
    """English applicability text (kept for callers outside the engine)."""
    return " ".join(_PHRASES[k]["en"] for k in _applicability_keys(evidence))


def _limitation_parts(rec: Recommendation) -> list[tuple[str, str]]:
    parts: list[tuple[str, str]] = [("caution", "")] if rec.cautions_en else []
    seen = set()
    for e in rec.evidence:
        ctx = f"{e['study_id']}: {e['context']}"
        if e["context"] and ctx not in seen:
            seen.add(ctx)
            parts.append(("context", ctx))
        if not e["verified"]:
            parts.append(("unverified", e["study_id"]))
    return parts


def _limitations(rec: Recommendation) -> list[str]:
    """English limitations (kept for callers outside the engine)."""
    rec.limitation_parts = _limitation_parts(rec)
    return rec.limitations_for("en")


def condition_note(code: str, lang: str = "en") -> str:
    """The advisory note for a condition, in `lang`. Empty if there is none."""
    return _lang.pick(CONDITION_NOTES.get(code), lang)


def practice_name(kb: KnowledgeBase, practice_id: str, lang: str = "en") -> str:
    """Display name of a practice, in `lang`, falling back to English then the id."""
    try:
        return _lang.field(kb.practices.loc[practice_id], "name", lang) or practice_id
    except (KeyError, IndexError):
        return practice_id


def condition_label(code: str, lang: str = "en") -> str:
    return _lang.pick(CONDITION_LABELS.get(code, (code, code)), lang)
