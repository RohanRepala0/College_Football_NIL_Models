"""Portal gains and losses: what each A4 roster lost and gained through the transfer portal, at one set of market rates.

Every player is priced as in `retention`: the CSC's A4 football revenue-share rate at his rank within his position, on
the season he just played. Players leaving carry that price out. Players arriving bring one in:

- From another A4 program: the same price he left with, so a move inside the A4 adds up to zero.
- From the rest of FBS: his production first drops by GAP percentile points. Players who moved up produced less the
  next season than A4 transfers with the same production before the move, and `level_gap` measures by how much. His
  recruiting or portal rating isn't adjusted, because it is one scale for everyone. Linemen have only that.
- From below FBS: his rating alone, with production counted as the lowest at his position, as the Rosters view does for
  anyone without statistics. A star from a lower level is therefore priced too low.

It says who changed schools, not who improved: `check` compares last cycle's net with how each team's rating moved.
A player counts as arriving once the portal lists the school he is going to, and as leaving from the day he is listed,
so early in a cycle every program is in the red. High school signees, the draft and players out of eligibility are not
counted. For the cycle under way the players leaving are those `risk` counts, the ones who could have returned. Last
cycle ran partly under the old eligibility rule, so everyone who entered counts.

No dollar figure covers one or two players, or can be combined with one on the board to give one that does: when either
side of a program is withheld, so is its net, and an A4 total is withheld when the programs left out of it cover one or
two players. Dollars are rounded to $100,000.
"""

from __future__ import annotations

import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from . import config
from . import players as pl
from . import portal as pt
from . import retention as kp

GAP = 29                        # percentile points, from `level_gap` on 2025 and 2026 (80% range 25 to 33; see reports/portal_moves.md)
CURRENT = 2027                  # the cycle under way; the one before it is complete
PROGRAMS, GROUPS, SUMMARY = "moves_programs", "moves_groups", "moves_summary"
CHECKED = config.DATA_DIR / "players" / "moves_check.json"      # last cycle's checks, kept so the weekly job needn't rerun them


def level_gap(con: duckdb.DuckDBPyConnection) -> dict:
    """How far to lower the production of a player moving up to the A4: the shift that gives players who moved up last
    cycle the same line, from production before the move to production after it, as players who moved within the A4."""
    lev = pt.levels(con)
    was = pt.produced(con, "prior").drop_duplicates("id")
    now = pt.produced(con).drop_duplicates("id")[["id", "team", "percentile"]].rename(columns={"team": "to", "percentile": "after"})
    b = was[was.percentile.notna()].merge(now, on="id")
    b = b[(b.team != b.to) & (b.to.map(lev) == "A4")]
    up, x, y = (b.team.map(lev) == "Non-A4 FBS").to_numpy(), b.percentile.to_numpy(float), b.after.fillna(0).to_numpy(float)     # no statistics: none produced

    def shift(ix):
        c = np.linalg.lstsq(np.column_stack([np.ones(len(ix)), x[ix], up[ix]]), y[ix], rcond=None)[0]
        return -c[2] / c[1]
    rng = np.random.default_rng(0)
    boot = [shift(rng.integers(0, len(x), len(x))) for _ in range(1000)]
    return {"up": int(up.sum()), "within": int((~up).sum()), "gap": float(shift(np.arange(len(x)))),
            "low": float(np.quantile(boot, 0.1)), "high": float(np.quantile(boot, 0.9))}


def _latent(z: np.ndarray, draws: int, seed: int) -> np.ndarray:
    """The noisy score behind `players.pay_draws`, drawn the same way."""
    rng, rho = np.random.default_rng(seed), pl.RANK_CORR
    return np.stack([rho * z + np.sqrt(1 - rho ** 2) * rng.standard_normal(len(z)) for _ in range(draws)])


def arrivals(con: duckdb.DuckDBPyConnection, cycle: int, a4: pd.DataFrame, gap: float = GAP) -> pd.DataFrame:
    """Everyone the portal lists as going to an A4 program, with his level, position group and score on the A4's scale."""
    lev = pt.levels(con)
    table, where = ("cfbd_portal_next", "") if cycle == CURRENT else ("cfbd_portal_past", f"WHERE CAST(season AS INT) = {cycle}")
    e = pt._entries(con, table, where)
    e = e[(e.eligibility != "Withdrawn") & (e.destination != e.origin) & (e.destination.map(lev) == "A4")].copy()
    e["level"] = e.origin.map(lev).fillna("Below FBS")
    fbs = pt.produced(con, "current" if cycle == CURRENT else "prior").drop_duplicates(["key", "team"])
    e = e.merge(fbs[["key", "team", "id", "group", "percentile"]].rename(columns={"group": "roster_group"}), left_on=["key", "origin"], right_on=["key", "team"], how="left")
    e["group"] = e.roster_group.fillna(e.group)                      # the roster's position, where the player has a roster row
    season = cycle - 1
    ids = dict(con.execute(f"SELECT id, recruitIds FROM {'cfbd_roster' if cycle == CURRENT else f'cfbd_roster_{season}'}").fetchall())
    ids = {str(k): v for k, v in ids.items()}
    rating = {}
    for t in ("cfbd_recruits", f"cfbd_recruits_{season - 6 if cycle == CURRENT else season - 5}"):
        rating |= {str(i): float(r) for i, r in con.execute(f"SELECT id, TRY_CAST(rating AS DOUBLE) FROM {t}").fetchall() if r is not None and r == r}
    recruit = [max([rating[str(i)] for i in (ids.get(str(p)) if ids.get(str(p)) is not None else []) if str(i) in rating], default=np.nan) for p in e.id]
    listed = pd.to_numeric(e.rating, errors="coerce").fillna(e.stars.map(pl.STAR_RATING))
    e["rating"] = pd.Series(recruit, index=e.index).fillna(listed)

    pct = dict(zip(zip(fbs.key, fbs.team), fbs.percentile))
    a4 = a4.assign(percentile=[pct.get(k, np.nan) for k in zip(a4.key, a4.team)])
    e["score"] = np.nan
    for g, d in e.groupby("group"):
        base = a4[a4.group == g]
        if not len(base):
            continue
        r = base[["rating", "rating_z"]].dropna().drop_duplicates("rating").sort_values("rating")
        rz = np.interp(d.rating.fillna(base.rating.quantile(0.1)), r.rating, r.rating_z) if len(r) else np.zeros(len(d))
        if not base.has_production.iloc[0]:
            e.loc[d.index, "score"] = pl.WEIGHTS_NO_PRODUCTION["rating"] * rz
            continue
        q = base[["percentile", "production_z"]].dropna().sort_values("percentile")
        at = d.percentile - np.where(d.level == "A4", 0, gap)
        pz = np.where(at.notna(), np.interp(at.fillna(0), q.percentile, q.production_z) if len(q) else 0.0, base.production_z.min())
        e.loc[d.index, "score"] = pl.WEIGHTS["production"] * pz + pl.WEIGHTS["rating"] * rz
    return e.reset_index(drop=True)


def priced(con: duckdb.DuckDBPyConnection, cycle: int, gap: float = GAP) -> tuple[pd.DataFrame, np.ndarray, pd.DataFrame, np.ndarray]:
    """(the A4 rosters the cycle began with, their pay draws, arrivals, their pay draws). Leaving is `out`; for the cycle
    under way `rest` marks the others the retention view counts as leaving."""
    a4 = kp.players(con, cycle) if cycle == CURRENT else kp._frame(con, cycle - 1, CURRENT - 1)
    if cycle != CURRENT:
        gone = kp._left(con, "cfbd_portal_past", f"WHERE CAST(season AS INT) = {cycle}")
        a4["status"] = np.where([k in gone for k in zip(a4.key, a4.team)], "portal", "back")
    a4 = a4.reset_index(drop=True)
    a4["out"] = (a4.status == "portal") & ((cycle != CURRENT) | (a4.enrolled >= cycle - kp.YEARS + 1))
    a4["rest"] = (a4.status != "back") & ~a4.out
    into, pay = arrivals(con, cycle, a4, gap), kp._pay(con, a4)
    draws = len(pay)
    mine = {k: i for i, k in enumerate(zip(a4.key, a4.team))}
    inside = np.array([mine.get(k, -1) for k in zip(into.key, into.origin)], int)
    came = np.zeros((draws, len(into)))
    z = np.zeros(len(a4))
    transports, spread = kp.transports(con), {}
    for g in transports:
        m = (a4.group == g).to_numpy()
        if m.sum() > 1:
            s = a4.score.to_numpy(float)[m]
            spread[g] = (s.mean(), s.std() or 1)
            z[m] = (s - s.mean()) / (s.std() or 1)
    base, extra = _latent(z, draws, 0), np.random.default_rng(1).standard_normal((draws, len(into)))
    for g, t in transports.items():
        m, i = (a4.group == g).to_numpy(), ((into.group == g) & (inside < 0) & into.score.notna()).to_numpy()
        if g not in spread or not i.any():
            continue
        zi = (into.score.to_numpy(float)[i] - spread[g][0]) / spread[g][1]
        for d in range(draws):
            line = np.sort(base[d, m])
            u = (np.searchsorted(line, pl.RANK_CORR * zi + np.sqrt(1 - pl.RANK_CORR ** 2) * extra[d, i]) + 0.5) / (len(line) + 1)
            came[d, i] = t.pay_at(u)
    came[:, inside >= 0] = pay[:, inside[inside >= 0]]
    return a4, pay, into, came


def check(con: duckdb.DuckDBPyConnection, cycle: int = 2026) -> dict:
    """Last cycle, complete: whether arrivals from each level held the price they came with, and whether programs that
    gained in the portal got better on the field (SP+ this season against last)."""
    a4, pay, into, came = priced(con, cycle)
    into = into.assign(then=came.mean(axis=0))
    now = kp._frame(con, cycle, cycle)
    now["now"] = kp._pay(con, now).mean(axis=0)
    held = into.merge(now[["key", "team", "now"]].drop_duplicates(["key", "team"]), left_on=["key", "destination"], right_on=["key", "team"], how="left", suffixes=("", "_n"))
    by = {lv: {"players": int(len(d)), "on_roster": round(float(d.now.notna().mean()), 3), "then": round(float(d.then.sum()) / 1e6, 1),
               "now": round(float(d.now.fillna(0).sum()) / 1e6, 1)} for lv, d in held.groupby("level")}
    v = pay.mean(axis=0)
    out = pd.Series(np.where(a4.out, v, 0)).groupby(a4.team).sum()
    net = into.groupby("destination").then.sum().reindex(out.index).fillna(0) - out
    sp = [con.execute(f"SELECT team, TRY_CAST(rating AS DOUBLE) AS r FROM {t}").df().set_index("team").r for t in ("cfbd_sp_2025", "cfbd_sp")]
    d = pd.DataFrame({"net": net, "was": sp[0].reindex(net.index), "now": sp[1].reindex(net.index)}).dropna()
    d["change"] = d.now - d.was
    x = np.column_stack([np.ones(len(d)), d.net / 1e6, d.was])
    b, *_ = np.linalg.lstsq(x, d.now, rcond=None)
    res = d.now - x @ b
    se = np.sqrt((res ** 2).sum() / (len(d) - 3) * np.linalg.inv(x.T @ x)[1, 1])
    return {"levels": by, "programs": len(d), "corr_change": float(np.corrcoef(d.net, d.change)[0, 1]),
            "points_per_million": float(b[1]), "points_se": float(se), "net_low": float(net.min()), "net_high": float(net.max())}


def tables(con: duckdb.DuckDBPyConnection) -> dict[str, list[dict]]:
    """Both cycles by program and by position within a program (counts only), and last cycle's check."""
    usd = lambda x: int(round(float(x), -5))                                         # noqa: E731
    few = lambda *n: any(0 < int(k) < pl.MIN_PLAYERS for k in n)                       # noqa: E731
    programs, groups, summary = [], [], []
    for cycle in (CURRENT, CURRENT - 1):
        a4, pay, into, came = priced(con, cycle)
        out, unit = a4.out.to_numpy(), a4.group.replace(pl.POOLED)
        into_unit = into.group.replace(pl.POOLED)
        rows = []
        for team, ix in a4.groupby("team").indices.items():
            here, there = np.zeros(len(a4), bool), (into.destination == team).to_numpy()
            here[ix] = True
            lost, got = pay[:, here & out].sum(axis=1), came[:, there].sum(axis=1)
            n_out, n_in = int((here & out).sum()), int(there.sum())
            hide_out, hide_in = few(n_out, (here & a4.rest.to_numpy()).sum()), few(n_in)
            show = not hide_out and not hide_in
            net = usd(got.mean()) - usd(lost.mean())                                    # so the rounded parts add up
            rows.append({"id": f"{cycle}|{team}", "cycle": cycle, "team": team, "conference": a4.conference.iloc[ix[0]], "out": n_out, "in": n_in,
                         "in_a4": int((there & (into.level == "A4")).sum()), "in_fbs": int((there & (into.level == "Non-A4 FBS")).sum()),
                         "in_below": int((there & (into.level == "Below FBS")).sum()), "out_value": None if hide_out else usd(lost.mean()),
                         "in_value": None if hide_in else usd(got.mean()), "net": net if show else None,
                         "low": usd(np.quantile(got - lost, 0.1)) if show else None, "high": usd(np.quantile(got - lost, 0.9)) if show else None})
            left, joined = unit[here & out].value_counts(), into_unit[there].value_counts()
            groups += [{"id": f"{cycle}|{team}|{g}", "cycle": cycle, "team": team, "group": g, "out": int(left.get(g, 0)), "in": int(joined.get(g, 0))}
                       for g in sorted(set(left.index) | set(joined.index))]
        programs += rows
        # the A4 total less the programs shown is what the withheld ones add up to, so it needs enough players as well
        rest = {k: sum(r[k] for r in rows if r[f"{k}_value"] is None) for k in ("out", "in")}
        table = "cfbd_portal_next" if cycle == CURRENT else "cfbd_portal_past"
        where = "" if cycle == CURRENT else f"AND CAST(season AS INT) = {cycle}"
        latest = con.execute(f"SELECT max(left(CAST(transferDate AS VARCHAR), 10)) FROM {table} WHERE transferDate LIKE '2%' {where}").fetchall()[0][0]
        summary.append({"id": str(cycle), "cycle": cycle, "as_of": latest, "programs": len(rows), "out": int(out.sum()), "in": len(into),
                        "out_value": None if few(out.sum(), rest["out"]) else usd(pay[:, out].sum(axis=1).mean()),
                        "in_value": None if few(len(into), rest["in"]) else usd(came.sum(axis=1).mean()),
                        "shown": sum(r["net"] is not None for r in rows), "corr_change": None})
        if cycle != CURRENT and CHECKED.exists():
            summary[-1]["corr_change"] = round(json.loads(CHECKED.read_text())["corr_change"], 2)
    return {PROGRAMS: programs, GROUPS: groups, SUMMARY: summary}


def ready(con: duckdb.DuckDBPyConnection) -> bool:
    return kp.ready(con)


def export(con: duckdb.DuckDBPyConnection, out_dir: Path | None = None) -> list[Path]:
    out_dir = out_dir or config.DATA_DIR / "dashboard"
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, rows in tables(con).items():
        p = out_dir / f"{name}.json"
        p.write_text(json.dumps(rows, separators=(",", ":"), ensure_ascii=False, allow_nan=False))
        paths.append(p)
    return paths


def report(con: duckdb.DuckDBPyConnection, path: Path | None = None) -> Path:
    """The two tests behind the view, on last cycle: once a year, needs last season's SP+ (`nil ratings`)."""
    g, c = level_gap(con), check(con)
    CHECKED.write_text(json.dumps({"level_gap": g, **c}, indent=1) + "\n")
    names = {"A4": "Another A4 program", "Non-A4 FBS": "The rest of FBS", "Below FBS": "Below FBS"}
    lines = ["# Portal gains and losses: last cycle's checks", "",
             "Written by `nil portal-moves --check`. Values are estimates at the CSC's A4 revenue-share rates, not contracts.", "",
             "## How far to discount a player moving up", "",
             f"{g['up']} players moved up from the rest of FBS and {g['within']} moved within the A4 with production on file. At the same production before the "
             f"move, the ones who moved up finished as if they had started {g['gap']:.0f} percentile points lower (80% range {g['low']:.0f} to {g['high']:.0f}). "
             f"Their production is lowered by {GAP} points before it is priced.", "",
             "## Did arrivals hold their price?", "", "| Came from | Players | On this season's roster | Priced at, on arrival | Priced at now | Now / then |", "|---|---:|---:|---:|---:|---:|"]
    lines += [f"| {names[k]} | {v['players']} | {v['on_roster']:.0%} | ${v['then']:.1f}M | ${v['now']:.1f}M | {v['now'] / v['then']:.2f} |" for k, v in c["levels"].items()]
    lines += ["", "The three ratios should be close to each other: a level that stood out would be priced too low or too high. Players from below FBS have no production "
              "to price, so theirs is the highest. The discount was measured on the same moves, so this is a consistency check, not an independent test.", "",
              "## Did a net gain mean a better team?", "",
              f"No. Across {c['programs']} programs, net portal value and the change in SP+ from 2025 to 2026 had a correlation of {c['corr_change']:.2f}. Allowing for the 2025 "
              f"rating, each $1M of net gain went with {c['points_per_million']:+.1f} points a game, give or take {1.28 * c['points_se']:.1f} (80%), which can't be told from "
              "zero. The view says who changed schools at what price. It doesn't predict who improves.", ""]
    path = path or config.REPORTS_DIR / "portal_moves.md"
    path.write_text("\n".join(lines))
    return path
