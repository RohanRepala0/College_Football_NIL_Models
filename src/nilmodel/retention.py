"""What it would cost an A4 program to keep the players who can come back next season, at this year's market rates.

Who can come back: everyone on this season's roster whose five years aren't up and who hasn't entered the portal.
The NCAA's five-year model (June 2026) and the Protect College Sports Act both count five years from first
enrollment, with no redshirts, so a player who enrolled in 2023 has a fifth season in 2027 and one who enrolled in
2022 has none. Two things this can't see: the age limit (the five years start at 19 for a late enrollee) and
players who will declare for the draft or stop playing. `check` measures the second on last cycle's rosters.

Enrollment year is the high school class on the player's recruiting record or, without one, the first season he
appears on any roster CollegeFootballData holds (from four seasons back). A junior college player without a
record therefore looks newer than he is.

Prices are the CSC's A4 football revenue-share rates at each player's rank within his position, as in
`players.roster_values`, but ranked on this season's production, because that is what next season's deals are
priced on. Totals differ from the Rosters view, which ranks on last season's. NIL Go deals are not included.

Only program and position totals leave this module. No dollar figure covers fewer than players.MIN_PLAYERS players,
and none can be worked out from the others: when one position is withheld a second is too, because the program's
total less the rest would give the first away. Dollars are rounded to $100,000, so that one player entering the
portal doesn't show up as his own estimate in the next weekly file.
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
from .fetch import Fetcher

YEARS = 5                       # seasons from first enrollment
FUND = 22_500_000               # the bill's yearly allowance above the cap for players with a full season at the school, all sports
WITHHELD = {"cost": None, "low": None, "high": None}
TABLES = {"cfbd_first_seen", "cfbd_roster_2025", "cfbd_recruits_2020", "cfbd_portal_next", "cfbd_portal_past", "cfbd_usage_2026"}


def pull(con: duckdb.DuckDBPyConnection, fetcher: Fetcher, season: int = 2026) -> dict:
    """The rosters of the three seasons before last (1 call each, once), kept as each player's first season seen."""
    api = pl.CFBD(fetcher, config.secret("CFBD_API_KEY") or "")
    first: dict[str, int] = {}
    for y in range(season - YEARS + 1, season - 1):
        for r in api.get("/roster", False, year=y):
            first.setdefault(str(r["id"]), y)
    return {"cfbd_first_seen": pl._store(con, "cfbd_first_seen", pd.DataFrame({"id": list(first), "season": list(first.values())}))}


def ready(con: duckdb.DuckDBPyConnection) -> bool:
    return TABLES <= {r[0] for r in con.execute("SELECT table_name FROM information_schema.tables").fetchall()}


def enrolled(con: duckdb.DuckDBPyConnection, players: pd.DataFrame, season: int = 2026, older: tuple[str, ...] = ()) -> pd.DataFrame:
    """(enrolled, from_record, ...) per row of `players` (a base_frame): see the module's note. `older` names the
    tables of earlier recruiting classes, for rosters from before last season."""
    record = {str(i): int(y) for t in (*older, f"cfbd_recruits_{season - 6}", "cfbd_recruits")
              for i, y in con.execute(f"SELECT id, year FROM {t} WHERE year IS NOT NULL").fetchall()}
    seen = {str(i): int(y) for i, y in con.execute("SELECT id, season FROM cfbd_first_seen").fetchall()}
    for t, y in ((f"cfbd_roster_{season - 1}", season - 1), ("cfbd_roster", season)):
        for (i,) in con.execute(f"SELECT id FROM {t}").fetchall():
            seen.setdefault(str(i), y)
    hs = pd.Series([min([record[str(i)] for i in (ids if ids is not None else []) if str(i) in record], default=np.nan)
                    for ids in players.recruitIds], index=players.index)
    first = players.id.astype(str).map(seen)
    return pd.DataFrame({"enrolled": hs.fillna(first), "from_record": hs.notna(), "class": hs, "first_seen": first})


def _frame(con: duckdb.DuckDBPyConnection, season: int, current: int = 2026) -> pd.DataFrame:
    """A4 players of one season scored on that season's production, with their enrollment year. Seasons before last
    need the tables `risk.pull` stores."""
    s = "" if season == current else f"_{season}"
    prod = "" if season == current - 1 else f"_{season}"    # last season's production sits in the unsuffixed tables
    older = tuple(f"cfbd_recruits_{season - YEARS - k}" for k in range(current - 1 - season))
    p = pl.base_frame(con, "a4", usage=f"cfbd_usage{prod}", ppa=f"cfbd_ppa{prod}", stats=f"cfbd_stats{prod}",
                      roster=f"cfbd_roster{s}", recruits=("cfbd_recruits", f"cfbd_recruits_{current - 6}", *older))
    p["experience_z"] = 0.0                                 # unusable this season, so left out of both
    p["score"] = pl.apply_weights(p)
    p["key"] = [pt.name_key(a, b) for a, b in zip(p.firstName, p.lastName)]
    p = p.reset_index(drop=True)
    return p.join(enrolled(con, p, current, older))


def _left(con: duckdb.DuckDBPyConnection, table: str, where: str = "") -> set[tuple[str, str]]:
    """(name key, school) of everyone in the portal, leaving out those who withdrew or went back."""
    e = pt._entries(con, table, where)
    e = e[(e.eligibility != "Withdrawn") & (e.destination.isna() | (e.destination != e.origin))]
    return set(zip(e.key, e.origin))


_transports: dict[str, dict] = {}      # fitting the pay curves takes seconds, and one run prices many rosters on the same release


def transports(con: duckdb.DuckDBPyConnection) -> dict:
    """The A4 football pay curves of the latest CSC releases, fit once per release."""
    from . import simulate as sim

    df = con.execute("SELECT * FROM csc_latest").df()
    key = "|".join(sorted(set(df.payload_sha256)))
    if key not in _transports:
        _transports[key] = sim.football_transports(df)
    return _transports[key]


def _pay(con: duckdb.DuckDBPyConnection, p: pd.DataFrame) -> np.ndarray:
    return pl.pay_draws(p, transports(con))


def players(con: duckdb.DuckDBPyConnection, cycle: int = 2027) -> pd.DataFrame:
    """This season's A4 players: status is back (can return), portal, or done (five years up)."""
    p = _frame(con, cycle - 1, cycle - 1)
    gone = _left(con, "cfbd_portal_next")
    portal = np.array([k in gone for k in zip(p.key, p.team)], bool)
    p["status"] = np.select([portal, p.enrolled < cycle - YEARS + 1], ["portal", "done"], "back")
    p["fifth"] = (p.status == "back") & (p.enrolled == cycle - YEARS + 1)
    p["unit"] = p.group.replace(pl.POOLED)
    return p


def check(con: duckdb.DuckDBPyConnection, cycle: int = 2027) -> dict:
    """The same rule on last season's rosters, against who was on this season's. Only players with years left
    under both the old and new eligibility rules count, because the new rule arrived between the two seasons."""
    prev = cycle - 2
    p = _frame(con, prev, cycle - 1)
    p["value"] = _pay(con, p).mean(axis=0)
    p = p[p.enrolled >= cycle - YEARS + 1]
    gone = _left(con, "cfbd_portal_past", f"WHERE CAST(season AS INT) = {cycle - 1}")
    portal = np.array([k in gone for k in zip(p.key, p.team)], bool)
    now = {str(i): t for i, t in con.execute("SELECT id, team FROM cfbd_roster").fetchall()}
    same = (p.id.astype(str).map(now) == p.team).to_numpy()
    v = p.value.to_numpy()
    rest = ~portal
    known = p[p["class"].notna()]
    return {"players": int(len(p)), "kept_players": float(same[rest].mean()), "kept_value": float(v[rest & same].sum() / v[rest].sum()),
            "portal_value": float(v[portal].sum() / v.sum()), "stayed_value": float(v[rest & same].sum() / v.sum()),
            "other_value": float(1 - v[portal].sum() / v.sum() - v[rest & same].sum() / v.sum()),
            "first_seen_agrees": float((known["class"] == known.first_seen).mean())}


def _protect(groups: list[dict], key: str = "cost", blank: dict = WITHHELD) -> None:
    """If a program's withheld positions cover too few players, withhold its next smallest position as well. The
    pooled specialists are the last choice: they are worth so little that the difference would still be the first."""
    hidden = [g for g in groups if g[key] is None]
    while hidden and (len(hidden) < 2 or sum(g["players"] for g in hidden) < pl.MIN_PLAYERS):
        rest = [g for g in groups if g[key]]
        if not rest:
            return
        g = min(rest, key=lambda r: (r.get("group") == pl.OTHER, r[key]))
        g.update(blank)
        hidden.append(g)


def tables(con: duckdb.DuckDBPyConnection, cycle: int = 2027) -> dict[str, list[dict]]:
    p = players(con, cycle)
    pay = _pay(con, p)
    usd = lambda v: int(round(float(v), -5))                                         # noqa: E731
    back, fifth = (p.status == "back").to_numpy(), p.fifth.to_numpy()

    def cost(mask: np.ndarray) -> dict:
        """The mean estimate (means add up across groups) and the middle 80% of draws; nothing for a few players."""
        if 0 < mask.sum() < pl.MIN_PLAYERS:
            return dict(WITHHELD)
        t = pay[:, mask].sum(axis=1)
        return {"cost": usd(t.mean()), "low": usd(np.quantile(t, 0.1)), "high": usd(np.quantile(t, 0.9))}

    programs, groups = [], []
    for team, ix in p.groupby("team").indices.items():
        here = np.zeros(len(p), bool)
        here[ix] = True
        status, conf = p.status.to_numpy()[ix], p.conference.to_numpy()[ix[0]]
        counts = {"portal": int((status == "portal").sum()), "done": int((status == "done").sum())}
        programs.append({"id": team, "team": team, "conference": conf, "players": int((here & back).sum()), **cost(here & back),
                         "fifth_players": int((here & fifth).sum()), "fifth_cost": cost(here & fifth)["cost"], **counts,
                         "leaving_value": cost(here & ~back)["cost"], "roster_value": cost(here)["cost"]})
        first = len(groups)
        for unit, d in p.iloc[ix].groupby("unit"):
            m = np.zeros(len(p), bool)
            m[d.index] = True
            groups.append({"id": f"{team}|{unit}", "team": team, "conference": conf, "group": unit, "players": int((m & back).sum()),
                           **cost(m & back), "fifth_players": int((m & fifth).sum()), "portal": int((d.status == "portal").sum()),
                           "done": int((d.status == "done").sum())})
        _protect(groups[first:])
    v = pay.mean(axis=0)
    could = back | ((p.status == "portal") & (p.enrolled >= cycle - YEARS + 1)).to_numpy()     # as in `check`
    c = check(con, cycle)
    latest = con.execute("SELECT max(left(CAST(transferDate AS VARCHAR), 10)) FROM cfbd_portal_next WHERE transferDate LIKE '2%'").fetchone()[0]
    summary = [{"id": "a4", "cycle": cycle, "programs": len(programs), "fund": FUND, "as_of": latest,
                "median_cost": usd(np.median([r["cost"] for r in programs])), "fifth_share": round(float(v[fifth].sum() / v[back].sum()), 4),
                "portal_now": round(float(v[could & ~back].sum() / v[could].sum()), 4),
                "from_record": round(float(p.from_record.mean()), 4),
                **{f"last_{k}": round(c[k], 4) for k in ("portal_value", "stayed_value", "other_value", "kept_value")}}]
    return {"retention_programs": programs, "retention_groups": groups, "retention_summary": summary}


def export(con: duckdb.DuckDBPyConnection, cycle: int = 2027, out_dir: Path | None = None) -> list[Path]:
    out_dir = out_dir or config.DATA_DIR / "dashboard"
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, rows in tables(con, cycle).items():
        p = out_dir / f"{name}.json"
        p.write_text(json.dumps(rows, separators=(",", ":"), ensure_ascii=False, allow_nan=False))
        paths.append(p)
    return paths
