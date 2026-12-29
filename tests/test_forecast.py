"""The forecast report card: what is frozen, who counts as new, and how the four tests are scored."""

import datetime as dt
import json

import numpy as np
import pytest

from nilmodel import config
from nilmodel import forecast as fc
from nilmodel import players as pl
from nilmodel import retention as kp
from test_retention import _name, risky, season  # noqa: F401  (fixtures)


def test_scoring_by_hand():
    rules = {"top": 2, "range_pass": 3, "top_pass": 2}
    s = fc.score([0.10, 0.20, 0.30, 0.40], [0.05, 0.10, 0.20, 0.30], [0.15, 0.30, 0.40, 0.50], [0.15, 0.31, 0.45, 0.10], (0.20, 0.30), rules)
    assert s["inside"].tolist() == [True, False, False, False] and s["ranges"] == 1      # an edge counts as inside
    assert s["hits"] == 1                                                                 # highest forecasts: 3rd and 4th; highest actual: 2nd and 3rd
    assert s["miss"] == pytest.approx((0.05 + 0.11 + 0.15 + 0.30) / 4)
    assert s["miss_same"] == pytest.approx((0.10 + 0.06 + 0.20 + 0.15) / 4)               # everyone at the 25% average
    assert s["mean"] == pytest.approx(0.2525) and s["mean_inside"] is True


@pytest.fixture
def card(risky):  # noqa: F811
    """LSU and Texas, with one LSU player already on the list when the forecast was made."""
    con, _, _ = risky
    was = [fc.fingerprint(2027, k, t) for k, t in kp._left(con, "cfbd_portal_next")]
    row = lambda t, share: {"id": t, "conference": "SEC", "known": 0, "share": share, "low": 0.0, "high": 0.6, "players": 2, "rank": 1}     # noqa: E731
    f = {"cycle": 2027, "made": "2026-12-25", "commit": "abc", "entries_through": "2026-12-22", "rules_set": "2026-12-29",
         "rules": {**fc.RULES, "top": 1, "top_pass": 1, "range_pass": 2}, "league": {"share": 0.2, "low": 0.1, "high": 0.3}, "backtest": [],
         "programs": [row("LSU", 0.3), row("Texas", 0.1)], "entries": was}

    def enter(k, last, origin, when, eligibility="Immediate"):
        con.execute("INSERT INTO cfbd_portal_next SELECT season, ?, ?, position, ?, NULL, ?, rating, stars, ? FROM cfbd_portal_next LIMIT 1",
                    [_name(k), last, origin, when, eligibility])
    return con, f, enter


def _last(con, k):
    return con.execute("SELECT lastName FROM cfbd_roster WHERE firstName = ?", [_name(k)]).fetchone()[0]


def test_new_means_not_on_the_list_then_whatever_the_date(card):
    con, f, enter = card
    by = lambda day: {r["id"]: r for r in fc.tables(con, f, dt.date(2027, 1, day))[fc.PROGRAMS]}      # noqa: E731
    assert by(5)["LSU"]["players"] == 0                                         # the one already on it isn't new
    enter(7, _last(con, 7), "LSU", "2026-12-10T00:00:00.000Z")                  # dated before the forecast, added since: new
    enter(8, _last(con, 8), "LSU", "2027-01-08T00:00:00.000Z")
    enter(9, _last(con, 9), "LSU", "2027-02-03T00:00:00.000Z")                  # after January 31: doesn't count
    assert by(20)["LSU"]["players"] == 2 and by(20)["LSU"]["actual"] is None    # one or two players: scored, never shown
    con.execute("UPDATE cfbd_portal_next SET eligibility = 'Withdrawn' WHERE firstName = ?", [_name(8)])
    assert by(20)["LSU"]["players"] == 1


def test_nothing_is_graded_before_the_window_closes(card):
    con, f, _ = card
    at = lambda *d: fc.tables(con, f, dt.date(*d))                              # noqa: E731
    before, early, final = at(2027, 1, 13), at(2027, 1, 14), at(2027, 2, 1)
    assert [t[fc.SUMMARY][0]["status"] for t in (before, early, final)] == ["open", "early", "final"]
    assert all(t["passed"] is None and t["value"] is None for t in before[fc.TESTS]) and before[fc.SUMMARY][0]["passed"] is None
    assert all(r["inside"] is None for r in before[fc.PROGRAMS]) and all(r["inside"] is not None for r in early[fc.PROGRAMS])
    assert all(t["passed"] is not None for t in final[fc.TESTS])


def test_the_final_grade_is_kept(card, tmp_path, monkeypatch):
    con, f, enter = card
    monkeypatch.setattr(fc, "frozen", lambda cycle: f)
    assert len(fc.export(con, out_dir=tmp_path, today=dt.date(2027, 1, 20))) == 3
    assert len(fc.export(con, out_dir=tmp_path, today=dt.date(2027, 2, 1))) == 3
    assert fc.export(con, out_dir=tmp_path, today=dt.date(2027, 2, 8)) == []


def test_the_frozen_forecast_is_the_one_published():
    f = fc.frozen(2027)
    assert f["rules"] == fc.RULES and len(f["programs"]) == 68 and len(set(f["entries"])) == len(f["entries"])
    assert all(len(e) == 12 and set(e) <= set("0123456789abcdef") for e in f["entries"])       # fingerprints, not names
    assert all(0 <= r["low"] <= r["share"] <= r["high"] <= 1 for r in f["programs"])
    assert np.mean([r["share"] for r in f["programs"]]) == pytest.approx(f["league"]["share"], abs=0.005)


def test_published_grades_hide_small_groups():
    path = config.DATA_DIR / "dashboard" / f"{fc.PROGRAMS}.json"
    if not path.exists():
        pytest.skip("no report card yet")
    known = {r["id"]: r["known"] for r in fc.frozen(2027)["programs"]}
    for r in json.loads(path.read_text()):
        if 0 < r["players"] < pl.MIN_PLAYERS or 0 < known[r["id"]] < pl.MIN_PLAYERS:
            assert r["actual"] is None, r["team"]
