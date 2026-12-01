"""Smoke-test every app page with a stand-in `streamlit` module.

Streamlit itself is not needed for this test: we replace it with a recorder that
returns sensible widget values, then execute each page in English, Kannada and Tamil.
This catches NameErrors, bad column names and broken data flows.
"""
import importlib
import sys
import types

import pytest


class _Ctx:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def __getattr__(self, name):
        return getattr(FakeSt.current, name)


class SessionState(dict):
    __getattr__ = dict.__getitem__

    def __setattr__(self, k, v):
        self[k] = v


class FakeSt(types.ModuleType):
    current = None

    def __init__(self, press=()):
        super().__init__("streamlit")
        FakeSt.current = self
        self.session_state = SessionState()
        self.press = set(press)
        self.calls = []
        self.sidebar = _Ctx()
        self.column_config = types.SimpleNamespace(LinkColumn=lambda *a, **k: None)

    # decorators
    def cache_resource(self, f=None, **k):
        import functools
        return functools.lru_cache(maxsize=None)(f) if f else (lambda g: functools.lru_cache(maxsize=None)(g))

    # widgets
    def button(self, label, **k):
        self.calls.append(("button", label))
        return any(p in label for p in self.press)

    def selectbox(self, label, options, index=0, format_func=str, **k):
        [format_func(o) for o in options]
        return list(options)[index]

    def radio(self, label, options, index=0, format_func=str, **k):
        [format_func(o) for o in options]
        return list(options)[index]

    def number_input(self, label, value=None, key=None, **k):
        return self.session_state.get(key, value)

    def columns(self, n):
        return [_Ctx() for _ in range(n if isinstance(n, int) else len(n))]

    def expander(self, *a, **k):
        return _Ctx()

    def rerun(self):
        raise RuntimeError("rerun")

    def download_button(self, label, data, **k):
        assert data, label
        self.calls.append(("download", label, len(data)))

    def pyplot(self, fig, **k):
        import matplotlib.pyplot as plt
        plt.close(fig)

    def __getattr__(self, name):          # title, write, info, dataframe, metric, ...
        def rec(*a, **k):
            self.calls.append((name,) + a[:1])
        return rec


@pytest.fixture()
def app_mod(monkeypatch, tmp_path):
    def load(press=()):
        fake = FakeSt(press)
        monkeypatch.setitem(sys.modules, "streamlit", fake)
        from soilsense import db
        monkeypatch.setattr(db, "DEFAULT_DB", tmp_path / "app.db")
        sys.modules.pop("app", None)
        mod = importlib.import_module("app")
        return mod, fake
    return load


@pytest.mark.parametrize("lang", ["en", "kn", "ta"])
def test_all_pages_render(app_mod, lang):
    app, st = app_mod()
    ss = app.state()
    ss.lang = lang
    kb = app.get_kb()
    for page in app.PAGES:
        app.RENDER[page](ss, kb)


@pytest.mark.parametrize("lang", ["en", "kn", "ta"])
def test_full_farmer_flow(app_mod, lang):
    from soilsense.i18n import t
    app, st = app_mod(press=[t("analyse", lang)])
    ss = app.state()
    ss.lang = lang
    kb = app.get_kb()
    for p, v in dict(ph=6.2, oc=0.45, n=230.0, p=18.0, k=150.0, zn=0.5, b=0.4).items():
        st.session_state[f"in_{p}"] = v
    try:
        app.page_soil(ss, kb)
    except RuntimeError:
        pass
    assert ss.analysis and ss.analysis["result"].recommendations
    st.press = set()
    app.page_plan(ss, kb)
    downloads = [c for c in st.calls if c[0] == "download"]
    assert len(downloads) == 2
    con = app.get_db()
    assert con.execute("SELECT COUNT(*) FROM soil_samples WHERE source='farmer_entry'").fetchone()[0] == 1


def test_invalid_value_shows_error(app_mod):
    from soilsense.i18n import t
    app, st = app_mod(press=[t("analyse", "en")])
    ss = app.state()
    st.session_state["in_oc"] = 45.0
    app.page_soil(ss, app.get_kb())
    assert any(c[0] == "error" for c in st.calls) and ss.analysis is None


def test_microbe_page_with_processed_results(app_mod, tmp_path, monkeypatch):
    """Module B renders pipeline output when present (synthetic fixture)."""
    import importlib.util
    from tests.test_core import _two_group_table
    from soilsense import db
    spec = importlib.util.spec_from_file_location("div5", db.ROOT / "bioinformatics" / "05_diversity.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    t_, g = _two_group_table()
    import pandas as pd
    tx = pd.Series({c: f"d__Bacteria; p__P{int(c[1:]) % 4}; c__C; o__O; f__F; g__G{c}" for c in t_.columns})
    out = tmp_path / "proc"
    m.run(t_, tx, pd.DataFrame({"grp": g}), "grp", out=out, permutations=49)
    app, st = app_mod()
    monkeypatch.setattr(app, "PROCESSED", out)
    app.page_microbes(app.state(), app.get_kb())
    assert any(c[0] == "code" for c in st.calls)
