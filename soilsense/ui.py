"""Look and feel of the Streamlit app (v4.1): one stylesheet and small HTML helpers.

Everything visual that is not a Streamlit widget lives here, so the pages stay readable
and the styling can be tested without Streamlit. The palette and fonts match the project
page in docs/. Selectors on Streamlit's own markup are kept to a minimum (headings and the
sidebar) because they can change between Streamlit releases; everything else uses our
own `ss-` classes.
"""
from __future__ import annotations

import html
import re

from . import lang as _lang

PAPER, INK, MUTED, LINE = "#fbf8f3", "#241a12", "#6b5d50", "#e6dccd"
SOIL, CLAY, LEAF = "#2b1e14", "#b0502a", "#1b5e31"

# One green ramp, strongest evidence darkest. Not traffic-light colours: a D grade means
# "little evidence yet", not "bad", and red/green is the commonest colour-blind confusion.
GRADE_STYLE = {
    "A": ("#1b5e31", "#ffffff"),
    "B": ("#3c8a55", "#ffffff"),
    "C": ("#8fc29d", INK),
    "D": ("#d6eadb", INK),
    "I": ("repeating-linear-gradient(135deg,#e4e0da 0 5px,#f4f1ec 5px 10px)", INK),
    None: ("transparent", MUTED),
}
GRADE_SHORT = {
    "A": {"en": "Strong", "kn": "ಬಲವಾದ", "ta": "வலுவானது"},
    "B": {"en": "Good", "kn": "ಉತ್ತಮ", "ta": "நல்லது"},
    "C": {"en": "Limited", "kn": "ಸೀಮಿತ", "ta": "வரம்புக்குட்பட்டது"},
    "D": {"en": "Preliminary", "kn": "ಪ್ರಾಥಮಿಕ", "ta": "ஆரம்பநிலை"},
    "I": {"en": "Indirect", "kn": "ಪರೋಕ್ಷ", "ta": "மறைமுகம்"},
    None: {"en": "Not yet studied", "kn": "ಇನ್ನೂ ಅಧ್ಯಯನವಿಲ್ಲ", "ta": "இன்னும் ஆய்வு இல்லை"},
}
CALLOUT_LABEL = {
    "limit": {"en": "Limit", "kn": "ಮಿತಿ", "ta": "வரம்பு"},
    "note": {"en": "Note", "kn": "ಸೂಚನೆ", "ta": "குறிப்பு"},
}

FONTS = ("https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600&family=Inter:wght@400;500;600"
         "&family=JetBrains+Mono:wght@500&family=Noto+Sans+Kannada:wght@400;600"
         "&family=Noto+Sans+Tamil:wght@400;600&display=swap")

CSS = f"""
<style>
@import url('{FONTS}');
html, body, .stApp, .stMarkdown, button, input, select, textarea {{
  font-family: Inter, "Noto Sans Kannada", "Noto Sans Tamil", system-ui, sans-serif; }}
h1, h1 *, h2, h2 *, h3, h3 *, .ss-brand {{
  font-family: Fraunces, Georgia, "Noto Sans Kannada", "Noto Sans Tamil", serif !important; letter-spacing: 0 !important; }}
section[data-testid="stSidebar"], [data-testid="collapsedControl"], [data-testid="stSidebarCollapsedControl"] {{
  display: none !important; }}
.block-container {{ padding-top: 3.4rem !important; }}
.ss-brand {{ font-size: 1.45rem; font-weight: 600; color: {SOIL}; line-height: 1.2; padding-top: .35rem; }}
.ss-brand small {{ display: block; font-family: Inter, sans-serif; font-size: .78rem; font-weight: 400;
  color: {MUTED}; }}
.ss-strip {{ height: 6px; border-radius: 3px; margin: .2rem 0 .8rem;
  background: linear-gradient(90deg, {SOIL} 0 70%, {CLAY} 70% 85%, {LEAF} 85%); }}
.ss-lead {{ font-size: 1.18rem; line-height: 1.55; color: {INK}; margin: .4rem 0 1.1rem; }}
.ss-num {{ font-family: "JetBrains Mono", ui-monospace, monospace; }}
.ss-callout {{ border-left: 4px solid {CLAY}; background: #fff; border-radius: 10px;
  padding: .75rem 1rem; margin: .5rem 0 1rem; color: {INK}; border-top: 1px solid {LINE};
  border-right: 1px solid {LINE}; border-bottom: 1px solid {LINE}; }}
.ss-callout.note {{ border-left-color: {LEAF}; }}
.ss-callout .ss-label {{ display: inline-block; font-size: .72rem; font-weight: 600; color: {CLAY};
  text-transform: none; margin-right: .5rem; padding: .05rem .45rem; border-radius: 999px;
  border: 1px solid {CLAY}; }}
.ss-callout.note .ss-label {{ color: {LEAF}; border-color: {LEAF}; }}
.ss-callout ul {{ margin: .4rem 0 0 1.1rem; padding: 0; }}
.ss-badge {{ display: inline-flex; align-items: center; gap: .4rem; border-radius: 999px;
  padding: .15rem .7rem .15rem .2rem; font-size: .85rem; font-weight: 500; border: 1px solid {LINE};
  background: #fff; color: {INK}; }}
.ss-badge b {{ display: inline-grid; place-items: center; width: 1.55rem; height: 1.55rem; border-radius: 50%;
  font-family: "JetBrains Mono", monospace; font-size: .8rem; }}
.ss-footer {{ margin-top: 2.5rem; padding-top: .8rem; border-top: 1px solid {LINE}; color: {MUTED};
  font-size: .8rem; }}
.ss-footer a {{ color: {LEAF}; }}
</style>
"""


def _md_bold(text: str) -> str:
    """Escape text for HTML, keeping **bold** as <b>."""
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(str(text)))


def brand(tagline: str) -> str:
    return f'<div class="ss-brand">SoilSense Bio<small>{html.escape(tagline)}</small></div>'


def strip() -> str:
    return '<div class="ss-strip"></div>'


def callout(text: str | list[str], lang: str = "en", kind: str = "limit") -> str:
    """One look for every limit or caveat in the app: the project's 'honesty' signature."""
    label = html.escape(_lang.pick(CALLOUT_LABEL[kind], lang))
    if isinstance(text, (list, tuple)):
        body = "<ul>" + "".join(f"<li>{_md_bold(x)}</li>" for x in text) + "</ul>"
    else:
        body = _md_bold(text)
    return f'<div class="ss-callout {kind}"><span class="ss-label">{label}</span>{body}</div>'


def grade_badge(grade: str | None, lang: str = "en", full: str = "") -> str:
    """Evidence grade as a letter in a ramp-coloured circle plus a one-word label.
    The letter and the word carry the meaning, so colour is never the only signal."""
    grade = grade if grade in GRADE_STYLE else None
    bg, fg = GRADE_STYLE[grade]
    word = html.escape(_lang.pick(GRADE_SHORT[grade], lang))
    letter = html.escape(grade or "–")
    border = f"border:1px dashed {MUTED};" if grade is None else ""
    title = f' title="{html.escape(full)}"' if full else ""
    return (f'<span class="ss-badge"{title}><b style="background:{bg};color:{fg};{border}">{letter}</b>'
            f"{word}</span>")


def footer(version: str, repo: str, site: str, app_label: str) -> str:
    return (f'<div class="ss-footer">{html.escape(app_label)} · <span class="ss-num">v{html.escape(version)}</span>'
            f' · <a href="{html.escape(repo)}">GitHub</a> · <a href="{html.escape(site)}">Project page</a></div>')
