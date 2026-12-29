"""Portal gains and losses: how arrivals are priced by level, that moves inside the A4 cancel out, and what is withheld."""

import json

import numpy as np
import pandas as pd
import pytest

from nilmodel import config
from nilmodel import moves as mv
from nilmodel import players as pl
from nilmodel import portal as pt
from nilmodel import retention as kp
from test_retention import _entry, _name, season  # noqa: F401  (fixtures)


class Line:
    """A pay curve that is a straight line from nothing to $200,000."""
    pay_at = staticmethod(lambda u: 200_000 * np.asarray(u))


@pytest.fixture
def cycle(season, monkeypatch):  # noqa: F811
    monkeypatch.setattr(kp, "transports", lambda con: {"Wide Receiver": Line})

    def entries(*rows):
        pl._store(season, "cfbd_portal_next", pd.DataFrame([_entry(first, "Receiver", origin, to) for first, origin, to in rows]))
        return {r["team"]: r for r in mv.tables(season)[mv.PROGRAMS] if r["cycle"] == mv.CURRENT}, mv.tables(season)
    return season, entries


def test_a_move_inside_the_a4_adds_up_to_zero(cycle):
    _, entries = cycle
    by, t = entries(*[(_name(k), "LSU", "Texas") for k in (6, 8, 9)], (_name(7), "LSU", "LSU"))      # one went back
    assert (by["LSU"]["out"], by["LSU"]["in"], by["Texas"]["out"], by["Texas"]["in"], by["Texas"]["in_a4"]) == (3, 0, 0, 3, 3)
    assert by["LSU"]["out_value"] == by["Texas"]["in_value"] == 300_000
    assert by["LSU"]["net"] == -300_000 and by["Texas"]["net"] == 300_000
    s = next(r for r in t[mv.SUMMARY] if r["cycle"] == mv.CURRENT)
    assert (s["out"], s["in"], s["out_value"], s["in_value"]) == (3, 3, 300_000, 300_000)
    groups = {r["id"]: (r["out"], r["in"]) for r in t[mv.GROUPS]}
    assert groups["2027|LSU|Wide Receiver"] == (3, 0) and groups["2027|Texas|Wide Receiver"] == (0, 3)


def test_one_or_two_players_never_get_a_price(cycle):
    _, entries = cycle
    by, t = entries((_name(6), "LSU", "Texas"), (_name(8), "LSU", None), (_name(9), "LSU", None))
    assert by["Texas"]["in"] == 1 and by["Texas"]["in_value"] is None and by["Texas"]["net"] is None
    s = next(r for r in t[mv.SUMMARY] if r["cycle"] == mv.CURRENT)
    assert s["in"] == 1 and s["in_value"] is None and s["out_value"] == 300_000
    # three joined Texas and one joined LSU: the A4 total less Texas would be the one
    by, t = entries(*[(_name(k), "LSU", "Texas") for k in (6, 8, 9)], ("Junior", "Somewhere", "LSU"))
    s = next(r for r in t[mv.SUMMARY] if r["cycle"] == mv.CURRENT)
    assert by["Texas"]["in_value"] == 300_000 and by["LSU"]["in"] == 1 and s["in"] == 4 and s["in_value"] is None
    text = json.dumps(t)
    assert "Junior" not in text and not any(_name(k) in text for k in range(20))


def test_a_player_moving_up_is_marked_down(cycle):
    con, entries = cycle
    con.execute("INSERT INTO cfbd_roster SELECT 'up', 'Rising', lastName, 'Ohio', position, year, ['r8'] FROM cfbd_roster WHERE id = 'w8'")
    con.execute("INSERT INTO cfbd_usage_2026 SELECT 'up', \"usage.overall\" FROM cfbd_usage_2026 WHERE id = 'w2'")
    con.execute("INSERT INTO cfbd_ppa_2026 SELECT 'up', \"totalPPA.all\" FROM cfbd_ppa_2026 WHERE id = 'w2'")
    entries(("Rising", "Ohio", "Texas"), (_name(2), "LSU", "Texas"), ("Junior", "Somewhere", "Texas"))
    a4 = kp.players(con, mv.CURRENT)
    at = lambda gap: mv.arrivals(con, mv.CURRENT, a4, gap).set_index("firstName")                # noqa: E731
    full, less = at(0), at(mv.GAP)
    assert full.level.to_dict() == {"Rising": "Non-A4 FBS", _name(2): "A4", "Junior": "Below FBS"}
    assert less.score["Rising"] < full.score["Rising"]                                          # only the step up is marked down
    assert less.score[_name(2)] == full.score[_name(2)] and less.score["Junior"] == full.score["Junior"]
    assert full.score["Junior"] < less.score["Rising"]                                          # no statistics: the lowest production there is


def test_the_discount_is_the_shift_between_the_two_lines(monkeypatch):
    x = np.linspace(20, 100, 60)
    up = np.arange(60) % 2 == 0
    was = pd.DataFrame({"id": range(60), "team": np.where(up, "Ohio", "LSU"), "percentile": x})
    now = pd.DataFrame({"id": range(60), "team": "Texas", "percentile": 10 + 0.5 * (x - 20 * up)})
    monkeypatch.setattr(pt, "levels", lambda con: {"LSU": "A4", "Texas": "A4", "Ohio": "Non-A4 FBS"})
    monkeypatch.setattr(pt, "produced", lambda con, s="current": was if s == "prior" else now)
    g = mv.level_gap(None)
    assert (g["up"], g["within"]) == (30, 30) and g["gap"] == pytest.approx(20) and g["low"] == pytest.approx(20)


def test_published_files_never_price_one_or_two_players():
    root = config.DATA_DIR / "dashboard"
    if not (root / f"{mv.PROGRAMS}.json").exists():
        pytest.skip("no gains and losses yet")
    rows = json.loads((root / f"{mv.PROGRAMS}.json").read_text())
    few = lambda n: 0 < n < pl.MIN_PLAYERS                                                       # noqa: E731
    for r in rows:
        assert not (few(r["out"]) and r["out_value"] is not None) and not (few(r["in"]) and r["in_value"] is not None), r["id"]
        assert (r["net"] is None) == (r["out_value"] is None or r["in_value"] is None), r["id"]
        assert r["net"] is None or r["net"] == r["in_value"] - r["out_value"], r["id"]
    for s in json.loads((root / f"{mv.SUMMARY}.json").read_text()):
        for k in ("out", "in"):
            hidden = sum(r[k] for r in rows if r["cycle"] == s["cycle"] and r[f"{k}_value"] is None)
            assert s[f"{k}_value"] is None or not (few(s[k]) or few(hidden)), (s["cycle"], k)
