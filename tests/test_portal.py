import json

import pandas as pd
import pytest

from nilmodel import players as pl
from nilmodel import portal as pt


def _roster(rows):
    """(id, first, last, team, position) rows as a CFBD roster table."""
    return pd.DataFrame([{"id": i, "firstName": f, "lastName": n, "team": t, "position": p, "year": 1, "recruitIds": [f"r{i}"]}
                         for i, f, n, t, p in rows])


def _entry(first, last, origin, destination=None, season=2027, position="WR", eligibility="Immediate", stars=3, when="2026-12-10T00:00:00.000Z"):
    return {"season": season, "firstName": first, "lastName": last, "position": position, "origin": origin, "destination": destination,
            "transferDate": when, "rating": None, "stars": stars, "eligibility": eligibility}


def _season(con, suffix, usage):
    """Usage, expected points and an empty-but-typed stat table for one season; {player id: usage}."""
    pl._store(con, f"cfbd_usage{suffix}", pd.DataFrame([{"id": i, "usage.overall": u} for i, u in usage.items()]))
    pl._store(con, f"cfbd_ppa{suffix}", pd.DataFrame([{"id": i, "totalPPA.all": u * 100} for i, u in usage.items()]))
    pl._store(con, f"cfbd_stats{suffix}", pd.DataFrame(
        [{"playerId": i, "category": "receiving", "statType": s, "stat": str(v)} for i, u in usage.items()
         for s, v in (("REC", round(u * 200)), ("YDS", round(u * 2500)), ("TD", 1))]
        + [{"playerId": "lb1", "category": "defensive", "statType": "TOT", "stat": "30"},
           {"playerId": "lb2", "category": "defensive", "statType": "TOT", "stat": "10"}]))


@pytest.fixture
def season(con):
    """Two A4 programs, one from the rest of FBS and one from below; nine receivers and two linebackers."""
    pl._store(con, "cfbd_teams", pd.DataFrame({"school": ["LSU", "Ohio State", "Ohio"], "conference": ["SEC", "Big Ten", "Mid-American"]}))
    wr = [(f"w{k}", f"Wide{'abcdefghi'[k]}", "Receiver", t, "WR") for k, t in enumerate(["LSU"] * 3 + ["Ohio State"] * 3 + ["Ohio"] * 3)]
    lb = [("lb1", "Line", "Backer II", "LSU", "LB"), ("lb2", "Other", "Backer", "LSU", "LB")]
    pl._store(con, "cfbd_roster", _roster(wr + lb))
    before = [(i, f, n, "Ohio" if i == "w0" else t, p) for i, f, n, t, p in wr]      # w0 moved up from Ohio to LSU
    pl._store(con, "cfbd_roster_2025", _roster(before + lb))
    pl._store(con, "cfbd_recruits", pd.DataFrame({"id": ["rw0", "rlb1"], "rating": [0.9, 0.8], "year": [2023, 2022]}))
    pl._store(con, "cfbd_portal", pd.DataFrame([_entry("Widea", "Receiver", "Ohio", "LSU", 2026)]))
    _season(con, "", {"w0": 0.30, "w1": 0.29, "w3": 0.28, "w2": 0.10, "w4": 0.09, "w5": 0.08, "w6": 0.07, "w7": 0.06, "w8": 0.05})
    _season(con, "_2026", {"w1": 0.30, "w0": 0.10, "w2": 0.10, "w3": 0.25, "w4": 0.09, "w5": 0.08, "w6": 0.24, "w7": 0.06, "w8": 0.05})
    pl._store(con, "cfbd_portal_past", pd.DataFrame([
        _entry("Widea", "Receiver", "Ohio", "LSU", 2026), _entry("Gone", "Down", "LSU", "Montana", 2026),
        _entry("Still", "Looking", "Ohio State", None, 2026), _entry("Came", "Back", "LSU", None, 2026, eligibility="Withdrawn"),
        _entry("Sideways", "Move", "LSU", "Ohio State", 2026)]))
    pl._store(con, "cfbd_portal_next", pd.DataFrame([
        _entry("Widea", "Receiver Jr.", "LSU"), _entry("Widea", "Receiver", "LSU", when="2026-12-01T00:00:00.000Z"),
        _entry("Line", "Backer", "LSU", position="LB"), _entry("Wideg", "Receiver", "Ohio", "LSU"),
        _entry("Small", "School", "Montana"), _entry("No", "Match", "Ohio State", position="ATH")]))
    return con


def test_name_key_ignores_suffixes_accents_and_punctuation():
    assert pt.name_key("Rueben", "Owens II") == pt.name_key("Rueben", "Owens") == "rueben owens"
    assert pt.name_key("D'André", "Smith-Jones Jr.") == "dandre smith jones"


def test_entries_join_the_roster_and_flag_earlier_moves(season):
    e = pt.entries(season).set_index("key")
    assert e.index.is_unique and e.loc["widea receiver", "transferDate"].startswith("2026-12-10")     # the later report stands
    assert e.loc["widea receiver", "id"] == "w0" and e.loc["widea receiver", "moved_before"] == 2026
    assert e.loc["line backer", "id"] == "lb1" and pd.isna(e.loc["line backer", "moved_before"])       # 'Backer II' on the roster
    assert e.loc["wideg receiver", "level"] == "Non-A4 FBS" and e.loc["wideg receiver", "percentile"] > pt.TOP_THIRD
    assert pd.isna(e.loc["no match", "percentile"]) and e.loc["small school", "level"] == "Below FBS"


def test_last_cycle_outcomes_by_level(season):
    out = pt.last_cycle(season).set_index("key").outcome
    assert out.to_dict() == {"widea receiver": "up", "gone down": "down", "still looking": "none", "came back": "stayed", "sideways move": "same"}


def test_carry_over_follows_players_by_id_and_counts_everyone(season):
    c = pt.carry_over(season).set_index("id")
    assert set(c.index) == {"lb1", "w0", "w1", "w3"}                # last season's top thirds
    assert c.loc["w0", "move"] == "up" and not c.loc["w0", "again"]
    assert c.loc["w1", "move"] == "stayed" and c.loc["w1", "again"]


def test_carry_over_counts_no_statistics_as_not_repeated(season):
    season.execute("DELETE FROM cfbd_usage_2026 WHERE id = 'w1'")
    season.execute("DELETE FROM cfbd_ppa_2026 WHERE id = 'w1'")
    assert not pt.carry_over(season).set_index("id").loc["w1", "again"]


def test_quality_counts_matches_among_fbs_entries(season):
    q = pt.quality(season)
    assert q["entries"] == 4 and q["matched"] == pytest.approx(3 / 4)      # "No Match" is on no roster
    assert q["stayed"] == 3 and q["stayed_again"] == 1.0


def test_tables_show_facts_and_never_a_pay_figure(season, tmp_path):
    t = pt.tables(season)
    rows = {r["name"]: r for r in t["portal"]}
    assert "Small School" not in rows and len(rows) == 4            # FBS origins only
    me = rows["Widea Receiver Jr."]
    assert me["class"] == 2023 and "20 catches" in me["line"] and me["destination"] is None
    allowed = {"id", "name", "group", "position", "origin", "conference", "level", "class", "stars", "production", "line", "moved_before",
               "reported", "destination"}
    assert all(set(r) == allowed for r in t["portal"])
    lsu = next(r for r in t["portal_programs"] if r["team"] == "LSU")
    assert lsu["out"] == 2 and lsu["in"] == 1 and lsu["last_out"] == 2 and lsu["last_in"] == 1
    assert lsu["offense_out"] == pytest.approx(0.10 / 0.50, abs=1e-3) and lsu["tackles_out"] == pytest.approx(30 / 40, abs=1e-3)
    assert all(r["share"] is None for r in t["portal_carry"] if r["players"] < pt.MIN_GROUP)
    everyone = next(r for r in t["portal_groups"] if r["group"] == "All positions")
    assert everyone["moved_before"] == 1 and everyone["latest"] == "2026-12-10"


def test_export_keeps_named_players_out_of_the_public_files(season, tmp_path):
    names = [r["name"] for r in pt.tables(season)["portal"]]
    paths = pt.export(season, out_dir=tmp_path / "public", private_dir=tmp_path / "private")
    for p in paths:
        assert json.loads(p.read_text()) and "NaN" not in p.read_text()      # strict JSON: no NaN
    assert [p.name for p in paths if p.parent.name == "private"] == ["portal.json"]
    public = "".join(p.read_text() for p in (tmp_path / "public").iterdir())
    assert names and not any(n in public for n in names)
