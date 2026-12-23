"""What each A4 football player would be paid in revenue share, as a range, and how far that is from reported deals.

A prototype. A player's value is the CSC's A4 revenue-share distribution for his position, read at a noisy draw of his
rank there (`players.pay_draws`): the middle draw, with the 10th to 90th percentile of the draws as his range. The rank
differs from the one behind the program totals, because one player's rank matters here and hardly moves a total:

- a transfer is rated by his portal rating, which is newer than the one he had out of high school;
- a rated first-year player has no college production, so it counts as average for him and not as the lowest;
- the weight on production, and how much less it counts when it came below the A4, are learned from the portal ratings
  of players who transferred into the A4 (`learn`): an outside judgement of what production and a high school rating
  are worth together, covering far more players than any list of reported deals, and none of the test's dollars.

The range also covers the top of the market. The CSC publishes nothing past the 90th percentile, and outside totals
allow a thin or a heavy top end, so half the draws use each. Both leave out what reported deals say about the top
(triangulate.REPORTED_QB_P99, which the program totals use), so that the deals stay a fair test here.

`check` sets the values against a list of reported deals (data/private/deals.csv, claims.CLAIM_COLUMNS plus `season`
and `note`). A deal described as revenue share is compared in dollars. A package, or a report that doesn't say what it
covers, is only used for order: outside NIL money isn't in these values, so a dollar gap would mean nothing.
Reported deals are nearly all stars, so the test says nothing about ordinary players.

Values and deals name players, so everything here is written to data/private, which git and the site leave out.
`RECORDS` are whole-program totals from public records and name nobody.
"""

from __future__ import annotations

import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from . import benchmark as bm
from . import claims as cl
from . import config
from . import players as pl
from . import portal as pt
from . import retention as kp
from . import simulate as sim
from . import triangulate as tri

DRAWS = 400                  # per top-end case
CASES = ("central", "high")  # triangulate.calibrate's best estimate of the top end, and the heaviest the totals allow
COVERAGE = 0.80
# Football revenue share, school year 2025-26, from one-page public records CalMatters obtained (December 2026).
RECORDS = [
    {"team": "UCLA", "total": 14_100_000, "agreements": 141,
     "url": "https://calmatters.org/wp-content/uploads/2026/12/2025_2026-UCLA-Institutional-Benefits-003-1.pdf"},
    {"team": "California", "total": 13_997_957, "agreements": 119,
     "url": "https://calmatters.org/wp-content/uploads/2026/12/2025_2026-UCB-Institutional-Benefits-1.pdf"},
]


def _rating_z(rating: pd.Series, group: pd.Series) -> pd.Series:
    """Within position, a missing rating counting as the 10th percentile, as in players.base_frame."""
    return rating.groupby(group).transform(lambda r: pl._z(r.fillna(r.quantile(0.10) if r.notna().any() else 0)))


def learn(p: pd.DataFrame, season: int, folds: int = 10, seed: int = 0) -> dict:
    """The production weight and the discount for production below the A4, from transfers' portal ratings; and how well
    each score ranks the portal ratings of transfers held out of the fit (the average over positions)."""
    t = p[p.portal_rating.notna() & (p.enrolled < season) & p.has_production].reset_index(drop=True)
    y = t.portal_rating.groupby(t.group).transform(pl._z).to_numpy()
    X = np.column_stack([t.recruit_z, t.production_z, t.below_a4, t.recruit_rating.isna(), np.ones(len(t))]).astype(float)
    fit = lambda m: np.linalg.lstsq(X[m], y[m], rcond=None)[0]      # noqa: E731
    fold = np.random.default_rng(seed).integers(0, folds, len(t))
    held = np.zeros(len(t))
    for f in range(folds):
        held[fold == f] = X[fold == f] @ fit(fold != f)
    rating, production, below = fit(np.ones(len(t), bool))[:3]
    program = pl.WEIGHTS["production"] * t.production_z + pl.WEIGHTS["rating"] * t.recruit_z
    rank = lambda s: float(np.mean([spearmanr(s[i], y[i])[0] for i in t.groupby("group").indices.values() if len(i) >= 40]))      # noqa: E731
    return {"weight": float(production / (production + rating)), "discount": float(-below / production), "transfers": len(t),
            "rank_corr": rank(held), "rank_corr_program": rank(program.to_numpy())}


def score(p: pd.DataFrame, season: int, learned: dict) -> pd.Series:
    first_year = (p.enrolled >= season) & p.recruit_rating.notna()
    production = (p.production_z - learned["discount"] * p.below_a4).mask(first_year, 0.0)
    w = learned["weight"]
    return (w * production + (1 - w) * p.latest_z).where(p.has_production, p.latest_z)


def frame(con: duckdb.DuckDBPyConnection, season: int = 2026) -> tuple[pd.DataFrame, dict]:
    """A4 players with the score used here and the program model's, and what `learn` found."""
    p = pl.base_frame(con, "a4").reset_index(drop=True)
    p["experience_z"] = p.experience_z.fillna(0.0)
    p = p.join(kp.enrolled(con, p, season)[["enrolled"]])
    p["program_score"] = pl.apply_weights(p)
    p["name_key"] = [pt.name_key(a, b) for a, b in zip(p.firstName, p.lastName)]
    a4 = {s for s, c in con.execute("SELECT school, conference FROM cfbd_teams").fetchall()
          if c in pl.A4_CONFERENCES or s in pl.A4_INDEPENDENTS}
    came = {(pt.name_key(f, n), d): o for f, n, d, o in
            con.execute("SELECT firstName, lastName, destination, origin FROM cfbd_portal").fetchall()}
    origin = [came.get(k) for k in zip(p.name_key, p.team)]
    p["below_a4"] = [float(o is not None and o not in a4) for o in origin]
    p["recruit_z"] = _rating_z(p.recruit_rating, p.group)
    p["latest_z"] = _rating_z(p.portal_rating.fillna(p.recruit_rating), p.group)
    learned = learn(p, season)
    p["score"] = score(p, season, learned)
    return p, learned


def draws(p: pd.DataFrame, published: pd.DataFrame, n: int = DRAWS) -> np.ndarray:
    """(draws, players) with each top-end case taking an equal share."""
    tails = {c: cl.lenient_tails(published, c)["revenue_share"] for c in CASES}
    return np.vstack([pl.pay_draws(p, sim.football_transports(published, t), draws=n, seed=i)
                      for i, t in enumerate(tails.values())])


def values(p: pd.DataFrame, pay: np.ndarray) -> pd.DataFrame:
    """low, mid and high dollars per player, and his place at his position (1 is the best score)."""
    edge = (1 - COVERAGE) / 2
    low, mid, high = np.quantile(pay, [edge, 0.5, 1 - edge], axis=0)
    g = p.score.groupby(p.group)
    return p.assign(low=low, mid=mid, high=high, rank=g.rank(ascending=False, method="min").astype(int),
                    of=g.transform("size").astype(int))


def reported(deals: pd.DataFrame, season: int = 2026) -> pd.DataFrame:
    """One row per player: the middle of the reporters' figures, or the agent's when no reporter gave one. A player with
    any revenue-share figure keeps only those."""
    d, _ = cl.clean(deals)
    d = d[pd.to_numeric(d.season) == season].copy()
    d["value"] = [cl.comparable(r) for r in d.itertuples(index=False)]
    rows = []
    for (player, school), g in d.groupby(["player", "school"], sort=False):
        g = g[g.report == "revenue_share"] if (g.report == "revenue_share").any() else g
        g = g[g.source_type != "agent"] if (g.source_type != "agent").any() else g
        r = g.iloc[0]
        rows.append({"player": player, "school": school, "report": r.report, "reported": float(g.value.median()),
                     "source": r.source, "url": r.url, "note": r.get("note", "")})
    return pd.DataFrame(rows)


def check(v: pd.DataFrame, deals: pd.DataFrame, season: int = 2026) -> tuple[pd.DataFrame, dict]:
    """Each reported deal beside the player's value, and what the comparison adds up to."""
    d = reported(deals, season)
    d["name_key"] = [pt.name_key(*n.split(" ", 1)) for n in d.player]
    average = v.mid.groupby(v.group).transform("mean")
    pct = lambda s: s.groupby(v.group).rank(pct=True)      # noqa: E731
    ours = v.assign(average=average, place=pct(v.score), program_place=pct(v.program_score), school=v.team)
    m = d.merge(ours, how="left", on=["name_key", "school"])
    m["found"] = m.mid.notna()
    m["money"] = np.where(m.report == "revenue_share", "revenue share", "mixed or not stated")
    m["inside"] = (m.reported >= m.low) & (m.reported <= m.high)
    f = m[m.found]
    rs, other = f[f.report == "revenue_share"], f[f.report != "revenue_share"]
    miss = lambda a, b: float(np.median(np.abs(a / b - 1))) if len(a) else None      # noqa: E731
    order = lambda col: float(spearmanr(f[col], f.reported)[0]) if len(f) > 3 else None      # noqa: E731
    return m, {
        "deals": int(len(m)), "found": int(len(f)), "revenue_share": int(len(rs)), "inside": int(rs.inside.sum()),
        "above": int((rs.reported > rs.high).sum()), "below": int((rs.reported < rs.low).sum()),
        "median_miss": miss(rs.mid, rs.reported), "median_miss_average": miss(rs.average, rs.reported),
        "mixed": int(len(other)), "mixed_above_range": int((other.reported > other.high).sum()),
        "median_place": float(f.place.median()) if len(f) else None,
        "median_place_program": float(f.program_place.median()) if len(f) else None,
        "top_tenth": int((f.place >= 0.9).sum()), "order": order("mid"), "order_average": order("average"),
    }


def top_end(deals: pd.DataFrame, published: pd.DataFrame, season: int = 2026) -> dict:
    """What the revenue-share deals say about the top of the market, past the last percentile the CSC publishes: how
    many are too large for the best-estimate top end or the heaviest one (claims.evidence), and the lightest top end
    they all fit, with the quarterback 99th percentile at each."""
    d, _ = cl.clean(deals)
    d = d[(d.report == "revenue_share") & (d.source_type != "agent") & (pd.to_numeric(d.season) == season)]
    curves = bm.curves(published)[0]
    placed = cl.place(d, curves)
    ev = cl.evidence(placed, curves, published)
    now = cl.lenient_tails(published, "central")["revenue_share"]
    fits = lambda m: not cl.order_test(placed, curves, {"revenue_share": m}).flagged.any()      # noqa: E731
    needed = next((float(m) for m in np.arange(now, 1.0, 0.01) if fits(m)), None)
    qb = next(c for c in curves if (c.key.report, c.key.sport, c.key.cohort, c.key.position)
              == ("revenue_share", "Football", "A4", "Quarterback"))
    p99 = lambda m: float(tri.tail_quantile(qb, np.array([0.99]), m)[0])      # noqa: E731
    return {"too_large": int(ev.moderate.sum() + ev.strong.sum()), "too_large_heavy": int(ev.strong.sum()),
            "tail": float(now), "tail_needed": needed, "qb_p99": p99(now), "qb_p99_needed": p99(needed) if needed else None}


def records(v: pd.DataFrame, pay: np.ndarray) -> pd.DataFrame:
    """Each public-records total beside the sum of the program's player draws."""
    rows = []
    for r in RECORDS:
        t = pay[:, (v.team == r["team"]).to_numpy()].sum(axis=1)
        lo, mid, hi = np.quantile(t, [0.1, 0.5, 0.9])
        rows.append({**r, "low": lo, "mid": mid, "high": hi, "inside": bool(lo <= r["total"] <= hi)})
    return pd.DataFrame(rows)


def _round(x: float) -> float:
    """Two significant figures: nothing here is known better than that."""
    return 0 if not x > 0 else float(f"{x:.2g}")


def basis(v: pd.DataFrame, season: int) -> np.ndarray:
    rated = v.portal_rating.notna() | v.recruit_rating.notna()
    return np.select([v.production.notna(), rated & (v.enrolled >= season), rated],
                     [f"{season - 1} production", "Recruit rating", "Rating only"], "Nothing")


def tables(con: duckdb.DuckDBPyConnection, deals: pd.DataFrame | None, season: int = 2026) -> dict[str, list[dict]]:
    published = con.execute("SELECT * FROM csc_latest").df()
    p, learned = frame(con, season)
    pay = draws(p, published)
    v = values(p, pay)
    v["basis"] = basis(v, season)
    shown = v[(v.basis != "Nothing") & ~v.group.isin(pl.POOLED)].sort_values("mid", ascending=False)
    out = {"player_values": [
        {"id": r.id, "name": f"{r.firstName} {r.lastName}", "team": r.team, "group": r.group, "low": _round(r.low),
         "mid": _round(r.mid), "high": _round(r.high), "rank": r.rank, "of": r.of, "basis": r.basis}
        for r in shown.itertuples(index=False)]}
    if deals is None or deals.empty:
        return out
    m, summary = check(v, deals, season)
    out["player_deals"] = [
        {"id": f"d{i}", "name": r.player, "team": r.school, "group": r.group if r.found else None, "money": r.money,
         "reported": r.reported, "low": _round(r.low) if r.found else None, "mid": _round(r.mid) if r.found else None,
         "high": _round(r.high) if r.found else None, "rank": int(r.rank) if r.found else None,
         "of": int(r.of) if r.found else None, "source": r.source, "url": r.url, "note": r.note}
        for i, r in enumerate(m.itertuples(index=False))]
    out["player_check"] = [{"id": "check", "season": season, **summary, "learned": learned, "top_end": top_end(deals, published, season),
                            "records": records(v, pay).to_dict("records")}]
    return out


def export(con: duckdb.DuckDBPyConnection, deals_path: Path | None = None, out_dir: Path | None = None,
           season: int = 2026) -> tuple[list[Path], dict]:
    """Every table to the private folder. There is no public output."""
    out_dir = out_dir or config.DATA_DIR / "private"
    deals_path = deals_path or out_dir / "deals.csv"
    deals = pd.read_csv(deals_path, dtype=str).fillna("") if deals_path.exists() else None
    out_dir.mkdir(parents=True, exist_ok=True)
    paths, rows = [], tables(con, deals, season)
    for name, table in rows.items():
        f = out_dir / f"{name}.json"
        f.write_text(json.dumps(table, separators=(",", ":"), ensure_ascii=False, allow_nan=False, default=lambda o: o.item()))
        paths.append(f)
    return paths, (rows.get("player_check") or [{}])[0]
