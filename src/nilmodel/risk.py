"""Risk of leaving: how much of each A4 roster's value could still enter the transfer portal this cycle.

A logistic model of who enters the portal, fit on the last two cycles (2024 rosters into the 2025 cycle, 2025 rosters
into the 2026 cycle) and scored on this season's players with eligibility left. It uses what a staff would know in
December: seasons left, whether he already transferred once, a new head coach, the team's record before the bowls,
his place at his position on this season's production, his recruiting rating, and whether he plays quarterback.

Players already in the portal count as gone. The rest carry what is left of their chance. This cycle's entries are
being reported weeks earlier than last cycle's, so the calendar can't say how much is still to come. Instead the
model takes last cycle's rate as the size of a full cycle: if a share F of the entries it expects have been
reported, a player with chance p who is still on the team has p(1 - F) / (1 - pF) left. As entries come in, F rises and
the remainder shrinks to nothing.

It is a program-level tool. Tested on the cycle it wasn't fit on, it tells programs apart; it barely tells players
apart, so no player's chance leaves this module. The ranges come from three sources: each program can run hotter or
colder than the model (PROGRAM_SHOCK), the cycle can be bigger or smaller than the last (CYCLE_SHOCK), and pay itself
is uncertain. The first two were sized so that about 80% of programs fell inside the middle 80% in both test cycles.

Two things it can't do. A fifth-year player had often run out of eligibility under the old rule, so players with one
season left are missing from the fit and are treated like those with two or three. And it covers the portal only:
players also leave for the draft or stop playing (`retention.check` measures that).

Values are as in `retention`: the CSC's A4 football revenue-share rates at his rank on this season's production.
What the portal has taken so far is a price when it covers only a player or two, so those shares are withheld, and with
them the total and its rank.

`fit` needs older seasons (`pull`) and runs once a year; its coefficients and test results are kept in
data/players/risk_model.json, which is all the weekly job reads. New head coaches are listed by hand in
data/players/coach_changes.csv, because no feed on file has a hire until he has coached a game.
"""

from __future__ import annotations

import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from scipy.optimize import minimize

from . import config
from . import ladder
from . import players as pl
from . import retention as kp
from .fetch import Fetcher

FEATURES = ["four_left", "transfer", "new_coach", "record", "place", "place_sq", "rating", "quarterback"]
RIDGE = 2.0
PROGRAM_SHOCK, CYCLE_SHOCK = 0.3, 0.2          # standard deviations on the log-odds scale
DRAWS = 1000
MIDWAY = 0.28                                   # the share of a cycle's entries in at which `fit` tests the remainder
MODEL = config.DATA_DIR / "players" / "risk_model.json"
COACHES = config.DATA_DIR / "players" / "coach_changes.csv"


def pull(con: duckdb.DuckDBPyConnection, fetcher: Fetcher, season: int = 2026) -> dict:
    """What `fit` needs beyond the weekly tables: the roster and production of the season before last, one older
    recruiting class, and two seasons of records (7 calls, once)."""
    api = pl.CFBD(fetcher, config.secret("CFBD_API_KEY") or "")
    y = season - 2
    text = lambda d: d.astype({c: str for c in d if d[c].dtype == object and c != "recruitIds"})        # noqa: E731
    roster = pd.DataFrame(api.get("/roster", False, year=y))
    roster["recruitIds"] = roster.recruitIds.map(lambda v: [str(x) for x in v] if isinstance(v, list) else [])
    records = [{"season": s, "team": r["team"], "wins": r["regularSeason"]["wins"], "games": r["regularSeason"]["games"]}
               for s in (y, y + 1) for r in api.get("/records", False, year=s)]
    return {t: pl._store(con, t, text(df)) for t, df in {
        f"cfbd_roster_{y}": roster, f"cfbd_usage_{y}": pd.json_normalize(api.get("/player/usage", False, year=y)),
        f"cfbd_ppa_{y}": pd.json_normalize(api.get("/ppa/players/season", False, year=y)),
        f"cfbd_stats_{y}": pd.DataFrame(api.get("/stats/player/season", False, year=y)),
        f"cfbd_recruits_{y - kp.YEARS}": pd.DataFrame(api.get("/recruiting/players", False, year=y - kp.YEARS)),
        "cfbd_records": pd.DataFrame(records)}.items()}


def records(con: duckdb.DuckDBPyConnection, season: int, current: int = 2026) -> dict[str, tuple[int, int]]:
    """(wins, games) before the bowls, conference title games included."""
    if season != current:
        return {t: (int(w), int(n)) for t, w, n in con.execute("SELECT team, wins, games FROM cfbd_records WHERE season = ?", [season]).fetchall()}
    rows = con.execute(f"""
        SELECT team, sum(CASE WHEN us > them THEN 1 ELSE 0 END), count(*) FROM (
            SELECT homeTeam AS team, homePoints AS us, awayPoints AS them FROM cfbd_games_{current} WHERE seasonType = 'regular' AND completed
            UNION ALL SELECT awayTeam, awayPoints, homePoints FROM cfbd_games_{current} WHERE seasonType = 'regular' AND completed)
        GROUP BY team""").fetchall()
    return {t: (int(w), int(n)) for t, w, n in rows}


def new_coaches(cycle: int, path: Path | None = None) -> set[str]:
    d = pd.read_csv(path or COACHES)
    return set(d[d.cycle == cycle].team)


def players(con: duckdb.DuckDBPyConnection, season: int = 2026, current: int = 2026, coaches: Path | None = None) -> pd.DataFrame:
    """One season's A4 players with eligibility left after it: the features, and whether each has entered the portal since."""
    p = kp._frame(con, season, current)
    p["left"] = p.enrolled + kp.YEARS - 1 - season
    p["place"] = p.groupby("group").score.rank(pct=True) - 0.5
    p = p.drop(columns=["transfer"]).join(ladder.transferred(con, p, current, season))
    p = p[p.left >= 1].reset_index(drop=True)
    gone = kp._left(con, "cfbd_portal_next") if season == current else kp._left(con, "cfbd_portal_past", f"WHERE CAST(season AS INT) = {season + 1}")
    p["gone"] = np.array([k in gone for k in zip(p.key, p.team)], bool)
    rec = records(con, season, current)
    p["record"] = [rec[t][0] / rec[t][1] - 0.5 if t in rec and rec[t][1] else 0.0 for t in p.team]
    p["new_coach"] = p.team.isin(new_coaches(season + 1, coaches)).astype(float)
    p["four_left"] = (p.left >= 4).astype(float)
    p["place_sq"] = p.place ** 2 - 1 / 12
    p["rating"] = p.rating_z.clip(-3, 3)
    p["quarterback"] = (p.group == "Quarterback").astype(float)
    p["transfer"] = p.transfer.astype(float)
    return p


def _matrix(p: pd.DataFrame) -> np.ndarray:
    return np.column_stack([np.ones(len(p)), *(p[f].to_numpy(float) for f in FEATURES)])


def _fit(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    ridge = np.full(x.shape[1], RIDGE)
    ridge[0] = 0.0

    def loss(b):
        z = x @ b
        return np.logaddexp(0, z).sum() - y @ z + 0.5 * (ridge * b * b).sum(), x.T @ (_p(z) - y) + ridge * b
    return minimize(loss, np.zeros(x.shape[1]), jac=True, method="L-BFGS-B", options={"maxiter": 500}).x


def _p(z: np.ndarray) -> np.ndarray:
    return 1 / (1 + np.exp(-z))


def remaining(p: np.ndarray, gone: np.ndarray) -> np.ndarray:
    """What is left of each chance once `gone` have entered: see the module's note. Zero for those who have."""
    f = min(gone.sum() / p.sum(), 1.0)
    return np.where(gone, 0.0, p * (1 - f) / (1 - p * f))


def simulate(z: np.ndarray, gone: np.ndarray, pay: np.ndarray, team: np.ndarray, draws: int = DRAWS, seed: int = 0) -> np.ndarray:
    """Draws of the share of each program's value (columns in the order of `team`'s codes) still to enter the portal."""
    rng, n = np.random.default_rng(seed), int(team.max()) + 1
    out = np.empty((draws, n))
    for d in range(draws):
        v = pay[d % len(pay)]
        q = remaining(_p(z + rng.normal(0, PROGRAM_SHOCK, n)[team] + rng.normal(0, CYCLE_SHOCK)), gone)
        out[d] = np.bincount(team, (rng.random(len(q)) < q) * v, n) / np.bincount(team, v, n)
    return out


def _by_team(team: np.ndarray, value: np.ndarray, x: np.ndarray) -> np.ndarray:
    return np.bincount(team, value * x) / np.bincount(team, value)


def _test(con, train: pd.DataFrame, test: pd.DataFrame, cycle: int) -> dict:
    """The model fit on one cycle against the other: before anyone has entered, and with the first MIDWAY of the entries in."""
    b = _fit(_matrix(train), train.gone.to_numpy(float))
    z, y = _matrix(test) @ b, test.gone.to_numpy(bool)
    team = np.unique(test.team, return_inverse=True)[1]
    pay = kp._pay(con, test)
    v = pay.mean(axis=0)
    actual, expected, flat = _by_team(team, v, y), _by_team(team, v, _p(z)), float((v * y).sum() / v.sum())
    from . import portal as pt
    e = pt._entries(con, "cfbd_portal_past", f"WHERE CAST(season AS INT) = {cycle}")
    when = dict(zip(zip(e.key, e.origin), e.transferDate))
    date = np.array([str(when.get(k)) if g else "9" for k, g in zip(zip(test.key, test.team), y)])
    early = y & (date < sorted(date[y])[int(MIDWAY * y.sum())])
    more, first = _by_team(team, v, remaining(_p(z), early)), _by_team(team, v, early)
    sim = first + simulate(z, early, pay, team, 400)
    lo, hi = np.quantile(sim, [0.1, 0.9], axis=0)
    ranks = pd.Series(z).rank().to_numpy()
    n1 = y.sum()
    corr = lambda a, c: round(float(np.corrcoef(a, c)[0, 1]), 3)                                          # noqa: E731
    return {"cycle": cycle, "players": len(test), "entered": round(flat, 4), "auc": round(float((ranks[y].sum() - n1 * (n1 + 1) / 2) / (n1 * (len(y) - n1))), 3),
            "corr": corr(expected, actual), "miss": round(float(np.abs(expected - actual).mean()), 4),
            "miss_flat": round(float(np.abs(actual - actual.mean()).mean()), 4),
            "corr_more": corr(more, actual - first), "corr_total": corr(first + more, actual),
            "miss_total": round(float(np.abs(first + more - actual).mean()), 4), "in_range": round(float(((actual >= lo) & (actual <= hi)).mean()), 3)}


def fit(con: duckdb.DuckDBPyConnection, season: int = 2026, path: Path | None = None) -> dict:
    """Fit on the last two cycles, test each on the other, and write the coefficients and the tests to `path`."""
    past = {s: players(con, s, season) for s in (season - 2, season - 1)}
    past = {s: p[p.left >= 2].reset_index(drop=True) for s, p in past.items()}      # one season left often meant none under the old rule
    both = pd.concat(past.values(), ignore_index=True)
    older = np.concatenate([np.full(len(p), float(s == season - 2)) for s, p in past.items()])
    b = _fit(np.column_stack([_matrix(both), older]), both.gone.to_numpy(float))    # the intercept is last cycle's level
    a, c = past[season - 2], past[season - 1]
    out = {"season": season, "players": len(both), "coef": {k: round(float(v), 4) for k, v in zip(["intercept", *FEATURES], b)},
           "tests": [_test(con, c, a, season - 1), _test(con, a, c, season)]}
    (path or MODEL).write_text(json.dumps(out, indent=1) + "\n")
    return out


def model(path: Path | None = None) -> dict:
    return json.loads((path or MODEL).read_text())


def tables(con: duckdb.DuckDBPyConnection, season: int = 2026, fitted: dict | None = None, coaches: Path | None = None) -> dict[str, list[dict]]:
    fitted = fitted or model()
    b = np.array([fitted["coef"][k] for k in ("intercept", *FEATURES)])
    p = players(con, season, season, coaches)
    names, team = np.unique(p.team, return_inverse=True)
    pay, gone = kp._pay(con, p), p.gone.to_numpy(bool)
    v, x = pay.mean(axis=0), _matrix(p)
    usd = lambda a: int(round(float(a), -5))                                                                # noqa: E731
    r2 = lambda a: round(float(a), 2) + 0.0                                                                   # noqa: E731
    p0, total = _p(x @ b), np.bincount(team, v)
    left = remaining(p0, gone)
    more, taken = _by_team(team, v, left), _by_team(team, v, gone)
    lo, hi = np.quantile(simulate(x @ b, gone, pay, team), [0.1, 0.9], axis=0)

    # what moves a program's full-cycle estimate: take away the new coach, then give it the average record; what is left is the roster
    coach, record = 1 + FEATURES.index("new_coach"), 1 + FEATURES.index("record")
    same = x.copy()
    same[:, coach] = 0.0
    kept = _by_team(team, v, _p(same @ b))
    same[:, record] = p.groupby("team").record.first().mean()
    roster = _by_team(team, v, _p(same @ b))
    full, base = _by_team(team, v, p0), float(roster.mean())
    rank = lambda a, i: int((a > a[i]).sum()) + 1                                                          # noqa: E731

    rec, others = records(con, season, season), kp.players(con, season + 1)
    others = others[(others.status != "back") & (others.enrolled < season + 2 - kp.YEARS)].groupby("team").size()      # leaving, but not eligible to return
    programs = []
    for i, t in enumerate(names):
        m = team == i
        n = int(gone[m].sum())
        few = 0 < n < pl.MIN_PLAYERS or 0 < int(others.get(t, 0)) < pl.MIN_PLAYERS    # the retention view gives the two together
        moved = {"full_share": r2(full[i]), "from_coach": r2(full[i] - kept[i]), "from_record": r2(kept[i] - roster[i])}
        programs.append({
            "id": t, "team": t, "conference": p.conference[m].iloc[0], "players": int(m.sum()), "portal_players": n,
            "portal_share": None if few else r2(taken[i]), "more_share": r2(more[i]), "more_low": r2(lo[i]), "more_high": r2(hi[i]),
            "more_players": int(round(left[m].sum())), "more_cost": usd(more[i] * total[i]),
            "total_share": None if few else r2(taken[i] + more[i]), "more_rank": rank(more, i), "total_rank": None if few else rank(taken + more, i),
            "new_coach": bool(p.new_coach[m].iloc[0]), "wins": rec.get(t, (0, 0))[0], "losses": rec.get(t, (0, 0))[1] - rec.get(t, (0, 0))[0],
            **moved, "from_roster": r2(moved["full_share"] - r2(base) - moved["from_coach"] - moved["from_record"])})      # so the rounded parts add up
    t = fitted["tests"]
    portal_mean, more_mean = r2(taken.mean()), r2(more.mean())
    summary = [{"id": "a4", "cycle": season + 1, "programs": len(names), "base_share": r2(base), "last_share": r2(t[-1]["entered"]),
                "in_so_far": r2(min(gone.sum() / p0.sum(), 1)), "mean_portal": portal_mean, "mean_more": more_mean, "mean_total": r2(portal_mean + more_mean),
                "new_coaches": int(sum(r["new_coach"] for r in programs)), "test_low": r2(min(x["corr_total"] for x in t)),
                "test_high": r2(max(x["corr_total"] for x in t)), "test_miss": r2(np.mean([x["miss_total"] for x in t])),
                "test_more_low": r2(min(x["corr_more"] for x in t)), "test_more_high": r2(max(x["corr_more"] for x in t))}]
    return {"risk_programs": programs, "risk_summary": summary}


def check(con: duckdb.DuckDBPyConnection, season: int = 2026) -> dict:
    """The saved tests, and how the model's ranking of programs matches who has left so far this cycle."""
    fitted = model()
    p = players(con, season, season)
    team = np.unique(p.team, return_inverse=True)[1]
    one = np.ones(len(p))
    chance = _p(_matrix(p) @ np.array([fitted["coef"][k] for k in ("intercept", *FEATURES)]))
    so_far = np.corrcoef(_by_team(team, one, chance), _by_team(team, one, p.gone.to_numpy(float)))[0, 1] if p.gone.any() else np.nan
    t = pd.DataFrame(fitted["tests"])
    return {"players": fitted["players"], "corr_low": float(t["corr"].min()), "corr_high": float(t["corr"].max()), "total_low": float(t.corr_total.min()),
            "total_high": float(t.corr_total.max()), "more_low": float(t.corr_more.min()), "more_high": float(t.corr_more.max()),
            "miss": float(t.miss_total.mean()), "miss_flat": float(t.miss_flat.mean()), "in_range": float(t.in_range.mean()),
            "auc": float(t.auc.mean()), "so_far": None if np.isnan(so_far) else float(so_far)}


def ready(con: duckdb.DuckDBPyConnection, season: int = 2026) -> bool:
    have = {r[0] for r in con.execute("SELECT table_name FROM information_schema.tables").fetchall()}
    return kp.ready(con) and f"cfbd_games_{season}" in have and MODEL.exists()


def export(con: duckdb.DuckDBPyConnection, season: int = 2026, out_dir: Path | None = None) -> list[Path]:
    out_dir = out_dir or config.DATA_DIR / "dashboard"
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, rows in tables(con, season).items():
        path = out_dir / f"{name}.json"
        path.write_text(json.dumps(rows, separators=(",", ":"), ensure_ascii=False, allow_nan=False))
        paths.append(path)
    return paths
