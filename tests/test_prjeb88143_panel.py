"""The Microbes page reads the PRJEB88143 headline results from results/16S/."""
from soilsense import prjeb88143
from soilsense.i18n import t


def test_load_reads_committed_results():
    r = prjeb88143.load()
    assert r is not None
    assert r.n_soils == 42 and r.depth > 0
    assert 0 <= r.mulch_p <= 1 and 0 <= r.ghan_p <= 1 and 0 < r.system_p <= 1
    assert 0 < r.natural_input_share < 1 and 0 < r.conventional_input_share < 1
    assert r.figure is not None and r.figure.exists()


def test_load_returns_none_without_results(tmp_path):
    assert prjeb88143.load(tmp_path) is None


def test_strings_format_in_every_language():
    for lang in ("en", "kn", "ta"):
        assert "{" not in t("prj_dose", lang).format(mp="0.17", gp="0.97")
        assert "{" not in t("prj_inputs", lang).format(nat="8.0", conv="10.0")
        assert "{" not in t("prj_intro", lang).format(n=42, depth="38,997")
        assert "{" not in t("prj_system", lang).format(sp="0.001")
