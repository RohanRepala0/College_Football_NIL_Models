"""The forecast report card: our own departure forecast, frozen before the portal window opened, scored after it closed.

`risk` estimates how much of each A4 roster's value could still enter the transfer portal. The weekly job writes a new
estimate each run, so the one to be judged is kept apart in data/forecasts/portal_2027.json, with the commit that first
published it and the rules it will be scored by. Neither changes afterwards.

What is scored: the share of each program's value (everyone eligible to return, at the A4 rates `risk` uses) that
entered after the forecast was made, against the share it said would. A player counts once he is on the portal list
and wasn't when the forecast was made; one who withdrew or went back counts as staying. CollegeFootballData adds some
entries with earlier dates, so the date alone can't say who was already known. The frozen file holds a short one-way
fingerprint of each entry on the list at the time: no names, positions or prices.

The rules were set on December 29, 2026, from how the same model did on the two cycles before, without looking at how
this cycle's programs were doing. The pass marks:

- Ranges: each program has a range built to hold 80% of the time. Pass at 48 of 68 (70%).
- Order: of the quarter of programs (17) with the highest forecasts, how many finished in the top quarter. Luck gives
  about 4, and 8 or more fewer than one time in 20. Pass at 8.
- Average miss: smaller than from giving every program the same share, the forecast's own A4 average.
- A4 average: inside its forecast range, also built to hold 80% of the time.

Last cycle 95% of A4 entries were in 15 days after the window closed, so entries through January 31 count and the
grade is final from February 1. From January 14 it shows as an early grade. The forecast is for the whole cycle, so
the few percent that enter later make the actual shares slightly low. Values are worked out again at each run by the
same method. They rank players on the regular season, so bowls played after the forecast don't move a program's shares.

Shares follow the rule on small groups: none is shown when it, or what it could be subtracted from, covers one or two
players. Those programs are still scored, and their player counts are shown.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
from pathlib import Path

import duckdb
import numpy as np

from . import config
from . import players as pl
from . import retention as kp
from . import risk

FROZEN = config.DATA_DIR / "forecasts"
RULES = {"window_closes": "2027-01-13", "counts_through": "2027-01-31", "range_pass": 48, "top": 17, "top_pass": 8}
SUMMARY, PROGRAMS, TESTS = "forecast_summary", "forecast_programs", "forecast_tests"


def _path(cycle: int) -> Path:
    return FROZEN / f"portal_{cycle}.json"


def fingerprint(cycle: int, key: str, team: str) -> str:
    return hashlib.sha256(f"{cycle}|{key}|{team}".encode()).hexdigest()[:12]


def score(forecast: np.ndarray, low: np.ndarray, high: np.ndarray, actual: np.ndarray, league: tuple[float, float] | None, rules: dict = RULES) -> dict:
    """The four tests on shares by program, everything rounded to whole percents as published."""
    forecast, low, high, actual = (np.round(np.asarray(a, float), 2) for a in (forecast, low, high, actual))
    k = rules["top"]
    top = lambda a: set(np.argsort(-a, kind="stable")[:k])                                                  # noqa: E731
    inside = (actual >= low) & (actual <= high)
    mean = float(actual.mean())
    return {"inside": inside, "ranges": int(inside.sum()), "hits": len(top(forecast) & top(actual)), "miss": float(np.abs(forecast - actual).mean()),
            "miss_same": float(np.abs(forecast.mean() - actual).mean()), "mean": mean,
            "mean_inside": None if league is None else bool(round(league[0], 2) <= round(mean, 2) <= round(league[1], 2))}


def backtest(con: duckdb.DuckDBPyConnection, season: int = 2026) -> list[dict]:
    """The same four tests on the last two cycles, each forecast by the model fit on the other, at the point in the
    cycle this forecast was made (the first `risk.MIDWAY` of the entries in). Needs the tables `risk.pull` stores."""
    from . import portal as pt

    past = {s: risk.players(con, s, season) for s in (season - 2, season - 1)}
    past = {s: p[p.left >= 2].reset_index(drop=True) for s, p in past.items()}
    out = []
    for train, test in ((season - 1, season - 2), (season - 2, season - 1)):
        a, p, cycle = past[train], past[test], test + 1
        z, y = risk._matrix(p) @ risk._fit(risk._matrix(a), a.gone.to_numpy(float)), p.gone.to_numpy(bool)
        team, pay = np.unique(p.team, return_inverse=True)[1], kp._pay(con, p)
        v = pay.mean(axis=0)
        e = pt._entries(con, "cfbd_portal_past", f"WHERE CAST(season AS INT) = {cycle}")
        when = dict(zip(zip(e.key, e.origin), e.transferDate))
        date = np.array([str(when.get(k)) if g else "9" for k, g in zip(zip(p.key, p.team), y)])
        early = y & (date < sorted(date[y])[int(risk.MIDWAY * y.sum())])
        draws = risk.simulate(z, early, pay, team, risk.DRAWS)
        lo, hi = np.quantile(draws, [0.1, 0.9], axis=0)
        more = risk._by_team(team, v, risk.remaining(risk._p(z), early))
        league = np.quantile(draws.mean(axis=1), [0.1, 0.9])
        s = score(more, lo, hi, risk._by_team(team, v, y & ~early), league)
        out.append({"cycle": cycle, "ranges": s["ranges"], "hits": s["hits"], "miss": round(s["miss"], 3), "miss_same": round(s["miss_same"], 3),
                    "mean": round(s["mean"], 2), "mean_forecast": round(float(more.mean()), 2), "mean_low": round(float(league[0]), 2),
                    "mean_high": round(float(league[1]), 2)})
    return out


def freeze(con: duckdb.DuckDBPyConnection, commit: str, made: str, cycle: int = 2027, out: Path | None = None) -> Path:
    """Keep the published forecast (data/dashboard/risk_programs.json, as committed in `commit` on `made`) and its rules.
    The database must still be the one it was made from: the programs' shares are worked out again and must match."""
    out = out or _path(cycle)
    if out.exists():
        raise FileExistsError(f"{out} is frozen")
    published = json.loads((config.DATA_DIR / "dashboard" / "risk_programs.json").read_text())
    again = {r["id"]: r for r in risk.tables(con, cycle - 1)["risk_programs"]}
    keys = ("portal_players", "more_share", "more_low", "more_high", "more_players", "more_rank")
    off = [r["id"] for r in published if any(r[k] != again[r["id"]][k] for k in keys)]
    if off:
        raise ValueError(f"the database no longer gives the published forecast for {off}")
    p = risk.players(con, cycle - 1, cycle - 1)
    team, gone = np.unique(p.team, return_inverse=True)[1], p.gone.to_numpy(bool)
    b = np.array([risk.model()["coef"][k] for k in ("intercept", *risk.FEATURES)])
    league = np.quantile(risk.simulate(risk._matrix(p) @ b, gone, kp._pay(con, p), team).mean(axis=1), [0.1, 0.9])
    a4 = set(p.team)
    known = sorted(fingerprint(cycle, k, t) for k, t in kp._left(con, "cfbd_portal_next") if t in a4)
    through = con.execute("SELECT max(CAST(transferDate AS VARCHAR)) FROM cfbd_portal_next").fetchone()[0][:10]
    body = {"cycle": cycle, "made": made, "commit": commit, "entries_through": through, "rules_set": dt.date.today().isoformat(), "rules": RULES,
            "league": {"share": round(float(np.mean([r["more_share"] for r in published])), 2), "low": round(float(league[0]), 2), "high": round(float(league[1]), 2)},
            "backtest": backtest(con, cycle - 1),
            "programs": [{"id": r["id"], "conference": r["conference"], "known": r["portal_players"], "share": r["more_share"], "low": r["more_low"],
                          "high": r["more_high"], "players": r["more_players"], "rank": r["more_rank"]} for r in published], "entries": known}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(body, indent=1) + "\n")
    return out


def frozen(cycle: int = 2027, path: Path | None = None) -> dict | None:
    path = path or _path(cycle)
    return json.loads(path.read_text()) if path.exists() else None


def tables(con: duckdb.DuckDBPyConnection, f: dict, today: dt.date | None = None) -> dict[str, list[dict]]:
    """The report card so far. Until the window closes it only counts who has entered; then the four tests are scored."""
    cycle, rules, today = f["cycle"], f["rules"], (today or dt.datetime.now(dt.timezone.utc).date()).isoformat()
    status = "open" if today <= rules["window_closes"] else "early" if today <= rules["counts_through"] else "final"
    p = kp.players(con, cycle)
    can = p.enrolled >= cycle - kp.YEARS + 1
    others = p[(p.status != "back") & ~can].groupby("team").size()             # leaving, but not eligible to return
    p = p[can].reset_index(drop=True)                                         # everyone eligible to return, as in `risk`
    on_list = kp._left(con, "cfbd_portal_next", f"WHERE transferDate IS NULL OR left(CAST(transferDate AS VARCHAR), 10) <= '{rules['counts_through']}'")
    known = set(f["entries"])
    who = list(zip(p.key, p.team))
    before = np.array([fingerprint(cycle, *k) in known for k in who], bool)
    since = np.array([k in on_list for k in who], bool) & ~before
    v = kp._pay(con, p).mean(axis=0)
    names, team = np.unique(p.team, return_inverse=True)
    actual = dict(zip(names, risk._by_team(team, v, since)))
    n, was = (dict(zip(names, np.bincount(team, m).astype(int))) for m in (since, before))
    rows, some = f["programs"], lambda k: 0 < int(k) < pl.MIN_PLAYERS                                        # noqa: E731
    a = np.array([actual[r["id"]] for r in rows])
    s = score([r["share"] for r in rows], [r["low"] for r in rows], [r["high"] for r in rows], a, (f["league"]["low"], f["league"]["high"]), rules)
    scored = status != "open"
    programs = []
    for i, r in enumerate(rows):
        few = some(n[r["id"]]) or some(was[r["id"]]) or some(others.get(r["id"], 0))     # the portal and retention views give the rest
        programs.append({"id": r["id"], "team": r["id"], "conference": r["conference"], "forecast": r["share"], "low": r["low"], "high": r["high"],
                         "rank": r["rank"], "forecast_players": r["players"], "players": int(n[r["id"]]), "actual": None if few else round(float(a[i]), 2) + 0.0,
                         "inside": bool(s["inside"][i]) if scored else None})
    at = lambda k: [{"cycle": b["cycle"], **k(b)} for b in f["backtest"]]                                    # noqa: E731
    n_all, lg = len(rows), f["league"]
    tests = [
        {"id": "ranges", "need": rules["range_pass"], "of": n_all, "value": s["ranges"], "passed": s["ranges"] >= rules["range_pass"],
         "past": at(lambda b: {"value": b["ranges"], "passed": b["ranges"] >= rules["range_pass"]})},
        {"id": "order", "need": rules["top_pass"], "of": rules["top"], "value": s["hits"], "passed": s["hits"] >= rules["top_pass"],
         "past": at(lambda b: {"value": b["hits"], "passed": b["hits"] >= rules["top_pass"]})},
        {"id": "miss", "need": round(s["miss_same"], 3) if scored else None, "of": None, "value": round(s["miss"], 3), "passed": s["miss"] < s["miss_same"],
         "past": at(lambda b: {"value": b["miss"], "need": b["miss_same"], "passed": b["miss"] < b["miss_same"]})},
        {"id": "average", "need": [lg["low"], lg["high"]], "of": None, "value": round(s["mean"], 2), "passed": s["mean_inside"],
         "past": at(lambda b: {"value": b["mean"], "need": [b["mean_low"], b["mean_high"]], "passed": b["mean_low"] <= b["mean"] <= b["mean_high"]})}]
    if not scored:
        for t in tests:
            t.update(value=None, passed=None)
    latest = con.execute("SELECT max(left(CAST(transferDate AS VARCHAR), 10)) FROM cfbd_portal_next WHERE transferDate LIKE '2%'").fetchone()[0]
    summary = [{"id": "a4", "cycle": cycle, "status": status, "made": f["made"], "commit": f["commit"], "entries_through": f["entries_through"],
                "rules_set": f["rules_set"], "window_closes": rules["window_closes"], "counts_through": rules["counts_through"], "as_of": min(latest, rules["counts_through"]),
                "programs": n_all, "forecast": lg["share"], "low": lg["low"], "high": lg["high"], "so_far": round(s["mean"], 2) + 0.0,
                "players": int(since.sum()), "forecast_players": int(sum(r["players"] for r in rows)),
                "passed": sum(bool(t["passed"]) for t in tests) if scored else None, "tests": len(tests)}]
    return {PROGRAMS: programs, TESTS: tests, SUMMARY: summary}


def export(con: duckdb.DuckDBPyConnection, cycle: int = 2027, out_dir: Path | None = None, today: dt.date | None = None) -> list[Path]:
    """Write the report card, unless there is no frozen forecast or the final grade is already in."""
    out_dir, f = out_dir or config.DATA_DIR / "dashboard", frozen(cycle)
    old = out_dir / f"{SUMMARY}.json"
    if f is None or (old.exists() and [(r["cycle"], r["status"]) for r in json.loads(old.read_text())] == [(cycle, "final")]):
        return []
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, rows in tables(con, f, today).items():
        path = out_dir / f"{name}.json"
        path.write_text(json.dumps(rows, separators=(",", ":"), ensure_ascii=False, allow_nan=False))
        paths.append(path)
    return paths
