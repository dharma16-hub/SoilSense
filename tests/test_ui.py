"""v4.1 look and feel: the HTML helpers, the header/navigation shell and the sample report."""
import pytest

from soilsense import ui
from tests.test_app_smoke import app_mod  # noqa: F401  (fixture)


def test_css_defines_the_project_classes():
    for cls in (".ss-brand", ".ss-strip", ".ss-callout", ".ss-badge", ".ss-footer"):
        assert cls in ui.CSS
    assert "Noto+Sans+Kannada" in ui.CSS and "Noto+Sans+Tamil" in ui.CSS


def test_callout_escapes_and_keeps_bold():
    out = ui.callout("**Low** zinc <script>", "en")
    assert "<b>Low</b>" in out and "<script>" not in out and "&lt;script&gt;" in out
    assert ">Limit<" in out and ">ಮಿತಿ<" in ui.callout("x", "kn")
    assert out.count("<li>") == 0 and ui.callout(["a", "b"], "en").count("<li>") == 2


@pytest.mark.parametrize("grade", ["A", "B", "C", "D", "I", None, "Z"])
@pytest.mark.parametrize("lang", ["en", "kn", "ta"])
def test_every_grade_has_a_letter_and_a_word(grade, lang):
    out = ui.grade_badge(grade, lang, full='Strong "quoted"')
    shown = grade if grade in ("A", "B", "C", "D", "I") else "–"
    assert f">{shown}</b>" in out
    word = ui.GRADE_SHORT[grade if grade in ui.GRADE_STYLE else None][lang]
    assert word in out and "&quot;quoted&quot;" in out


@pytest.mark.parametrize("lang", ["en", "kn", "ta"])
def test_main_renders_header_nav_and_footer(app_mod, lang):  # noqa: F811
    app, st = app_mod()
    app.state().lang = lang
    app.main()
    html_calls = [c for c in st.calls if c[0] == "markdown" and isinstance(c[1], str) and "ss-" in c[1]]
    assert any("ss-brand" in c[1] for c in html_calls) and any("ss-footer" in c[1] for c in html_calls)
    labels = [c[1] for c in st.calls if c[0] == "button"]
    assert sum(label.startswith(("①", "②")) for label in labels) == 2


def test_sample_report_opens_the_plan_without_saving(app_mod):  # noqa: F811
    from soilsense.i18n import t
    app, st = app_mod(press=[t("sample_report", "en")])
    ss = app.state()
    with pytest.raises(RuntimeError):     # st.rerun
        app.page_home(ss, app.get_kb())
    assert ss.page == "nav_plan" and ss.analysis["result"].recommendations
    assert ss.profile["illustrative"] is True
    con = app.get_db()
    assert con.execute("SELECT COUNT(*) FROM soil_samples WHERE source='farmer_entry'").fetchone()[0] == 0
    st.press = set()
    app.page_plan(ss, app.get_kb())
    assert any(c[0] == "markdown" and "ss-badge" in str(c[1]) for c in st.calls)
