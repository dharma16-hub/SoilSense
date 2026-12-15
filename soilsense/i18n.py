"""Module E: interface strings.

Kannada strings are a first draft and MUST be reviewed by a native-speaking
agronomist before field use (tracked in DECISIONS.md, D-14).
"""

from . import lang as _lang

STRINGS = {
    "app_title": ("SoilSense Bio", "ಸಾಯಿಲ್‌ಸೆನ್ಸ್ ಬಯೋ"),
    "tagline": ("Soil biological intelligence for Karnataka farmers",
                "ಕರ್ನಾಟಕದ ರೈತರಿಗಾಗಿ ಮಣ್ಣಿನ ಜೈವಿಕ ಮಾಹಿತಿ"),
    "language": ("Language", "ಭಾಷೆ"),
    "nav_home": ("Home", "ಮುಖಪುಟ"),
    "nav_soil": ("My soil", "ನನ್ನ ಮಣ್ಣು"),
    "nav_microbes": ("Microbial research", "ಸೂಕ್ಷ್ಮಜೀವಿ ಸಂಶೋಧನೆ"),
    "nav_practices": ("Organic practices", "ಸಾವಯವ ಪದ್ಧತಿಗಳು"),
    "nav_plan": ("Soil improvement plan", "ಮಣ್ಣು ಸುಧಾರಣಾ ಯೋಜನೆ"),
    "nav_data": ("Data & methods", "ದತ್ತಾಂಶ ಮತ್ತು ವಿಧಾನ"),
    "home_intro": (
        "Enter your soil test results to see what your soil needs, which biological and organic "
        "practices may help, and the research behind each suggestion. Free to use. No name or phone "
        "number is collected.",
        "ನಿಮ್ಮ ಮಣ್ಣು ಪರೀಕ್ಷಾ ಫಲಿತಾಂಶ ನಮೂದಿಸಿ: ಮಣ್ಣಿಗೆ ಏನು ಬೇಕು, ಯಾವ ಜೈವಿಕ ಮತ್ತು ಸಾವಯವ ಪದ್ಧತಿಗಳು "
        "ಸಹಾಯ ಮಾಡಬಹುದು, ಮತ್ತು ಪ್ರತಿ ಸಲಹೆಯ ಹಿಂದಿನ ಸಂಶೋಧನೆ ನೋಡಿ. ಉಚಿತ. ಹೆಸರು ಅಥವಾ ಫೋನ್ ಸಂಖ್ಯೆ ಕೇಳುವುದಿಲ್ಲ."),
    "honesty_box": (
        "What SoilSense can and cannot tell you: your soil test measures chemistry (pH, nutrients, "
        "organic carbon). It does not measure microbes. The microbial research shown here comes from "
        "published studies on other farms — it is not a reading of your soil.",
        "ಸಾಯಿಲ್‌ಸೆನ್ಸ್ ಏನು ಹೇಳಬಲ್ಲದು, ಏನು ಹೇಳಲಾರದು: ನಿಮ್ಮ ಮಣ್ಣು ಪರೀಕ್ಷೆ ರಾಸಾಯನಿಕ ಗುಣಗಳನ್ನು ಅಳೆಯುತ್ತದೆ. "
        "ಸೂಕ್ಷ್ಮಜೀವಿಗಳನ್ನು ಅಳೆಯುವುದಿಲ್ಲ. ಇಲ್ಲಿ ತೋರಿಸುವ ಸೂಕ್ಷ್ಮಜೀವಿ ಸಂಶೋಧನೆ ಇತರ ಹೊಲಗಳ ಪ್ರಕಟಿತ ಅಧ್ಯಯನಗಳಿಂದ "
        "ಬಂದಿದೆ — ಇದು ನಿಮ್ಮ ಮಣ್ಣಿನ ಓದು ಅಲ್ಲ."),
    "start": ("Start with my soil test", "ನನ್ನ ಮಣ್ಣು ಪರೀಕ್ಷೆಯಿಂದ ಪ್ರಾರಂಭಿಸಿ"),
    "profile": ("Your farming profile", "ನಿಮ್ಮ ಕೃಷಿ ವಿವರ"),
    "district": ("District", "ಜಿಲ್ಲೆ"),
    "crop": ("Crop", "ಬೆಳೆ"),
    "farming_system": ("Farming system", "ಕೃಷಿ ಪದ್ಧತಿ"),
    "fs_conventional": ("Conventional", "ಸಾಂಪ್ರದಾಯಿಕ (ರಾಸಾಯನಿಕ)"),
    "fs_transition": ("In transition to organic", "ಸಾವಯವಕ್ಕೆ ಬದಲಾಗುತ್ತಿದೆ"),
    "fs_organic": ("Organic / natural farming", "ಸಾವಯವ / ನೈಸರ್ಗಿಕ ಕೃಷಿ"),
    "soil_values": ("Soil test values", "ಮಣ್ಣು ಪರೀಕ್ಷಾ ಮೌಲ್ಯಗಳು"),
    "soil_help": ("Copy the numbers from your Soil Health Card. Leave a box empty if it was not tested.",
                  "ನಿಮ್ಮ ಮಣ್ಣು ಆರೋಗ್ಯ ಕಾರ್ಡ್‌ನಿಂದ ಸಂಖ್ಯೆಗಳನ್ನು ನಕಲಿಸಿ. ಪರೀಕ್ಷಿಸದಿದ್ದರೆ ಖಾಲಿ ಬಿಡಿ."),
    "major": ("Major nutrients and soil reaction", "ಪ್ರಮುಖ ಪೋಷಕಾಂಶಗಳು ಮತ್ತು ರಸಸಾರ"),
    "micro": ("Secondary and micronutrients (optional)", "ದ್ವಿತೀಯ ಮತ್ತು ಸೂಕ್ಷ್ಮ ಪೋಷಕಾಂಶಗಳು (ಐಚ್ಛಿಕ)"),
    "analyse": ("Analyse my soil", "ನನ್ನ ಮಣ್ಣು ವಿಶ್ಲೇಷಿಸಿ"),
    "load_example": ("Load illustrative example", "ಉದಾಹರಣೆ ಮೌಲ್ಯ ತುಂಬಿಸಿ"),
    "example_warning": ("Illustrative example values — not a real farmer's soil.",
                        "ಉದಾಹರಣೆ ಮೌಲ್ಯಗಳು — ನಿಜವಾದ ರೈತರ ಮಣ್ಣಲ್ಲ."),
    "report_title": ("My soil report", "ನನ್ನ ಮಣ್ಣು ವರದಿ"),
    "status": ("Status", "ಸ್ಥಿತಿ"),
    "value": ("Value", "ಮೌಲ್ಯ"),
    "parameter": ("Parameter", "ಅಂಶ"),
    "limitations_found": ("Soil limitations found", "ಕಂಡುಬಂದ ಮಣ್ಣಿನ ಕೊರತೆಗಳು"),
    "no_limitations": ("No limitations found in the values entered.",
                       "ನಮೂದಿಸಿದ ಮೌಲ್ಯಗಳಲ್ಲಿ ಕೊರತೆ ಕಂಡುಬಂದಿಲ್ಲ."),
    "compare_district": ("Compared with soils in your district", "ನಿಮ್ಮ ಜಿಲ್ಲೆಯ ಮಣ್ಣುಗಳೊಂದಿಗೆ ಹೋಲಿಕೆ"),
    "no_reference_data": ("District comparison appears once the WELL Labs dataset is imported "
                          "(see Data & methods).",
                          "WELL Labs ದತ್ತಾಂಶ ಸೇರಿಸಿದ ನಂತರ ಜಿಲ್ಲಾ ಹೋಲಿಕೆ ಕಾಣಿಸುತ್ತದೆ."),
    "enter_first": ("Enter your soil values on the 'My soil' page first.",
                    "ಮೊದಲು 'ನನ್ನ ಮಣ್ಣು' ಪುಟದಲ್ಲಿ ಮೌಲ್ಯ ನಮೂದಿಸಿ."),
    "plan_intro": ("Practices matched to your soil limitations and crop, ranked by how directly they "
                   "address the problem and how strong the evidence is.",
                   "ನಿಮ್ಮ ಮಣ್ಣಿನ ಕೊರತೆ ಮತ್ತು ಬೆಳೆಗೆ ಹೊಂದುವ ಪದ್ಧತಿಗಳು, ಸಮಸ್ಯೆಗೆ ನೇರತೆ ಮತ್ತು ಪುರಾವೆಯ ಬಲದ ಆಧಾರದಲ್ಲಿ."),
    "why": ("Why this is suggested", "ಏಕೆ ಸೂಚಿಸಲಾಗಿದೆ"),
    "how": ("How to use it", "ಹೇಗೆ ಬಳಸುವುದು"),
    "evidence": ("Evidence", "ಪುರಾವೆ"),
    "evidence_strength": ("Evidence strength", "ಪುರಾವೆಯ ಬಲ"),
    "limitations": ("Limitations", "ಮಿತಿಗಳು"),
    "applicability": ("Applicability", "ಅನ್ವಯತೆ"),
    "addresses": ("Addresses", "ಪರಿಹರಿಸುವುದು"),
    "details_english": ("Scientific details are kept in English to preserve the original record.",
                        "ಮೂಲ ದಾಖಲೆ ಉಳಿಸಲು ವೈಜ್ಞಾನಿಕ ವಿವರಗಳು ಇಂಗ್ಲಿಷ್‌ನಲ್ಲಿವೆ."),
    "unaddressed": ("No practice in the knowledgebase covers these yet — ask your KVK:",
                    "ಇವುಗಳಿಗೆ ಇನ್ನೂ ಪದ್ಧತಿ ಸೇರಿಸಿಲ್ಲ — ಕೆವಿಕೆ ಕೇಳಿ:"),
    "download_pdf": ("Download report (PDF, English)", "ವರದಿ ಡೌನ್‌ಲೋಡ್ (PDF, ಇಂಗ್ಲಿಷ್)"),
    "download_html": ("Download report (HTML, English + Kannada)", "ವರದಿ ಡೌನ್‌ಲೋಡ್ (HTML, ಕನ್ನಡ + ಇಂಗ್ಲಿಷ್)"),
    "standing_limits": ("Please keep in mind", "ದಯವಿಟ್ಟು ಗಮನಿಸಿ"),
    "consult": ("Before changing fertilizer use, discuss this plan with your Krishi Vigyan Kendra (KVK) "
                "or Raitha Samparka Kendra.",
                "ಗೊಬ್ಬರ ಬಳಕೆ ಬದಲಿಸುವ ಮೊದಲು ಈ ಯೋಜನೆಯನ್ನು ಕೃಷಿ ವಿಜ್ಞಾನ ಕೇಂದ್ರ (ಕೆವಿಕೆ) ಅಥವಾ ರೈತ ಸಂಪರ್ಕ "
                "ಕೇಂದ್ರದೊಂದಿಗೆ ಚರ್ಚಿಸಿ."),
    "practices_intro": ("A structured library of organic and biological practices with mechanism, "
                        "guidance, cautions and linked studies.",
                        "ಸಾವಯವ ಮತ್ತು ಜೈವಿಕ ಪದ್ಧತಿಗಳ ಗ್ರಂಥಾಲಯ: ಕಾರ್ಯವಿಧಾನ, ಮಾರ್ಗದರ್ಶನ, ಎಚ್ಚರಿಕೆ ಮತ್ತು ಅಧ್ಯಯನಗಳು."),
    "microbes_intro": ("Published microbiome research: which microbes do what, and what studies found "
                       "when farms changed practices. This is research context, not your soil.",
                       "ಪ್ರಕಟಿತ ಸೂಕ್ಷ್ಮಜೀವಿ ಸಂಶೋಧನೆ: ಯಾವ ಸೂಕ್ಷ್ಮಜೀವಿ ಏನು ಮಾಡುತ್ತದೆ. ಇದು ಸಂಶೋಧನಾ ಹಿನ್ನೆಲೆ, "
                       "ನಿಮ್ಮ ಮಣ್ಣಲ್ಲ."),
    "functional_groups": ("Microbial functional groups", "ಸೂಕ್ಷ್ಮಜೀವಿ ಕಾರ್ಯ ಗುಂಪುಗಳು"),
    "studies": ("Microbiome studies", "ಸೂಕ್ಷ್ಮಜೀವಿ ಅಧ್ಯಯನಗಳು"),
    "our_analysis": ("Our re-analysis of public sequencing data", "ಸಾರ್ವಜನಿಕ ಅನುಕ್ರಮ ದತ್ತಾಂಶದ ನಮ್ಮ ಮರುವಿಶ್ಲೇಷಣೆ"),
    "no_analysis": ("No processed sequencing results yet. Run the pipeline in bioinformatics/ to "
                    "populate this section.",
                    "ಇನ್ನೂ ಸಂಸ್ಕರಿಸಿದ ಫಲಿತಾಂಶ ಇಲ್ಲ. bioinformatics/ ಪೈಪ್‌ಲೈನ್ ಚಲಾಯಿಸಿ."),
    # English-only for now. `lang.pick` falls back to English for any language
    # these lack, so Kannada and Tamil can be filled in later without a code
    # change (D-29). Written as dicts rather than tuples deliberately.
    "constrained_heading": {
        "en": "Limitations your farming system cannot fully address"},
    "constrained_none": {
        "en": "Not addressed by the practices available to you. Discuss this with your "
              "KVK before the season — leaving it uncorrected has a cost."},
    "constrained_partial": {
        "en": "Only partly addressed within your system. Available option:"},
    "constrained_excluded": {
        "en": "Excluded because you farm without synthetic inputs:"},
    "illustrative": ("Illustrative", "ಉದಾಹರಣೆ"),
    "saved": ("Saved anonymously.", "ಅನಾಮಧೇಯವಾಗಿ ಉಳಿಸಲಾಗಿದೆ."),
}


# ---------------------------------------------------------------------------
# Tamil — FIRST DRAFT, NOT REVIEWED.
#
# Interface text only. Practice guidance, summaries and cautions live in the
# seed CSVs and are deliberately NOT translated here: those tell a farmer what
# to do to their land, and must wait for a Tamil-reading agronomist (D-32).
#
# Kept as one block so a reviewer can read and correct it in a single pass
# rather than hunting through the table above.
# ---------------------------------------------------------------------------
TAMIL = {
    "app_title": "சாயில்சென்ஸ் பயோ",
    "tagline": "விவசாயிகளுக்கான மண் உயிரியல் தகவல்",
    "language": "மொழி",
    "nav_home": "முகப்பு",
    "nav_soil": "என் மண்",
    "nav_microbes": "நுண்ணுயிர் ஆராய்ச்சி",
    "nav_practices": "இயற்கை முறைகள்",
    "nav_plan": "மண் மேம்பாட்டுத் திட்டம்",
    "nav_data": "தரவு மற்றும் முறைகள்",
    "home_intro": "உங்கள் மண் பரிசோதனை முடிவுகளை உள்ளிடுங்கள்: உங்கள் மண்ணுக்கு என்ன தேவை, "
                  "எந்த உயிரியல் மற்றும் இயற்கை முறைகள் உதவக்கூடும், ஒவ்வொரு பரிந்துரைக்கும் "
                  "பின்னால் உள்ள ஆராய்ச்சி என்ன என்பதைக் காணலாம். இலவசம். பெயர் அல்லது "
                  "தொலைபேசி எண் கேட்கப்படுவதில்லை.",
    "honesty_box": "சாயில்சென்ஸ் என்ன சொல்ல முடியும், என்ன சொல்ல முடியாது: உங்கள் மண் பரிசோதனை "
                   "வேதியியல் பண்புகளை அளக்கிறது. நுண்ணுயிர்களை அளப்பதில்லை. இங்கே காட்டப்படும் "
                   "நுண்ணுயிர் ஆராய்ச்சி மற்ற பண்ணைகளில் செய்யப்பட்ட வெளியிடப்பட்ட "
                   "ஆய்வுகளிலிருந்து வந்தது — இது உங்கள் மண்ணின் அளவீடு அல்ல.",
    "start": "என் மண் பரிசோதனையுடன் தொடங்கு",
    "profile": "உங்கள் விவசாய விவரம்",
    "district": "மாவட்டம்",
    "crop": "பயிர்",
    "farming_system": "விவசாய முறை",
    "fs_conventional": "வழக்கமான (இரசாயனம்)",
    "fs_transition": "இயற்கை முறைக்கு மாறுகிறது",
    "fs_organic": "இயற்கை / கரிம விவசாயம்",
    "soil_values": "மண் பரிசோதனை மதிப்புகள்",
    "soil_help": "உங்கள் மண் ஆரோக்கிய அட்டையிலிருந்து எண்களை நகலெடுங்கள். "
                 "பரிசோதிக்கப்படாவிட்டால் காலியாக விடுங்கள்.",
    "major": "முக்கிய ஊட்டச்சத்துகள் மற்றும் மண் வினைத்திறன்",
    "micro": "இரண்டாம் நிலை மற்றும் நுண் ஊட்டச்சத்துகள் (விருப்பத்தேர்வு)",
    "analyse": "என் மண்ணை பகுப்பாய்வு செய்",
    "load_example": "எடுத்துக்காட்டு மதிப்புகளை நிரப்பு",
    "example_warning": "எடுத்துக்காட்டு மதிப்புகள் — உண்மையான விவசாயியின் மண் அல்ல.",
    "report_title": "என் மண் அறிக்கை",
    "status": "நிலை",
    "value": "மதிப்பு",
    "parameter": "அளவுரு",
    "limitations_found": "கண்டறியப்பட்ட மண் குறைபாடுகள்",
    "no_limitations": "உள்ளிட்ட மதிப்புகளில் குறைபாடு எதுவும் கண்டறியப்படவில்லை.",
    "compare_district": "உங்கள் மாவட்ட மண்களுடன் ஒப்பீடு",
    "no_reference_data": "மாவட்டத் தரவு சேர்க்கப்பட்ட பிறகு ஒப்பீடு தோன்றும் "
                         "(தரவு மற்றும் முறைகள் பக்கத்தைப் பார்க்கவும்).",
    "enter_first": "முதலில் 'என் மண்' பக்கத்தில் மதிப்புகளை உள்ளிடுங்கள்.",
    "plan_intro": "உங்கள் மண் குறைபாடுகள் மற்றும் பயிருக்கு ஏற்ப பரிந்துரைக்கப்பட்ட முறைகள், "
                  "அவை பிரச்சினையை எவ்வளவு நேரடியாக அணுகுகின்றன மற்றும் சான்று எவ்வளவு "
                  "வலிமையானது என்பதன் அடிப்படையில் வரிசைப்படுத்தப்பட்டுள்ளன.",
    "why": "ஏன் இது பரிந்துரைக்கப்படுகிறது",
    "how": "எப்படிப் பயன்படுத்துவது",
    "evidence": "சான்று",
    "evidence_strength": "சான்றின் வலிமை",
    "limitations": "வரம்புகள்",
    "applicability": "பொருந்தும் தன்மை",
    "addresses": "இது அணுகும் குறைபாடுகள்",
    "details_english": "விரிவான ஆய்வுத் தகவல்கள் ஆங்கிலத்தில் உள்ளன.",
    "unaddressed": "அறிவுத்தளத்தில் இன்னும் சேர்க்கப்படாத குறைபாடுகள் (உங்கள் கே.வி.கே.-வைக் கேளுங்கள்):",
    "download_pdf": "PDF பதிவிறக்கு",
    "download_html": "அறிக்கையைப் பதிவிறக்கு",
    "standing_limits": "தயவுசெய்து கவனியுங்கள்",
    "consult": "இது தொழில்முறை வேளாண் ஆலோசனைக்கு மாற்றல்ல. செயல்படுத்தும் முன் உங்கள் "
               "கே.வி.கே. அல்லது வேளாண் அதிகாரியை அணுகவும்.",
    "practices_intro": "ஒவ்வொரு முறையும் அதன் செயல்பாடு, வழிகாட்டுதல், எச்சரிக்கைகள் மற்றும் "
                       "அதை ஆதரிக்கும் ஆய்வுகளுடன் காட்டப்படுகிறது.",
    "microbes_intro": "வெளியிடப்பட்ட ஆய்வுகளிலிருந்து நுண்ணுயிர் தகவல்கள். "
                      "இது உங்கள் மண்ணின் அளவீடு அல்ல.",
    "functional_groups": "செயல்பாட்டுக் குழுக்கள்",
    "studies": "ஆய்வுகள்",
    "our_analysis": "எங்கள் மறுபகுப்பாய்வு",
    "no_analysis": "இன்னும் எந்த வரிசைமுறைத் தரவும் பகுப்பாய்வு செய்யப்படவில்லை.",
    "illustrative": "எடுத்துக்காட்டு",
    "saved": "அநாமதேயமாக சேமிக்கப்பட்டது.",
}

# Merge Tamil in, promoting the legacy (en, kn) tuples to dicts as we go.
for _key, _ta in TAMIL.items():
    _cur = STRINGS.get(_key)
    if isinstance(_cur, tuple):
        STRINGS[_key] = {"en": _cur[0], "kn": _cur[1], "ta": _ta}
    elif isinstance(_cur, dict):
        _cur["ta"] = _ta


def t(key: str, lang: str = "en") -> str:
    """Look up an interface string.

    Entries may be the legacy ``(en, kn)`` tuple or a ``{code: text}`` dict;
    `lang.pick` reads both and falls back to English, so a language can be
    added to STRINGS entry by entry rather than all at once (D-29).
    """
    return _lang.pick(STRINGS.get(key, (key, key)), lang)

STRINGS["constrained_heading"]["kn"] = "ನಿಮ್ಮ ಕೃಷಿ ಪದ್ಧತಿಯಿಂದ ಪೂರ್ಣವಾಗಿ ಪರಿಹರಿಸಲಾಗದ ಕೊರತೆಗಳು"
STRINGS["constrained_heading"]["ta"] = "உங்கள் விவசாய முறையால் முழுமையாகத் தீர்க்க முடியாத குறைபாடுகள்"
STRINGS["constrained_none"]["kn"] = "ನಿಮಗೆ ಲಭ್ಯವಿರುವ ಪದ್ಧತಿಗಳಿಂದ ಇದು ಪರಿಹಾರವಾಗುವುದಿಲ್ಲ. ಹಂಗಾಮಿನ ಮೊದಲು ನಿಮ್ಮ ಕೆವಿಕೆ ಜೊತೆ ಚರ್ಚಿಸಿ — ಸರಿಪಡಿಸದೆ ಬಿಟ್ಟರೆ ನಷ್ಟವಾಗಬಹುದು."
STRINGS["constrained_none"]["ta"] = "உங்களுக்குக் கிடைக்கும் முறைகளால் இது தீர்க்கப்படவில்லை. பருவத்திற்கு முன் உங்கள் கே.வி.கே.-வுடன் கலந்தாலோசியுங்கள் — சரிசெய்யாமல் விட்டால் இழப்பு ஏற்படலாம்."
STRINGS["constrained_partial"]["kn"] = "ನಿಮ್ಮ ಪದ್ಧತಿಯಲ್ಲಿ ಭಾಗಶಃ ಮಾತ್ರ ಪರಿಹಾರ. ಲಭ್ಯವಿರುವ ಆಯ್ಕೆ:"
STRINGS["constrained_partial"]["ta"] = "உங்கள் முறையில் பகுதியளவு மட்டுமே தீர்வு. கிடைக்கும் வழி:"
STRINGS["constrained_excluded"]["kn"] = "ನೀವು ರಾಸಾಯನಿಕ ಒಳಸುರಿ ಬಳಸದ ಕಾರಣ ಹೊರಗಿಡಲಾಗಿದೆ:"
STRINGS["constrained_excluded"]["ta"] = "நீங்கள் இரசாயன இடுபொருட்களைப் பயன்படுத்தாததால் விலக்கப்பட்டது:"

# Pass 3 (D-35): labels on the practices page and the first-draft notice.
STRINGS.update({
    "mechanism": {"en": "Mechanism", "kn": "ಕಾರ್ಯವಿಧಾನ", "ta": "செயல்முறை"},
    "cautions": {"en": "Cautions", "kn": "ಎಚ್ಚರಿಕೆಗಳು", "ta": "எச்சரிக்கைகள்"},
    "category": {"en": "Category", "kn": "ವರ್ಗ", "ta": "வகை"},
    "all": {"en": "All", "kn": "ಎಲ್ಲಾ", "ta": "அனைத்தும்"},
    "draft_caption": {
        "en": "This text is a first draft, not yet reviewed by a native-speaking agronomist.",
        "kn": "ಈ ಕನ್ನಡ ಪಠ್ಯ ಮೊದಲ ಕರಡು; ಕನ್ನಡ ಮಾತೃಭಾಷೆಯ ಕೃಷಿ ತಜ್ಞರು ಇನ್ನೂ ಪರಿಶೀಲಿಸಿಲ್ಲ. "
              "ಸಂಶೋಧನಾ ಪ್ರಬಂಧಗಳ ಶೀರ್ಷಿಕೆಗಳು ಮತ್ತು ಅಧ್ಯಯನ ವಿವರಗಳು ಇಂಗ್ಲಿಷ್‌ನಲ್ಲೇ ಇವೆ.",
        "ta": "இந்தத் தமிழ் உரை முதல் வரைவு; தமிழ் தாய்மொழி வேளாண் நிபுணர் இன்னும் சரிபார்க்கவில்லை. "
              "ஆய்வுக் கட்டுரைத் தலைப்புகளும் ஆய்வு விவரங்களும் ஆங்கிலத்திலேயே உள்ளன."},
})

# Table headers and page labels that were still hard-coded in app.py (D-35).
STRINGS.update({
    "col_study": {"en": "Study", "kn": "ಅಧ್ಯಯನ", "ta": "ஆய்வு"},
    "col_grade": {"en": "Grade", "kn": "ದರ್ಜೆ", "ta": "தரம்"},
    "col_scope": {"en": "Scope", "kn": "ವ್ಯಾಪ್ತಿ", "ta": "வரம்பு"},
    "col_finding": {"en": "Finding", "kn": "ಫಲಿತಾಂಶ", "ta": "கண்டுபிடிப்பு"},
    "col_where": {"en": "Where", "kn": "ಎಲ್ಲಿ", "ta": "இடம்"},
    "col_microbial": {"en": "Microbial evidence", "kn": "ಸೂಕ್ಷ್ಮಜೀವಿ ಪುರಾವೆ", "ta": "நுண்ணுயிர் சான்று"},
    "col_link": {"en": "Link", "kn": "ಕೊಂಡಿ", "ta": "இணைப்பு"},
    "col_context": {"en": "Context", "kn": "ಸಂದರ್ಭ", "ta": "சூழல்"},
    "col_meaning": {"en": "Meaning", "kn": "ಅರ್ಥ", "ta": "பொருள்"},
    "col_organism": {"en": "Organism", "kn": "ಜೀವಿ", "ta": "உயிரினம்"},
    "col_kingdom": {"en": "Kingdom", "kn": "ಸಾಮ್ರಾಜ್ಯ", "ta": "பேருலகம்"},
    "col_group": {"en": "Group", "kn": "ಗುಂಪು", "ta": "குழு"},
    "col_function": {"en": "Function", "kn": "ಕಾರ್ಯ", "ta": "செயல்பாடு"},
    "col_practice": {"en": "Practice", "kn": "ಪದ್ಧತಿ", "ta": "நடைமுறை"},
    "col_evidence_type": {"en": "Evidence type", "kn": "ಪುರಾವೆ ಪ್ರಕಾರ", "ta": "சான்று வகை"},
    "col_crops": {"en": "Crops", "kn": "ಬೆಳೆಗಳು", "ta": "பயிர்கள்"},
    "scope_direct": {"en": "direct", "kn": "ನೇರ", "ta": "நேரடி"},
    "scope_indirect": {"en": "indirect", "kn": "ಪರೋಕ್ಷ", "ta": "மறைமுக"},
    "organisms": {"en": "Organisms", "kn": "ಜೀವಿಗಳು", "ta": "உயிரினங்கள்"},
    "your_value": {"en": "Your value", "kn": "ನಿಮ್ಮ ಮೌಲ್ಯ", "ta": "உங்கள் மதிப்பு"},
    "district_median": {"en": "District median", "kn": "ಜಿಲ್ಲೆಯ ಮಧ್ಯಮ ಮೌಲ್ಯ", "ta": "மாவட்ட இடைநிலை மதிப்பு"},
    "higher_than_pct": {"en": "Higher than % of samples", "kn": "ಇಷ್ಟು % ಮಾದರಿಗಳಿಗಿಂತ ಹೆಚ್ಚು",
                        "ta": "இத்தனை % மாதிரிகளை விட அதிகம்"},
    "samples_caption": {"en": "WELL Labs, n = {n} samples", "kn": "WELL Labs, n = {n} ಮಾದರಿಗಳು",
                        "ta": "WELL Labs, n = {n} மாதிரிகள்"},
    "amplicon_caption": {
        "en": "Function labels from amplicon (16S/ITS) data are taxonomic associations, not measured activity.",
        "kn": "ಆಂಪ್ಲಿಕಾನ್ (16S/ITS) ದತ್ತಾಂಶದ ಕಾರ್ಯ ಲೇಬಲ್‌ಗಳು ವರ್ಗೀಕರಣ ಆಧಾರಿತ ಸಂಬಂಧಗಳು, ಅಳೆಯಲಾದ ಚಟುವಟಿಕೆಯಲ್ಲ.",
        "ta": "ஆம்ப்ளிகான் (16S/ITS) தரவின் செயல்பாட்டுக் குறிப்புகள் வகைப்பாட்டியல் தொடர்புகள் மட்டுமே, அளவிடப்பட்ட செயல்பாடு அல்ல."},
    "public_datasets": {"en": "Public sequencing datasets", "kn": "ಸಾರ್ವಜನಿಕ ಅನುಕ್ರಮಣ ದತ್ತಾಂಶಗಳು",
                        "ta": "பொது வரிசைமுறைத் தரவுத்தொகுப்புகள்"},
    "differential_taxa": {
        "en": "Exploratory differential taxa (CLR + Mann–Whitney, BH-FDR) — confirm with ANCOM-BC/ALDEx2.",
        "kn": "ಪರಿಶೋಧನಾತ್ಮಕ ವ್ಯತ್ಯಾಸ ಟ್ಯಾಕ್ಸಾ (CLR + Mann–Whitney, BH-FDR) — ANCOM-BC/ALDEx2 ಮೂಲಕ ದೃಢಪಡಿಸಿ.",
        "ta": "ஆய்வுநிலை வேறுபாட்டு உயிரினக்குழுக்கள் (CLR + Mann–Whitney, BH-FDR) — ANCOM-BC/ALDEx2 மூலம் உறுதிப்படுத்தவும்."},
    "evidence_grades": {"en": "Evidence grades", "kn": "ಪುರಾವೆ ದರ್ಜೆಗಳು", "ta": "சான்றுத் தரங்கள்"},
    "reference_ranges": {"en": "Reference ranges", "kn": "ಉಲ್ಲೇಖ ವ್ಯಾಪ್ತಿಗಳು", "ta": "குறிப்பு வரம்புகள்"},
    "all_studies": {"en": "All curated studies", "kn": "ಸಂಗ್ರಹಿಸಿದ ಎಲ್ಲಾ ಅಧ್ಯಯನಗಳು", "ta": "தொகுக்கப்பட்ட அனைத்து ஆய்வுகள்"},
    "welllabs_heading": {"en": "Karnataka soil dataset (WELL Labs)", "kn": "ಕರ್ನಾಟಕ ಮಣ್ಣಿನ ದತ್ತಾಂಶ (WELL Labs)",
                         "ta": "கர்நாடக மண் தரவுத்தொகுப்பு (WELL Labs)"},
    "welllabs_missing": {
        "en": "Not imported yet. Download from data.welllabs.org, then run `python -m soilsense.welllabs data/raw/<file>`.",
        "kn": "ಇನ್ನೂ ಆಮದು ಮಾಡಿಲ್ಲ. data.welllabs.org ನಿಂದ ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ, ನಂತರ `python -m soilsense.welllabs data/raw/<file>` ಚಲಾಯಿಸಿ.",
        "ta": "இன்னும் இறக்குமதி செய்யப்படவில்லை. data.welllabs.org-இலிருந்து பதிவிறக்கி, பின் `python -m soilsense.welllabs data/raw/<file>` இயக்கவும்."},
    "engine_caption": {
        "en": "Engine {v}. Knowledgebase rebuilt from data/seed/*.csv at start-up.",
        "kn": "ಎಂಜಿನ್ {v}. ಪ್ರಾರಂಭದಲ್ಲಿ data/seed/*.csv ನಿಂದ ಜ್ಞಾನಕೋಶವನ್ನು ಮರುನಿರ್ಮಿಸಲಾಗುತ್ತದೆ.",
        "ta": "இயந்திரம் {v}. தொடக்கத்தில் data/seed/*.csv-இலிருந்து அறிவுத்தளம் மீண்டும் உருவாக்கப்படுகிறது."},
    "footer": {"en": "Free · open science · v{v}", "kn": "ಉಚಿತ · ಮುಕ್ತ ವಿಜ್ಞಾನ · v{v}", "ta": "இலவசம் · திறந்த அறிவியல் · v{v}"},
    "menu": {"en": "Menu", "kn": "ಮೆನು", "ta": "பட்டியல்"},
})

# PRJEB88143 16S results on the Microbes page (15 Dec 2026). Kannada and Tamil are first drafts.
STRINGS.update({
    "prj_title": {
        "en": "Natural-farming field trial (PRJEB88143): what the soil bacteria show",
        "kn": "ನೈಸರ್ಗಿಕ ಕೃಷಿ ಕ್ಷೇತ್ರ ಪ್ರಯೋಗ (PRJEB88143): ಮಣ್ಣಿನ ಬ್ಯಾಕ್ಟೀರಿಯಾ ಏನು ತೋರಿಸುತ್ತವೆ",
        "ta": "இயற்கை வேளாண் வயல் சோதனை (PRJEB88143): மண் பாக்டீரியாக்கள் காட்டுவது"},
    "prj_intro": {
        "en": "We re-analysed public DNA sequencing data (16S, bacteria) from a natural-farming field trial: "
              "{n} soils, each compared at {depth} DNA sequences.",
        "kn": "ನೈಸರ್ಗಿಕ ಕೃಷಿ ಕ್ಷೇತ್ರ ಪ್ರಯೋಗದ ಸಾರ್ವಜನಿಕ DNA ಅನುಕ್ರಮ ದತ್ತಾಂಶವನ್ನು (16S, ಬ್ಯಾಕ್ಟೀರಿಯಾ) ನಾವು "
              "ಮರುವಿಶ್ಲೇಷಿಸಿದ್ದೇವೆ: {n} ಮಣ್ಣಿನ ಮಾದರಿಗಳು, ಪ್ರತಿಯೊಂದನ್ನೂ {depth} DNA ಅನುಕ್ರಮಗಳಲ್ಲಿ ಹೋಲಿಸಲಾಗಿದೆ.",
        "ta": "ஒரு இயற்கை வேளாண் வயல் சோதனையின் பொது DNA வரிசைமுறைத் தரவை (16S, பாக்டீரியா) நாங்கள் "
              "மறுபகுப்பாய்வு செய்தோம்: {n} மண் மாதிரிகள், ஒவ்வொன்றும் {depth} DNA வரிசைகளில் ஒப்பிடப்பட்டது."},
    "prj_dose": {
        "en": "Mulch and Ghanjeevamrit doses did not change which bacteria live in the soil "
              "(mulch p = {mp}, Ghanjeevamrit p = {gp}).",
        "kn": "ಮಲ್ಚ್ (ಹೊದಿಕೆ) ಮತ್ತು ಘನಜೀವಾಮೃತದ ಪ್ರಮಾಣ ಮಣ್ಣಿನಲ್ಲಿ ವಾಸಿಸುವ ಬ್ಯಾಕ್ಟೀರಿಯಾವನ್ನು ಬದಲಾಯಿಸಲಿಲ್ಲ "
              "(ಮಲ್ಚ್ p = {mp}, ಘನಜೀವಾಮೃತ p = {gp}).",
        "ta": "மூடாக்கு மற்றும் கனஜீவாமிர்தத்தின் அளவு மண்ணில் வாழும் பாக்டீரியாக்களை மாற்றவில்லை "
              "(மூடாக்கு p = {mp}, கனஜீவாமிர்தம் p = {gp})."},
    "prj_system": {
        "en": "Natural-farming soils had a clearly different bacterial community from conventional soils "
              "(p = {sp}). But fertiliser, brews and mulch all differed between them, so we cannot say which caused it.",
        "kn": "ನೈಸರ್ಗಿಕ ಕೃಷಿ ಮಣ್ಣಿನ ಬ್ಯಾಕ್ಟೀರಿಯಾ ಸಮುದಾಯ ರಾಸಾಯನಿಕ ಕೃಷಿ ಮಣ್ಣಿಗಿಂತ ಸ್ಪಷ್ಟವಾಗಿ ಭಿನ್ನವಾಗಿತ್ತು "
              "(p = {sp}). ಆದರೆ ಗೊಬ್ಬರ, ದ್ರಾವಣಗಳು ಮತ್ತು ಮಲ್ಚ್ ಎಲ್ಲವೂ ಒಟ್ಟಿಗೆ ಬೇರೆಯಾಗಿದ್ದವು, ಆದ್ದರಿಂದ ಯಾವುದು "
              "ಕಾರಣ ಎಂದು ಹೇಳಲಾಗದು.",
        "ta": "இயற்கை வேளாண் மண்ணின் பாக்டீரியா சமூகம் இரசாயன வேளாண் மண்ணிலிருந்து தெளிவாக வேறுபட்டது "
              "(p = {sp}). ஆனால் உரம், கரைசல்கள், மூடாக்கு அனைத்தும் ஒன்றாக வேறுபட்டதால், எது காரணம் என்று சொல்ல முடியாது."},
    "prj_inputs": {
        "en": "Bacteria also found in the brews made up {nat}% of soil DNA in natural-farming fields and {conv}% "
              "in conventional fields that got no brews: no sign that the brews seed the soil.",
        "kn": "ದ್ರಾವಣಗಳಲ್ಲೂ ಕಂಡುಬಂದ ಬ್ಯಾಕ್ಟೀರಿಯಾ ನೈಸರ್ಗಿಕ ಕೃಷಿ ಮಣ್ಣಿನ DNAಯ {nat}% ಮತ್ತು ದ್ರಾವಣ ಪಡೆಯದ ರಾಸಾಯನಿಕ "
              "ಕೃಷಿ ಮಣ್ಣಿನ {conv}% ಇದ್ದವು: ದ್ರಾವಣಗಳು ಮಣ್ಣಿಗೆ ಬ್ಯಾಕ್ಟೀರಿಯಾ ಸೇರಿಸುತ್ತವೆ ಎಂಬ ಸೂಚನೆ ಇಲ್ಲ.",
        "ta": "கரைசல்களிலும் காணப்பட்ட பாக்டீரியாக்கள் இயற்கை வேளாண் மண் DNA-வில் {nat}% ஆகவும், கரைசல் பெறாத "
              "இரசாயன வேளாண் மண்ணில் {conv}% ஆகவும் இருந்தன: கரைசல்கள் மண்ணில் பாக்டீரியாவைச் சேர்க்கின்றன என்பதற்கு அறிகுறி இல்லை."},
    "prj_meaning": {
        "en": "What this means for you: this is one field trial in one season. It does not show that more mulch or "
              "Ghanjeevamrit changes soil bacteria. Other benefits, such as moisture and organic carbon, are graded "
              "from other studies in this app.",
        "kn": "ನಿಮಗೆ ಇದರ ಅರ್ಥ: ಇದು ಒಂದು ಹಂಗಾಮಿನ ಒಂದು ಕ್ಷೇತ್ರ ಪ್ರಯೋಗ ಮಾತ್ರ. ಹೆಚ್ಚು ಮಲ್ಚ್ ಅಥವಾ ಘನಜೀವಾಮೃತ ಮಣ್ಣಿನ "
              "ಬ್ಯಾಕ್ಟೀರಿಯಾವನ್ನು ಬದಲಾಯಿಸುತ್ತದೆ ಎಂದು ಇದು ತೋರಿಸುವುದಿಲ್ಲ. ತೇವಾಂಶ, ಸಾವಯವ ಇಂಗಾಲದಂತಹ ಇತರ ಪ್ರಯೋಜನಗಳನ್ನು "
              "ಈ ಆ್ಯಪ್‌ನಲ್ಲಿ ಬೇರೆ ಅಧ್ಯಯನಗಳ ಆಧಾರದ ಮೇಲೆ ದರ್ಜೆ ನೀಡಲಾಗಿದೆ.",
        "ta": "உங்களுக்கு இதன் பொருள்: இது ஒரு பருவத்தின் ஒரு வயல் சோதனை மட்டுமே. அதிக மூடாக்கு அல்லது "
              "கனஜீவாமிர்தம் மண் பாக்டீரியாவை மாற்றும் என்று இது காட்டவில்லை. ஈரப்பதம், அங்கக கரிமம் போன்ற பிற "
              "நன்மைகள் இந்தச் செயலியில் வேறு ஆய்வுகளின் அடிப்படையில் தரப்படுத்தப்படுகின்றன."},
    "prj_figure_caption": {
        "en": "Top: each dot is one soil; dots close together have similar bacteria. Bottom: bacterial diversity "
              "by mulch level.",
        "kn": "ಮೇಲೆ: ಪ್ರತಿ ಚುಕ್ಕೆ ಒಂದು ಮಣ್ಣಿನ ಮಾದರಿ; ಹತ್ತಿರದ ಚುಕ್ಕೆಗಳಲ್ಲಿ ಹೋಲುವ ಬ್ಯಾಕ್ಟೀರಿಯಾ. ಕೆಳಗೆ: ಮಲ್ಚ್ ಮಟ್ಟದ "
              "ಪ್ರಕಾರ ಬ್ಯಾಕ್ಟೀರಿಯಾ ವೈವಿಧ್ಯ.",
        "ta": "மேலே: ஒவ்வொரு புள்ளியும் ஒரு மண் மாதிரி; அருகிலுள்ள புள்ளிகளில் ஒத்த பாக்டீரியாக்கள். கீழே: "
              "மூடாக்கு அளவின்படி பாக்டீரியா பன்முகத்தன்மை."},
    "prj_details": {"en": "Full method and limits", "kn": "ಪೂರ್ಣ ವಿಧಾನ ಮತ್ತು ಮಿತಿಗಳು", "ta": "முழு முறை மற்றும் வரம்புகள்"},
})

# Home page and Data page for reviewers (15 Dec 2026). The metric labels used to be English/Kannada only.
STRINGS.update({
    "metric_studies": {"en": "Studies", "kn": "ಅಧ್ಯಯನಗಳು", "ta": "ஆய்வுகள்"},
    "metric_practices": {"en": "Practices", "kn": "ಪದ್ಧತಿಗಳು", "ta": "முறைகள்"},
    "metric_microbes": {"en": "Microbes", "kn": "ಸೂಕ್ಷ್ಮಜೀವಿಗಳು", "ta": "நுண்ணுயிரிகள்"},
    "metric_soils_16s": {"en": "Soils re-analysed (16S)", "kn": "ಮರುವಿಶ್ಲೇಷಿಸಿದ ಮಣ್ಣು ಮಾದರಿಗಳು (16S)",
                         "ta": "மறுபகுப்பாய்வு செய்த மண் மாதிரிகள் (16S)"},
    "metric_welllabs": {"en": "Karnataka soil samples", "kn": "ಕರ್ನಾಟಕ ಮಣ್ಣು ಮಾದರಿಗಳು",
                        "ta": "கர்நாடக மண் மாதிரிகள்"},
    "home_new": {
        "en": "New in v4: our own re-analysis of soil DNA from a natural-farming field trial.",
        "kn": "v4ನಲ್ಲಿ ಹೊಸದು: ನೈಸರ್ಗಿಕ ಕೃಷಿ ಕ್ಷೇತ್ರ ಪ್ರಯೋಗದ ಮಣ್ಣಿನ DNA ದತ್ತಾಂಶದ ನಮ್ಮದೇ ಮರುವಿಶ್ಲೇಷಣೆ.",
        "ta": "v4-இல் புதியது: ஒரு இயற்கை வேளாண் வயல் சோதனையின் மண் DNA தரவின் எங்கள் சொந்த மறுபகுப்பாய்வு."},
    "see_result": {"en": "See the result", "kn": "ಫಲಿತಾಂಶ ನೋಡಿ", "ta": "முடிவைப் பார்க்கவும்"},
    "open_science": {
        "en": "Open science: the code, the data and every analysis step are on GitHub.",
        "kn": "ಮುಕ್ತ ವಿಜ್ಞಾನ: ಕೋಡ್, ದತ್ತಾಂಶ ಮತ್ತು ವಿಶ್ಲೇಷಣೆಯ ಪ್ರತಿಯೊಂದು ಹಂತ GitHub ನಲ್ಲಿವೆ.",
        "ta": "திறந்த அறிவியல்: குறியீடு, தரவு மற்றும் பகுப்பாய்வின் ஒவ்வொரு படியும் GitHub-இல் உள்ளன."},
    "reproduce": {"en": "Reproduce this work", "kn": "ಈ ಕೆಲಸವನ್ನು ಪುನರಾವರ್ತಿಸಿ", "ta": "இந்த வேலையை மீண்டும் செய்யுங்கள்"},
})

# v4.1 navigation and home page (15 Dec 2026).
STRINGS.update({
    "research": {"en": "Research", "kn": "ಸಂಶೋಧನೆ", "ta": "ஆராய்ச்சி"},
    "sample_report": {"en": "See a sample report", "kn": "ಮಾದರಿ ವರದಿ ನೋಡಿ", "ta": "மாதிரி அறிக்கையைப் பார்க்கவும்"},
    "sample_report_help": {
        "en": "One click: an illustrative farm (turmeric, Chikkaballapura) and its full, evidence-graded plan.",
        "kn": "ಒಂದೇ ಕ್ಲಿಕ್: ಉದಾಹರಣೆ ಹೊಲ (ಅರಿಶಿನ, ಚಿಕ್ಕಬಳ್ಳಾಪುರ) ಮತ್ತು ಅದರ ಪುರಾವೆ-ದರ್ಜೆಯ ಪೂರ್ಣ ಯೋಜನೆ.",
        "ta": "ஒரே சொடுக்கில்: ஒரு எடுத்துக்காட்டுப் பண்ணை (மஞ்சள், சிக்கபள்ளாப்பூர்) மற்றும் அதன் சான்று-தரப்படுத்தப்பட்ட முழுத் திட்டம்."},
})
