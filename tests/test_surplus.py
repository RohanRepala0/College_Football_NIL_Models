import numpy as np
import pandas as pd
import pytest

from nilmodel import surplus as su


def test_quality_counts_starters_above_national_replacement():
    frame = pd.DataFrame({"team": ["A", "A", "B", "B"], "group": "Quarterback"})
    score = pd.Series([2.0, 1.0, 0.5, -1.0])
    q, contrib = su.quality(frame, score, {"Quarterback": 1})
    # replacement = the best score outside the 2 starter slots nationally = 0.5;
    # A's backup counts at rotation weight
    assert contrib.tolist() == pytest.approx([1.5, su.ROTATION * 0.5, 0.0, 0.0])
    assert q.loc["A", "Quarterback"] == pytest.approx(1.5 + su.ROTATION * 0.5) and q.loc["B", "Quarterback"] == 0


def test_fit_unit_recovers_non_negative_weights():
    rng = np.random.default_rng(0)
    q = pd.DataFrame(rng.random((120, 3)), columns=["a", "b", "c"])
    y = pd.Series(5 + 3 * q.a + 1 * q.b + 0 * q.c + rng.normal(0, 0.05, 120))
    beta, b0, r2 = su.fit_unit(q, y)
    assert beta["a"] == pytest.approx(3, abs=0.1) and beta["b"] == pytest.approx(1, abs=0.1)
    assert beta["c"] >= 0 and r2 > 0.95


def test_learned_weights_follow_what_drives_team_results():
    rng = np.random.default_rng(1)
    teams = [f"T{i}" for i in range(80)]
    rows = []
    for t in teams:
        for _ in range(4):
            rows.append({"team": t, "group": "Linebacker", "has_production": True, "production_z": rng.standard_normal(),
                         "rating_z": rng.standard_normal(), "experience_z": rng.standard_normal()})
    f = pd.DataFrame(rows)
    top = f.sort_values("production_z", ascending=False).groupby("team").head(3)
    targets = pd.DataFrame({"defense": top.groupby("team").production_z.sum()})
    for unit in ("offense", "special_teams", "overall"):
        targets[unit] = 0.0
    saved = su.UNITS
    su.UNITS = {"defense": {"Linebacker": 3}}
    try:
        grid = su.learn_weights(f, targets)
    finally:
        su.UNITS = saved
    best = grid[~grid.prior].sort_values("cv_r2", ascending=False).iloc[0]
    assert best.production >= 0.8


def test_this_seasons_pull_leaves_bowls_out(con, monkeypatch):
    import json
    from datetime import datetime, timezone
    from types import SimpleNamespace

    from nilmodel import players as pl

    stat = lambda n: {"playerId": "1", "category": "rushing", "statType": "CAR", "stat": n}      # noqa: E731
    replies = {"/ratings/sp": [{"team": "Georgia", "rating": 30.0}], "/player/usage": [{"id": "1", "usage": {"overall": 0.2}}],
               "/ppa/players/season": [{"id": "1", "totalPPA": {"all": 50.0}, "averagePPA": {"all": 0.5}}],
               "/ppa/players/games": [{"id": "1", "averagePPA": {"all": 1.0}}],
               ("/stats/player/season", "regular"): [stat("80")], ("/stats/player/season", "postseason"): [stat("20")]}

    def snap(self, path, fresh=False, **params):
        assert params["year"] == 2026
        found = replies.get(path) or replies[path, params["seasonType"]]
        return SimpleNamespace(body=json.dumps(found).encode(), fetched_at=datetime(2027, 1, 5, tzinfo=timezone.utc))

    monkeypatch.setattr(pl.CFBD, "snap", snap)
    su.pull_season(con, None, 2026)
    assert con.execute("SELECT stat FROM cfbd_stats_2026").fetchall() == [("80",)]
    assert con.execute('SELECT "totalPPA.all" FROM cfbd_ppa_2026').fetchall()[0][0] == pytest.approx(50 - 20 * 1.0)
