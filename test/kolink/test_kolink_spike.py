"""Headless check of the KO-link spike (calculations + buttons) with the xknx-editor ETS emulation.

Run from OAM-TestApp (after building src/TestApp.knxprod = layout A and src/TestAppKlsB.knxprod = layout B):
    uv run --project ../../../xknx-editor pytest test/kolink -p no:cacheprovider --rootdir test/kolink

The "update" here only copies the parameter values from A to B by name. What the real ETS does on an
application update (which calculations it runs) can only be seen in the ETS itself (diagnosis page).
"""

from __future__ import annotations

from pathlib import Path

import pytest

from xknxeditor.prod import load
from xknxeditor.prod.parser_v2.dynamic import DynamicUI
from xknxeditor.prod.parser_v2.ui.button import UiButton
from xknxeditor.prod.script.button import run_offline_button
from xknxeditor.prod.script.compat.runtime import JScriptEnv

APP = Path(__file__).resolve().parents[2]
SIDES = ("Src", "Dst")


def _walk(nodes):
    for node in nodes:
        yield node
        children = getattr(node, "children", None)
        if children:
            yield from _walk(children)


class Ets:
    def __init__(self, knxprod: Path) -> None:
        registry = load(knxprod.read_bytes())
        program = next(iter(registry.applications.values())).program
        self.ui = DynamicUI(program)
        self.ui.script_env = JScriptEnv(tz="Europe/Berlin", locale="de-DE")
        self.ui.ui()

    def ref(self, name: str) -> str:
        ref = self.ui.find_parameter_ref("name", name, None)
        assert ref is not None, f"parameter {name} not found"
        return ref

    def set(self, name: str, value) -> None:
        self.ui.set_parameter_ref(self.ref(name), str(value))

    def get(self, name: str):
        return self.ui.get_value(self.ref(name))

    def press(self, text: str) -> None:
        for node in _walk(self.ui.ui()):
            if isinstance(node, UiButton) and node.text == text:
                run_offline_button(self.ui, node)
                return
        raise AssertionError(f"button {text} not visible")


@pytest.fixture
def ets_a() -> Ets:
    return Ets(APP / "src" / "TestApp.knxprod")


@pytest.fixture
def ets_b() -> Ets:
    return Ets(APP / "src" / "TestAppKlsB.knxprod")


@pytest.fixture
def ets_c() -> Ets:
    return Ets(APP / "src" / "TestAppKlsC.knxprod")


def test_text_from_number(ets_a):
    ets_a.set("KLS_S1Src", 100)          # BTN channel 1, KO 1
    ets_a.set("KLS_S1Dst", 340 + 4 * 3)  # LOG channel 5, KO 1
    assert ets_a.get("KLS_S1SrcText") == "Taster 1: Sperre · 1 Bit"
    assert ets_a.get("KLS_S1SrcRef") == "BTN/1/1"
    assert ets_a.get("KLS_S1DstText") == "Logik 5: Eingang 1 · 1 Bit"
    assert ets_a.get("KLS_S1DstRef") == "LOG/5/1"
    assert ets_a.get("KLS_S1DstLayout") == "A@352"
    assert "LR n=352" in ets_a.get("KLS_S1DstTraceR")


def test_share_and_unknown(ets_a):
    ets_a.set("KLS_S2Src", 5)
    assert ets_a.get("KLS_S2SrcText") == "OpenBUS: Sommerzeit aktiv · 1 Bit"
    assert ets_a.get("KLS_S2SrcRef") == "BASE/0/5"
    ets_a.set("KLS_S2Dst", 60)
    assert ets_a.get("KLS_S2DstText") == "KO 60 ist in dieser Applikation nicht belegt"
    ets_a.set("KLS_S2Dst", 0)
    assert ets_a.get("KLS_S2DstText") == ""


KEYS = ("", "Text", "Ref", "Layout", "TraceL", "TraceR")


def _update(ets_a, ets_b, slots=(1,)):
    """Simulated application update: values are taken over by name (number first, then the ETS-only params).
    Writing the reference parameters runs RL with the new layout, as the real ETS does on an update."""
    for s in slots:
        for side in SIDES:
            for k in KEYS:
                name = f"KLS_S{s}{side}{k}"
                ets_b.set(name, ets_a.get(name))
    ets_b.set("LOG_f5Name", ets_a.get("LOG_f5Name"))


def _prepare_a(ets_a):
    ets_a.set("LOG_f5Name", "Licht Flur")
    ets_a.set("KLS_S1Src", 100)
    ets_a.set("KLS_S1Dst", 352)  # LOG/5/1 in A
    assert ets_a.get("KLS_S1DstLayout") == "A@352"


def test_update_repairs_in_rl(ets_a, ets_b):
    _prepare_a(ets_a)
    _update(ets_a, ets_b)
    assert ets_b.get("KLS_S1Dst") == "362"
    assert ets_b.get("KLS_S1DstLayout") == "B@362"
    assert ets_b.get("KLS_S1DstText") == "Logik 5: Eingang 1 · 1 Bit"
    # unchanged number: no warning
    assert ets_b.get("KLS_S1Src") == "100"
    assert ets_b.get("KLS_S1SrcText") == "Taster 1: Sperre · 1 Bit"


def test_user_change_after_update_wins(ets_a, ets_b):
    _prepare_a(ets_a)
    _update(ets_a, ets_b)
    ets_b.set("KLS_S1Dst", 351)  # LOG/1/2 in B, typed by the user after the update
    assert ets_b.get("KLS_S1DstRef") == "LOG/1/2"
    assert ets_b.get("KLS_S1DstText") == "Logik 1: Eingang 2 · 1 Bit"
    assert ets_b.get("KLS_S1Dst") == "351"


def test_button_check_after_update(ets_a, ets_b):
    _prepare_a(ets_a)
    _update(ets_a, ets_b)
    ets_b.press("Nur prüfen")
    assert "0 geändert, 0 nicht auflösbar" in ets_b.get("KLS_Result")
    ets_b.press("Verbindungen prüfen / reparieren")
    assert ets_b.get("KLS_S1Dst") == "362"
    assert ets_b.get("KLS_S1DstText") == "Logik 5: Eingang 1 · 1 Bit „Licht Flur“"


def test_two_updates(ets_a, ets_b, ets_c):
    _prepare_a(ets_a)
    _update(ets_a, ets_b)
    assert ets_b.get("KLS_S1Dst") == "362"
    _update(ets_b, ets_c)
    assert ets_c.get("KLS_S1Dst") == "372"
    assert ets_c.get("KLS_S1DstLayout") == "C@372"
    assert ets_c.get("KLS_S1DstText") == "Logik 5: Eingang 1 · 1 Bit"
    assert ets_c.get("KLS_S1Src") == "100"
    assert ets_c.get("KLS_S1SrcLayout") == "C@100"


def test_user_change_survives_next_update(ets_a, ets_b, ets_c):
    _prepare_a(ets_a)
    _update(ets_a, ets_b)
    ets_b.set("KLS_S1Dst", 351)  # LOG/1/2 in B
    _update(ets_b, ets_c)
    assert ets_c.get("KLS_S1Dst") == "361"  # LOG/1/2 in C
    assert ets_c.get("KLS_S1DstText") == "Logik 1: Eingang 2 · 1 Bit"
