import json
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from nilmodel import benchmark as bm
from nilmodel import csc
from nilmodel import extend as ex
from nilmodel import players as pl


def _load(con, tables):
    for name, df in tables.items():
        pl._store(con, name, df)


def test_features_join_recruits_portal_and_defense(con):
    _load(con, {
        "cfbd_teams": pd.DataFrame({"school": ["Georgia", "Notre Dame", "Toledo"], "conference": ["SEC", "FBS Independents", "MAC"]}),
        "cfbd_roster": pd.DataFrame({
            "id": ["1", "2", "3", "4", "5"], "firstName": ["A", "B", "C", "D", "E"],
            "lastName": ["One", "Two", "Three", "Four", "Five"], "team": ["Georgia", "Georgia", "Notre Dame", "Georgia", "Toledo"],
            "position": ["LB", "LB", "EDGE", "QB", "LB"], "year": [3, 1, 4, 2, 3],
            "recruitIds": [["r1"], [], ["r3"], [], []]}),
        "cfbd_recruits": pd.DataFrame({"id": ["r1", "r3"], "rating": [0.95, 0.88]}),
        "cfbd_portal": pd.DataFrame({"firstName": ["D"], "lastName": ["Four"], "destination": ["Georgia"],
                                     "rating": [None], "stars": [4]}),
        "cfbd_usage": pd.DataFrame({"id": ["4"], "usage.overall": [0.3]}),
        "cfbd_ppa": pd.DataFrame({"id": ["4"], "totalPPA.all": [55.0]}),
        "cfbd_stats": pd.DataFrame({"playerId": ["1", "1", "2", "3"], "category": ["defensive", "defensive", "defensive", "interceptions"],
                                    "statType": ["TOT", "SACKS", "TOT", "INT"], "stat": ["60", "4", "10", "2"]}),
    })
    f = pl.features(con).set_index("id")
    assert set(f.index) == {"1", "2", "3", "4"}                        # Toledo is not A4; Notre Dame is
    assert f.loc["3", "group"] == "Defensive Lineman" and f.loc["4", "group"] == "Quarterback"
    assert f.loc["1", "rating"] == 0.95 and f.loc["4", "rating"] == pl.STAR_RATING[4] and bool(f.loc["4", "transfer"])
    assert f.loc["1", "defense"] == 60 + 3 * 4 and f.loc["2", "defense"] == 10   # no interception row counts as 0
    assert f.loc["1", "score"] > f.loc["2", "score"]



def _season(pid, plays, average, usage, touches, bowl=None):
    """One player's responses: his season, and a bowl as (plays' average, touches)."""
    row = {"id": pid, "team": "Georgia"}
    stat = lambda n: {"playerId": pid, "category": "rushing", "statType": "CAR", "stat": str(n)}       # noqa: E731
    return ([{**row, "usage": {"overall": usage}}], [{**row, "totalPPA": {"all": plays * average}, "averagePPA": {"all": average}}],
            [{**row, "averagePPA": {"all": bowl[0]}}] if bowl else [], [stat(touches)] if touches else [], [stat(bowl[1])] if bowl else [])


def _without(*players):
    usage, ppa = pl.without_bowls(*(sum(part, []) for part in zip(*players)))
    return usage.set_index("id")["usage.overall"], ppa.set_index("id")["totalPPA.all"]


def test_bowls_come_out_of_usage_and_points_added():
    # a back with 120 plays for 60 points in the 12 games of a regular season, then 30 plays for 45 points in a bowl
    team = 12 * pl.GAME_PLAYS
    back = _season("bowl", 150, 105 / 150, 150 / (team + pl.GAME_PLAYS), 120, (1.5, 30))
    same = _season("home", 120, 0.5, 120 / team, 120)
    usage, ppa = _without(back, same)
    assert ppa["bowl"] == pytest.approx(60) and ppa["home"] == pytest.approx(60)      # the same regular season counts the same
    assert usage["bowl"] == pytest.approx(120 / team) and usage["home"] == pytest.approx(120 / team)


def test_a_season_without_bowls_yet_is_left_alone():
    usage, ppa = _without(_season("a", 100, 0.4, 0.2, 90), _season("b", 10, 0.01, 0.02, 8))
    assert usage.to_dict() == {"a": 0.2, "b": 0.02} and ppa["a"] == pytest.approx(40) and ppa["b"] == pytest.approx(0.1)


def test_a_player_who_only_played_in_a_bowl_has_no_production():
    usage, ppa = _without(_season("regular", 100, 0.4, 0.2, 90), _season("bowl only", 12, 0.9, 0.18, 0, (0.9, 10)))
    assert list(usage.index) == list(ppa.index) == ["regular"]


def test_a_bowl_missing_from_the_game_log_costs_his_season_average():
    usage, ppa, _, regular, bowls = _season("a", 100, 0.4, 0.1, 80, (9.9, 20))
    _, out = pl.without_bowls(usage, ppa, [], regular, bowls)
    assert out["totalPPA.all"].tolist() == pytest.approx([40 * 0.8])


def test_production_never_mixes_copies_pulled_apart():
    """A December total less January's bowls would take out games it never held."""
    now, parts, calls = datetime(2027, 1, 5, tzinfo=timezone.utc), _season("a", 100, 0.4, 0.2, 90), []

    class Api:
        def __init__(self, ages):
            self.ages = ages

        def snap(self, path, fresh=False, **params):
            calls.append((path, params.get("seasonType"), fresh))
            k = ["/player/usage", "/ppa/players/season", "/ppa/players/games", "/stats/player/season"].index(path) + (params.get("seasonType") == "postseason" and path.startswith("/stats"))
            return SimpleNamespace(body=json.dumps(parts[k]).encode(), fetched_at=now if fresh else now - self.ages[k])

    day = timedelta(days=1)
    pl.production(Api([day] * 5), 2026)
    assert len(calls) == 5 and not any(fresh for *_, fresh in calls)                  # one pull's copies are reused
    calls.clear()
    usage, ppa, stats = pl.production(Api([13 * day, 13 * day, timedelta(0), timedelta(0), timedelta(0)]), 2026)
    assert len(calls) == 10 and all(fresh for *_, fresh in calls[5:])
    assert ("/stats/player/season", "regular", True) in calls and len(usage) == len(ppa) == len(stats) == 1


def test_a_pasted_key_loses_its_line_break(monkeypatch, tmp_path):
    from nilmodel import config

    monkeypatch.setattr(config, "ROOT", tmp_path)
    monkeypatch.setenv("CFBD_API_KEY", " key\n")
    assert config.secret("CFBD_API_KEY") == "key"
    monkeypatch.setenv("CFBD_API_KEY", "\n")
    assert config.secret("CFBD_API_KEY") is None


REAL = sorted(csc.ARCHIVE_DIR.glob("*_2026-10-30_*.json.gz"))


@pytest.mark.skipif(len(REAL) != 2, reason="the 2026-10-30 releases are not on disk")
def test_roster_values_add_up_and_bracket(con):
    csc.ingest_archive(con, csc.ARCHIVE_DIR)
    curve = bm.find(bm.curves(con.execute("SELECT * FROM csc_latest").df())[0], "revenue_share", "Football", "Quarterback", "A4")
    t = {"Quarterback": ex.Transport(curve)}
    rng = np.random.default_rng(0)
    players = pd.DataFrame({"id": [str(i) for i in range(60)], "group": "Quarterback", "team": rng.choice(["A", "B", "C"], 60),
                            "conference": "SEC", "score": rng.standard_normal(60)})
    table, per_player = pl.roster_values(players, t, draws=100)
    assert (table.low <= table.value).all() and (table.value <= table.high).all()
    assert table.players.sum() == 60 and len(per_player) == 60
    full = t["Quarterback"].pay(rng.standard_normal(60)).sum()           # any ranking spends the same total
    assert table.value.sum() == pytest.approx(full, rel=0.1)


def test_position_groups_cover_the_csc_groups():
    assert set(pl.POSITION_GROUPS.values()) | {"Position Unspecified"} == set(csc.FOOTBALL_POSITIONS)
