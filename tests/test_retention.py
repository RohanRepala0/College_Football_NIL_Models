import json

import numpy as np
import pandas as pd
import pytest

from nilmodel import config
from nilmodel import ladder
from nilmodel import players as pl
from nilmodel import retention as kp
from nilmodel import risk


def _roster(rows, year=1):
    return pd.DataFrame([{"id": i, "firstName": f, "lastName": n, "team": t, "position": p, "year": year, "recruitIds": r}
                         for i, f, n, t, p, r in rows])


def _entry(first, last, origin, destination=None, season=2027, eligibility="Immediate"):
    return {"season": season, "firstName": first, "lastName": last, "position": "WR", "origin": origin, "destination": destination,
            "transferDate": f"{season - 1}-12-10T00:00:00.000Z", "rating": None, "stars": 3, "eligibility": eligibility}


def _name(k):
    return "Wide" + "abcdefghijklmnopqrst"[k]


@pytest.fixture
def season(con, monkeypatch):
    """Two SEC programs with ten receivers each; one record or first season per player decides who can come back."""
    pl._store(con, "cfbd_teams", pd.DataFrame({"school": ["LSU", "Texas", "Ohio"], "conference": ["SEC", "SEC", "Mid-American"]}))
    year = {k: 2024 for k in range(20)} | {0: 2023, 1: 2023, 2: 2023, 3: 2022, 4: 2021}
    now = [(f"w{k}", _name(k), "Receiver", "LSU" if k < 10 else "Texas", "WR", [] if k == 5 else [f"r{k}"]) for k in range(20)]
    pl._store(con, "cfbd_roster", _roster(now))
    # last season: w10 to w12 were at LSU and moved, x1 and x2 are gone, the rest were where they are now
    before = [(i, f, n, "LSU" if i in ("w10", "w11", "w12") else t, p, r) for i, f, n, t, p, r in now]
    before += [("x1", "Gone", "Pro", "LSU", "WR", ["rx1"]), ("x2", "Old", "Timer", "LSU", "WR", ["rx2"])]
    pl._store(con, "cfbd_roster_2025", _roster(before))
    pl._store(con, "cfbd_recruits", pd.DataFrame({"id": [f"r{k}" for k in range(20) if k != 5] + ["rx1", "rx2"], "rating": 0.9,
                                                  "year": [year[k] for k in range(20) if k != 5] + [2023, 2021],
                                                  "committedTo": ["Ohio" if k == 8 else "LSU" if k < 13 else "Texas" for k in range(20) if k != 5] + ["LSU", None]}))
    pl._store(con, "cfbd_recruits_2020", pd.DataFrame({"id": ["old"], "rating": [0.8], "year": [2020], "committedTo": ["LSU"]}))
    pl._store(con, "cfbd_first_seen", pd.DataFrame({"id": ["w5", "w0"], "season": [2022, 2024]}))
    pl._store(con, "cfbd_portal", pd.DataFrame([_entry(_name(10), "Receiver", "LSU", "Texas", 2026)]))
    for s in ("", "_2026"):
        ids = [f"w{k}" for k in range(20)] + ([] if s else ["x1", "x2"])
        pl._store(con, f"cfbd_usage{s}", pd.DataFrame({"id": ids, "usage.overall": np.linspace(0.3, 0.05, len(ids))}))
        pl._store(con, f"cfbd_ppa{s}", pd.DataFrame({"id": ids, "totalPPA.all": np.linspace(60, 1, len(ids))}))
        pl._store(con, f"cfbd_stats{s}", pd.DataFrame([{"playerId": "w0", "category": "receiving", "statType": "REC", "stat": "1"},
                                                            {"playerId": "lb", "category": "defensive", "statType": "TOT", "stat": "9"}]))
    pl._store(con, "cfbd_portal_past", pd.DataFrame([_entry(_name(k), "Receiver", "LSU", "Texas", 2026) for k in (10, 11, 12)]))
    pl._store(con, "cfbd_portal_next", pd.DataFrame([
        _entry(_name(6), "Receiver Jr.", "LSU"), _entry(_name(7), "Receiver", "LSU", eligibility="Withdrawn"),
        _entry(_name(3), "Receiver", "LSU")]))
    monkeypatch.setattr(kp, "_pay", lambda con, p: np.vstack([np.full(len(p), v) for v in (50_000.0, 100_000.0, 150_000.0)]))
    return con


def test_who_can_come_back(season):
    p = kp.players(season).set_index("id")
    assert p.loc["w0", "status"] == "back" and p.loc["w0", "fifth"]          # the 2023 record beats a later first sighting
    assert p.loc["w8", "status"] == "back" and not p.loc["w8", "fifth"]
    assert p.loc["w4", "status"] == "done"                                   # five years up
    assert p.loc["w5", "status"] == "done" and not p.loc["w5", "from_record"]  # no record: first seen on a 2022 roster
    assert p.loc["w6", "status"] == "portal" and p.loc["w7", "status"] == "back"      # withdrew, so still on the team
    assert p.loc["w3", "status"] == "portal"                                 # in the portal, whatever his year


def test_program_and_position_costs(season):
    t = kp.tables(season)
    lsu = next(r for r in t["retention_programs"] if r["team"] == "LSU")
    assert (lsu["players"], lsu["fifth_players"], lsu["portal"], lsu["done"]) == (6, 3, 2, 2)
    assert lsu["cost"] == 600_000 and lsu["fifth_cost"] == 300_000 and lsu["leaving_value"] == 400_000
    assert lsu["roster_value"] == lsu["cost"] + lsu["leaving_value"] and lsu["low"] < lsu["cost"] < lsu["high"]
    s = t["retention_summary"][0]
    assert s["programs"] == 2 and s["as_of"] == "2026-12-10" and s["fund"] == 22_500_000


def test_no_dollar_figure_for_one_or_two_players(season):
    season.execute("UPDATE cfbd_roster SET position = 'QB' WHERE id IN ('w8', 'w9')")
    t = kp.tables(season)
    qb = next(r for r in t["retention_groups"] if r["id"] == "LSU|Quarterback")
    assert qb["players"] == 2 and qb["cost"] is None and qb["low"] is None
    wr = next(r for r in t["retention_groups"] if r["id"] == "LSU|Wide Receiver")
    assert wr["players"] == 4 and wr["cost"] is None                         # or the program total would give the quarterbacks away
    names = {_name(k) for k in range(20)}
    text = json.dumps(t)
    assert not any(n in text for n in names) and '"w0"' not in text          # totals only, never a player


def test_check_scores_the_rule_on_last_cycle(season):
    c = kp.check(season)
    # last season at LSU with years left: w0 w1 w2 w6 w7 w8 w9 stayed, w10 w11 w12 left by the portal, x1 is gone
    assert c["portal_value"] == pytest.approx(3 / 18) and c["kept_value"] == pytest.approx(14 / 15)
    assert c["portal_value"] + c["stayed_value"] + c["other_value"] == pytest.approx(1)


def test_a_default_class_year_is_ignored(season):
    """When nearly every roster row says first-year, one stray fourth-year must not outrank his whole position."""
    for k in range(30):
        season.execute("INSERT INTO cfbd_roster SELECT 'z' || ?, firstName, lastName || ?, team, position, year, recruitIds FROM cfbd_roster WHERE id = 'w19'",
                       [k, "abcdefghijklmnopqrstuvwxyzABCD"[k]])
    season.execute("UPDATE cfbd_roster SET year = 4 WHERE id = 'w19'")
    f = pl.base_frame(season, "a4", usage="cfbd_usage_2026", ppa="cfbd_ppa_2026", stats="cfbd_stats_2026")
    assert f.experience.isna().all() and (f.experience_z == 0).all()



def test_a_withheld_position_takes_a_second_one_with_it():
    g = lambda name, n, cost: {"group": name, "players": n, "cost": cost, "low": cost, "high": cost}      # noqa: E731
    rows = [g("Quarterback", 1, None), g("Running Back", 5, 700_000), g("Tight End", 4, 600_000), g(pl.OTHER, 6, 100_000)]
    kp._protect(rows)
    assert [r["cost"] for r in rows] == [None, 700_000, None, 100_000]
    full = [g("Quarterback", 3, 900_000), g("Tight End", 4, 600_000)]
    kp._protect(full)
    assert all(r["cost"] for r in full)


def test_published_files_never_price_one_or_two_players():
    root = config.DATA_DIR / "dashboard"
    programs = {r["team"]: r for r in json.loads((root / "retention_programs.json").read_text())}
    for name, field in (("retention_groups", "cost"), ("roster_groups", "market")):
        rows = json.loads((root / f"{name}.json").read_text())
        assert not [r["id"] for r in rows if r[field] and r["players"] < pl.MIN_PLAYERS], name
    hidden = {}
    for r in json.loads((root / "retention_groups.json").read_text()):
        if r["cost"] is None:
            hidden.setdefault(r["team"], []).append(r["players"])
    assert all(len(v) >= 2 and sum(v) >= pl.MIN_PLAYERS for v in hidden.values()) and len(programs) == 68


# ---- seasons left (ladder)

def _steps(t, team):
    return {r["left"]: r for r in t["ladder_steps"] if r["team"] == team}


def test_each_player_sits_on_one_step_and_the_steps_add_up(season):
    t = ladder.tables(season)
    lsu, texas = _steps(t, "LSU"), _steps(t, "Texas")
    # 2021, 2022 and first seen in 2022: none left; 2023: one; 2024: two
    assert [lsu[k]["players"] for k in range(4)] == [3, 3, 4, 0]
    assert [lsu[k]["share"] for k in range(4)] == [0.3, 0.3, 0.4, 0.0] and lsu[1]["low"] <= lsu[1]["share"] <= lsu[1]["high"]
    assert texas[2]["players"] == 10 and texas[2]["share"] == 1.0


def test_a_transfer_is_known_from_the_portal_or_his_recruiting_record(season):
    p = ladder.players(season).set_index("id")
    assert p.loc["w10", "transfer"] and p.loc["w10", "by_portal"]
    assert p.loc["w8", "transfer"] and not p.loc["w8", "by_portal"]           # signed with Ohio, before the portal cycles on file
    assert not p.loc["w0", "transfer"] and not p.loc["w5", "transfer"]        # no record and no entry: not called a transfer
    by = {r["team"]: r for r in ladder.tables(season)["ladder_programs"]}
    assert by["Texas"]["transfers"] == 3 and by["Texas"]["transfer_share"] == pytest.approx(0.3)
    assert by["LSU"]["transfers"] == 1 and by["LSU"]["transfer_share"] is None  # one player's share of a known total is his price


def test_a_step_with_two_players_has_no_share_and_takes_another_with_it(season):
    season.execute("UPDATE cfbd_recruits SET year = 2024 WHERE id = 'r3'")
    lsu = _steps(ladder.tables(season), "LSU")
    assert lsu[0]["players"] == 2 and lsu[0]["share"] is None and lsu[0]["high"] is None
    assert lsu[1]["share"] is None and lsu[2]["share"] is not None            # or the rest would give the first away


def test_published_steps_are_whole_rosters_without_names_or_small_shares():
    root = config.DATA_DIR / "dashboard"
    steps, programs = (json.loads((root / f"ladder_{n}.json").read_text()) for n in ("steps", "programs"))
    by = {}
    for r in steps:
        assert set(r) == {"id", "team", "conference", "left", "step", "players", "transfers", "share", "low", "high"}
        assert r["share"] is None or r["players"] == 0 or r["players"] >= pl.MIN_PLAYERS, r["id"]
        by.setdefault(r["team"], []).append(r)
    assert len(by) == len(programs) == 68
    for p in programs:
        rows = by[p["team"]]
        hidden = [r["players"] for r in rows if r["share"] is None]
        assert len(rows) == 4 and sum(r["players"] for r in rows) == p["players"] and sum(r["transfers"] for r in rows) == p["transfers"]
        assert (len(hidden) >= 2 and sum(hidden) >= pl.MIN_PLAYERS) if hidden else sum(r["share"] for r in rows) == pytest.approx(1, abs=0.003)
        assert p["transfer_share"] is None or min(p["transfers"], p["players"] - p["transfers"]) >= pl.MIN_PLAYERS


# ---- risk of leaving

@pytest.fixture
def risky(season, tmp_path):
    """The same two programs with a season's results, a new head coach at LSU, and a model that only knows coaches and records."""
    game = lambda h, a, x, y, kind="regular", done=True: {"seasonType": kind, "completed": done, "homeTeam": h, "awayTeam": a, "homePoints": x, "awayPoints": y}      # noqa: E731
    pl._store(season, "cfbd_games_2026", pd.DataFrame([game("LSU", "Texas", 10, 20), game("Texas", "Ohio", 30, 3), game("LSU", "Ohio", 21, 7),
                                                       game("LSU", "Ohio", 0, 50, "postseason"), game("Ohio", "LSU", 0, 0, done=False)]))
    coaches = tmp_path / "coaches.csv"
    coaches.write_text("cycle,team,source\n2026,Texas,x\n2027,LSU,x\n")
    fitted = {"coef": {"intercept": -1.0, **dict.fromkeys(risk.FEATURES, 0.0), "new_coach": 0.5, "record": -1.0},
              "tests": [{"entered": e, "corr_total": c, "corr_more": 0.4, "miss_total": 0.07} for e, c in ((0.2, 0.7), (0.3, 0.8))]}
    return season, coaches, fitted


def test_what_is_left_of_a_players_chance():
    p, none = np.array([0.2, 0.4, 0.6, 0.8]), np.zeros(4, bool)
    assert risk.remaining(p, none) == pytest.approx(p)                        # nobody has left: the full chance
    one = risk.remaining(p, np.array([True, False, False, False]))
    assert one[0] == 0 and (one[1:] < p[1:]).all() and (np.diff(one[1:]) > 0).all()     # half of two expected entries are in
    assert one[1] == pytest.approx(0.4 * 0.5 / (1 - 0.4 * 0.5))
    assert risk.remaining(p, np.array([True, True, False, False])) == pytest.approx(0)  # as many as expected: nothing more to come


def test_the_model_reads_only_what_is_known_in_december(risky):
    con, coaches, _ = risky
    p = risk.players(con, coaches=coaches).set_index("id")
    assert set(p[p.team == "LSU"].index) == {"w0", "w1", "w2", "w6", "w7", "w8", "w9"}  # five years up: w3, w4 and w5 can't return
    assert p.loc["w6", "gone"] and not p.loc["w7", "gone"]                    # withdrew, so still on the team
    assert p.loc["w0", "record"] == 0 and p.loc["w12", "record"] == 0.5       # 1-1 and 2-0: no bowl, no unplayed game
    assert p.loc["w0", "new_coach"] == 1 and p.loc["w12", "new_coach"] == 0   # Texas changed a year earlier
    assert p.loc["w12", "transfer"] == 1 and p.loc["w0", "transfer"] == 0


def test_program_risk_adds_up_and_hides_one_or_two_players(risky):
    con, coaches, fitted = risky
    by = lambda: {r["team"]: r for r in risk.tables(con, fitted=fitted, coaches=coaches)["risk_programs"]}      # noqa: E731
    lsu, texas = by()["LSU"], by()["Texas"]
    assert lsu["portal_players"] == 1 and lsu["portal_share"] is None and lsu["total_share"] is None and lsu["total_rank"] is None
    assert lsu["more_share"] > texas["more_share"] and lsu["more_rank"] == 1 and lsu["more_low"] <= lsu["more_share"] <= lsu["more_high"]
    assert lsu["from_coach"] > 0 and texas["from_coach"] == 0 and texas["from_record"] < 0 and (lsu["wins"], lsu["losses"]) == (1, 1)
    base = risk.tables(con, fitted=fitted, coaches=coaches)["risk_summary"][0]["base_share"]
    for r in (lsu, texas):
        assert base + r["from_coach"] + r["from_record"] + r["from_roster"] == pytest.approx(r["full_share"])
    con.execute("DELETE FROM cfbd_portal_next WHERE firstName = ?", [_name(3)])          # leaves three whose years are up
    for k in (8, 9):
        con.execute("INSERT INTO cfbd_portal_next SELECT season, ?, lastName, position, origin, destination, transferDate, rating, stars, eligibility "
                    "FROM cfbd_portal_next WHERE firstName = ?", [_name(k), _name(6)])
    con.execute("UPDATE cfbd_portal_next SET lastName = 'Receiver'")
    lsu = by()["LSU"]
    assert lsu["portal_players"] == 3 and lsu["portal_share"] == pytest.approx(3 / 7, abs=0.01) and lsu["total_share"] >= lsu["portal_share"]


def test_the_fit_finds_a_planted_effect():
    rng = np.random.default_rng(0)
    x = np.column_stack([np.ones(4000), rng.normal(size=4000), rng.normal(size=4000)])
    b = risk._fit(x, (rng.random(4000) < 1 / (1 + np.exp(1 - 0.8 * x[:, 1]))).astype(float))
    assert b == pytest.approx([-1, 0.8, 0], abs=0.12)


def test_published_risk_is_by_program_only():
    root = config.DATA_DIR / "dashboard"
    rows = json.loads((root / "risk_programs.json").read_text())
    assert len(rows) == 68 and set(risk.model()["coef"]) == {"intercept", *risk.FEATURES}
    for r in rows:
        if 0 < r["portal_players"] < pl.MIN_PLAYERS:
            assert r["portal_share"] is None and r["total_share"] is None and r["total_rank"] is None, r["team"]
        assert 0 <= r["more_low"] <= r["more_share"] <= r["more_high"] <= 1 and not {"name", "player"} & set(r)
    known = {r["team"] for r in rows}
    d = pd.read_csv(risk.COACHES)
    assert set(d.team) <= known and not d.duplicated(["cycle", "team"]).any()
