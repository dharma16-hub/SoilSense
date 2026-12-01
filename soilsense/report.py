"""Downloadable soil improvement report.

* PDF (ReportLab) — English only: ReportLab does not perform Indic text shaping,
  so Kannada conjuncts would render incorrectly.
* HTML — bilingual English + Kannada: the browser shapes Kannada correctly on
  every modern phone, and the file works offline and prints to PDF from the browser.
"""
from __future__ import annotations

import base64
import html
import io
from datetime import date

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (Image, KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

from . import lang as _lang
from .engine import GRADE_LABEL, condition_label
from .soil import PARAM_META

DISCLAIMER = ("This report interprets soil chemistry only and summarises published research. It does "
              "not measure soil microbes, does not calculate fertilizer doses, and does not promise "
              "yield changes. Discuss any change with your KVK or Raitha Samparka Kendra.")
DISCLAIMER_KN = ("ಈ ವರದಿ ಮಣ್ಣಿನ ರಾಸಾಯನಿಕ ಗುಣಗಳನ್ನು ಮಾತ್ರ ವಿವರಿಸುತ್ತದೆ ಮತ್ತು ಪ್ರಕಟಿತ ಸಂಶೋಧನೆಯನ್ನು ಸಾರಾಂಶಿಸುತ್ತದೆ. "
                 "ಇದು ಸೂಕ್ಷ್ಮಜೀವಿಗಳನ್ನು ಅಳೆಯುವುದಿಲ್ಲ, ಗೊಬ್ಬರ ಪ್ರಮಾಣ ಲೆಕ್ಕಿಸುವುದಿಲ್ಲ, ಇಳುವರಿ ಭರವಸೆ ನೀಡುವುದಿಲ್ಲ. "
                 "ಯಾವುದೇ ಬದಲಾವಣೆಗೆ ಮೊದಲು ಕೆವಿಕೆ ಅಥವಾ ರೈತ ಸಂಪರ್ಕ ಕೇಂದ್ರ ಸಂಪರ್ಕಿಸಿ.")


def _ref(e: dict) -> str:
    bits = [e["citation"] or "", f"({e['year']})" if e["year"] else "", e["title"] or ""]
    if e["journal"]:
        bits.append(e["journal"])
    if e["doi"]:
        bits.append(f"doi:{e['doi']}")
    elif e["pmid"]:
        bits.append(f"PMID {e['pmid']}")
    elif e["url"]:
        bits.append(e["url"])
    return " ".join(b for b in bits if b)


# ------------------------------------------------------------------------ PDF

def build_pdf(profile: dict, classified: dict, result, chart_png: bytes | None = None) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=1.8 * cm, bottomMargin=1.8 * cm,
                            title="SoilSense Bio — Soil improvement report")
    ss = getSampleStyleSheet()
    body = ParagraphStyle("b", parent=ss["BodyText"], fontSize=10.5, leading=14)
    small = ParagraphStyle("s", parent=body, fontSize=8.5, leading=11, textColor=colors.HexColor("#52514e"))
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontSize=17, spaceAfter=4)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=13, spaceBefore=10, spaceAfter=4)
    h3 = ParagraphStyle("h3", parent=ss["Heading3"], fontSize=11, spaceBefore=6, spaceAfter=2)
    esc = html.escape
    story = [Paragraph("SoilSense Bio — Soil improvement report", h1),
             Paragraph(f"Generated {date.today():%d %b %Y} · engine {result.engine_version}", small),
             Spacer(1, 6)]
    prof = [["District", profile.get("district") or "—"], ["Crop", profile.get("crop_name") or "—"],
            ["Farming system", profile.get("farming_system") or "—"]]
    if profile.get("illustrative"):
        prof.append(["Note", "Illustrative example values — not a real farmer's soil"])
    story.append(_table(prof, [4 * cm, 13 * cm]))

    story.append(Paragraph("1. Soil test interpretation", h2))
    rows = [["Parameter", "Value", "Unit", "Status"]]
    for p, r in classified.items():
        rows.append([PARAM_META[p][0], f"{r.value:g}", r.unit if r.unit != "pH units" else "", r.label_en])
    story.append(_table(rows, [6 * cm, 2.5 * cm, 2.5 * cm, 6 * cm], header=True))
    if chart_png:
        img = Image(io.BytesIO(chart_png))
        img._restrictSize(16.5 * cm, 12 * cm)
        story += [Spacer(1, 6), img]
    story.append(Paragraph("Reference ranges: ICAR-IISS Soil Health Card critical limits; DTPA "
                           "micronutrient limits (Lindsay & Norvell 1978). See Sources.", small))

    story.append(Paragraph("2. Soil limitations", h2))
    conds = sorted({c for r in result.recommendations for c in r.conditions} | set(result.unaddressed))
    story.append(Paragraph(", ".join(condition_label(c) for c in conds) if conds
                           else "No limitations found in the values entered.", body))
    for _, en, _kn in result.notes:
        story.append(Paragraph(f"<i>{esc(en)}</i>", body))
    if result.unaddressed:
        story.append(Paragraph("Not yet covered by the knowledgebase (ask your KVK): " +
                               ", ".join(condition_label(c) for c in result.unaddressed), body))
    # D-26: name what the farmer's system cannot address rather than dropping it.
    for entry in getattr(result, "constrained", []):
        label = condition_label(entry["condition"])
        blocked = ", ".join(entry["excluded"])
        if entry["remaining"]:
            story.append(Paragraph(
                f"<b>{esc(label)}</b> — only partly addressed within your farming system. "
                f"Available: {esc(', '.join(entry['remaining']))}. "
                f"Excluded because you farm without synthetic inputs: {esc(blocked)}.", body))
        else:
            story.append(Paragraph(
                f"<b>{esc(label)}</b> — not addressed by the practices available to you. "
                f"Excluded because you farm without synthetic inputs: {esc(blocked)}. "
                f"Discuss this with your KVK before the season.", body))

    story.append(Paragraph("3. Suggested practices", h2))
    for i, rec in enumerate(result.recommendations, 1):
        block = [Paragraph(f"{i}. {esc(rec.name_en)} <font size=8 color='#52514e'>"
                           f"[{rec.priority_label_for('en')}]</font>", h3),
                 Paragraph(f"<b>Addresses:</b> {esc(', '.join(condition_label(c) for c in rec.conditions))}", body),
                 Paragraph(f"<b>Why:</b> {esc(' '.join(dict.fromkeys(rec.rationales_en)))}", body),
                 Paragraph(f"<b>How:</b> {esc(rec.guidance_en)}", body),
                 Paragraph(f"<b>Evidence strength:</b> {esc(rec.evidence_label_for('en'))}", body),
                 Paragraph(f"<b>Applicability:</b> {esc(rec.applicability)}", body)]
        for e in rec.evidence[:3]:
            block.append(Paragraph(f"• [{e['study_id']}, grade {e['grade']}] {esc(e['finding'])}", small))
        if rec.limitations:
            block.append(Paragraph("<b>Limitations:</b> " + esc(" · ".join(rec.limitations[:4])), small))
        story.append(KeepTogether(block))

    story.append(Paragraph("4. Please keep in mind", h2))
    for s in result.standing_limits:
        story.append(Paragraph("• " + esc(s), body))
    story.append(Spacer(1, 4))
    story.append(Paragraph(esc(DISCLAIMER), small))

    story.append(Paragraph("Sources", h2))
    seen = {}
    for rec in result.recommendations:
        for e in rec.evidence:
            seen.setdefault(e["study_id"], e)
    for sid, e in sorted(seen.items()):
        story.append(Paragraph(f"[{sid}] {esc(_ref(e))}", small))
    doc.build(story)
    return buf.getvalue()


def _table(rows, widths, header=False):
    t = Table(rows, colWidths=widths)
    style = [("FONTSIZE", (0, 0), (-1, -1), 9.5), ("VALIGN", (0, 0), (-1, -1), "TOP"),
             ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor("#e1e0d9")),
             ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    if header:
        style += [("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                  ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f0efec"))]
    t.setStyle(TableStyle(style))
    return t


# ------------------------------------------------------------------------ HTML

def build_html(profile: dict, classified: dict, result, chart_png: bytes | None = None) -> str:
    e = html.escape
    img = (f'<img alt="Soil status chart" src="data:image/png;base64,'
           f'{base64.b64encode(chart_png).decode()}">' if chart_png else "")
    soil_rows = "".join(
        f"<tr><td>{e(PARAM_META[p][0])}<br><span class=kn>{e(PARAM_META[p][1])}</span></td>"
        f"<td>{r.value:g} {e(r.unit if r.unit != 'pH units' else '')}</td>"
        f"<td class='sev{r.severity}'>{e(r.label_en)}<br><span class=kn>{e(r.label_kn)}</span></td></tr>"
        for p, r in classified.items())
    recs = []
    for i, rec in enumerate(result.recommendations, 1):
        ev = "".join(f"<li><b>[{e(x['study_id'])} · grade {e(x['grade'])}]</b> {e(x['finding'])} "
                     f"<span class=muted>({e(x['context'] or '')})</span></li>" for x in rec.evidence[:4])
        lim = "".join(f"<li>{e(x)}</li>" for x in rec.limitations[:5])
        recs.append(f"""
<section class=card>
 <h3>{i}. {e(rec.name_en)} <span class=kn>· {e(rec.name_kn)}</span>
   <span class=pill>{e(rec.priority_label_for('en'))} · {e(rec.priority_label_for('kn'))}</span></h3>
 <p><b>Addresses / ಪರಿಹರಿಸುವುದು:</b> {e(', '.join(condition_label(c) for c in rec.conditions))}
   <br><span class=kn>{e(', '.join(condition_label(c, 'kn') for c in rec.conditions))}</span></p>
 <p><b>What it is:</b> {e(rec.summary_en)}<br><span class=kn>{e(rec.summary_kn)}</span></p>
 <p><b>Why:</b> {e(' '.join(dict.fromkeys(rec.rationales_en)))}<br>
   <span class=kn>{e(' '.join(dict.fromkeys(rec.rationales_kn)))}</span></p>
 <p><b>How / ಹೇಗೆ:</b> {e(rec.guidance_en)}<br><span class=kn>{e(rec.guidance_kn)}</span></p>
 <p><b>Evidence strength / ಪುರಾವೆಯ ಬಲ:</b> {e(rec.evidence_label_for('en'))}
   <br><span class=kn>{e(rec.evidence_label_for('kn'))}</span></p>
 <p><b>Applicability:</b> {e(rec.applicability)}</p>
 <details><summary>Evidence and limitations</summary><ul>{ev}</ul><p><b>Limitations</b></p><ul>{lim}</ul></details>
</section>""")
    notes = "".join(f"<p class=note>{e(en)}<br><span class=kn>{e(kn)}</span></p>" for _, en, kn in result.notes)
    gaps = ""
    for entry in getattr(result, "constrained", []):
        label = e(condition_label(entry["condition"]))
        blocked = e(", ".join(entry["excluded"]))
        if entry["remaining"]:
            gaps += (f"<p class=warn><b>{label}</b> — only partly addressed within your farming "
                     f"system. Available: {e(', '.join(entry['remaining']))}. "
                     f"Excluded because you farm without synthetic inputs: {blocked}.</p>")
        else:
            gaps += (f"<p class=warn><b>{label}</b> — not addressed by the practices available to "
                     f"you. Excluded because you farm without synthetic inputs: {blocked}. "
                     f"Discuss this with your KVK before the season.</p>")
    illus = ("<p class=warn>Illustrative example values — not a real farmer's soil. "
             "<span class=kn>ಉದಾಹರಣೆ ಮೌಲ್ಯಗಳು — ನಿಜವಾದ ರೈತರ ಮಣ್ಣಲ್ಲ.</span></p>"
             if profile.get("illustrative") else "")
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>SoilSense Bio — Soil report</title>
<style>
 body{{font-family:"Noto Sans Kannada","Noto Sans","Tunga","Nirmala UI",system-ui,sans-serif;
      max-width:820px;margin:auto;padding:16px;color:#0b0b0b;background:#f9f9f7;line-height:1.5}}
 h1{{font-size:1.5rem;margin:.2em 0}} h2{{font-size:1.15rem;margin-top:1.6em;border-bottom:1px solid #e1e0d9}}
 h3{{font-size:1.02rem;margin:.2em 0}} .kn{{color:#52514e}} .muted{{color:#898781;font-size:.9em}}
 table{{border-collapse:collapse;width:100%;background:#fcfcfb}} td,th{{padding:6px 8px;border-bottom:1px solid #e1e0d9;text-align:left;vertical-align:top}}
 .sev2::before{{content:"✕ ";color:#d03b3b}} .sev1::before{{content:"! ";color:#c98500}} .sev0::before{{content:"✓ ";color:#0ca30c}}
 .card{{background:#fcfcfb;border:1px solid #e1e0d9;border-radius:10px;padding:12px 14px;margin:12px 0}}
 .pill{{font-size:.75rem;background:#f0efec;border-radius:99px;padding:2px 8px;margin-left:6px;white-space:nowrap}}
 .warn{{background:#fff4d6;padding:8px;border-radius:8px}} .note{{background:#eef5fd;padding:8px;border-radius:8px}}
 img{{max-width:100%}} @media print{{details{{display:block}} details>*{{display:block}}}}
</style></head><body>
<h1>SoilSense Bio — Soil improvement report</h1>
<p class=kn>ಸಾಯಿಲ್‌ಸೆನ್ಸ್ ಬಯೋ — ಮಣ್ಣು ಸುಧಾರಣಾ ವರದಿ</p>
<p class=muted>Generated {date.today():%d %b %Y} · engine {e(result.engine_version)}</p>
{illus}
<table><tr><th>District / ಜಿಲ್ಲೆ</th><td>{e(profile.get('district') or '—')}</td></tr>
<tr><th>Crop / ಬೆಳೆ</th><td>{e(profile.get('crop_name') or '—')} <span class=kn>{e(profile.get('crop_name_kn') or '')}</span></td></tr>
<tr><th>Farming system / ಕೃಷಿ ಪದ್ಧತಿ</th><td>{e(profile.get('farming_system') or '—')}</td></tr></table>
<h2>1. Soil test interpretation · ಮಣ್ಣು ಪರೀಕ್ಷೆ ವಿವರಣೆ</h2>
<table><tr><th>Parameter</th><th>Value</th><th>Status</th></tr>{soil_rows}</table>
{img}
{notes}
{gaps}
<h2>2. Suggested practices · ಸೂಚಿಸಿದ ಪದ್ಧತಿಗಳು</h2>
{''.join(recs) or '<p>No limitations found. ಕೊರತೆ ಕಂಡುಬಂದಿಲ್ಲ.</p>'}
<h2>3. Please keep in mind · ದಯವಿಟ್ಟು ಗಮನಿಸಿ</h2>
<p>{e(DISCLAIMER)}</p><p class=kn>{e(DISCLAIMER_KN)}</p>
</body></html>"""
