"""Seasons left: how long each A4 program has the players it is paying for.

Every player on this season's roster is priced as in the Rosters view (the CSC's A4 football revenue-share rates at
his rank within his position, ranked on last season's production), so the steps add up to the market value shown
there. Each player falls on a step by the seasons of eligibility he has after this one: five from first enrollment,
by the rule and records in `retention`. Players in the portal count, because this season's money paid for them.

Eligibility is not a contract. Contract lengths aren't public, and a player with years left can transfer or turn pro.

A transfer is a player who arrived from another college program: the portal lists him moving here in one of the last
three cycles, or his recruiting record names another school (which catches older moves).

Only shares and head counts leave this module. A share of a known total is a price, so a step with fewer than
players.MIN_PLAYERS players has none, and neither does a second step. How many on each step are transfers is a count;
their share of the value is given for the whole roster only, because by step it would often cover one or two players.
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

TOP = 3                                         # the last step is this many seasons or more
WITHHELD = {"share": None, "low": None, "high": None}
STEPS = {0: "None", 1: "One", 2: "Two", 3: "Three or four"}


def _signed_with(con: duckdb.DuckDBPyConnection, season: int) -> dict[str, str]:
    """The school on each recruiting record, by record id."""
    return {str(i): s for t in ("cfbd_recruits", f"cfbd_recruits_{season - 6}")
            for i, s in con.execute(f"SELECT id, committedTo FROM {t}").fetchall() if s and s not in ("None", "nan")}


def transferred(con: duckdb.DuckDBPyConnection, p: pd.DataFrame, season: int = 2026, through: int | None = None) -> pd.DataFrame:
    """Whether each player arrived from another college program, and how that is known. `through` is the last portal
    cycle to read, for an earlier season's roster."""
    e = pt._entries(con, "cfbd_portal_past", f"WHERE CAST(season AS INT) <= {through}" if through else "")
    moved = set(zip(e.key, e.destination)) - set(zip(e.key, e.origin))
    by_portal = [(pt.name_key(a, b), t) in moved for a, b, t in zip(p.firstName, p.lastName, p.team)]
    school = _signed_with(con, season)
    signed = [next((school[str(i)] for i in (ids if ids is not None else []) if str(i) in school), None) for ids in p.recruitIds]
    out = pd.DataFrame({"by_portal": by_portal, "signed_with": pd.Series(signed, index=p.index, dtype=object)}, index=p.index)
    out["transfer"] = out.by_portal | (out.signed_with.notna() & (out.signed_with != p.team))
    return out


def players(con: duckdb.DuckDBPyConnection, season: int = 2026) -> pd.DataFrame:
    """The Rosters view's players, each with his step (`left`), whether he is a transfer, and how that is known."""
    p = pl.base_frame(con, "a4")                              # what players.features scores, without storing it again
    p["score"] = pl.apply_weights(p)
    p = p.reset_index(drop=True)
    p = p.join(kp.enrolled(con, p, season))
    p["seasons"] = (p.enrolled + kp.YEARS - 1 - season).clip(0, kp.YEARS - 1).astype(int)
    p["left"] = p.seasons.clip(upper=TOP)
    return p.drop(columns=["transfer"]).join(transferred(con, p, season))


def _share(pay: np.ndarray, m: np.ndarray) -> dict:
    """The players' share of the roster's value (shares add up to one), and the middle 80% of draws."""
    s = pay[:, m].sum(axis=1) / pay.sum(axis=1)
    return {"share": round(float(pay[:, m].sum() / pay.sum()), 3), "low": round(float(np.quantile(s, 0.1)), 3),
            "high": round(float(np.quantile(s, 0.9)), 3)}


def tables(con: duckdb.DuckDBPyConnection, season: int = 2026) -> dict[str, list[dict]]:
    p = players(con, season)
    pay = kp._pay(con, p)
    p["value"] = pay.mean(axis=0)
    steps, programs = [], []
    for team, ix in p.groupby("team").indices.items():
        d, mine = p.iloc[ix], pay[:, ix]
        conf, first = d.conference.iloc[0], len(steps)
        for left in STEPS:
            m = (d.left == left).to_numpy()
            steps.append({"id": f"{team}|{left}", "team": team, "conference": conf, "left": left, "step": STEPS[left],
                          "players": int(m.sum()), "transfers": int(d.transfer[m].sum()),
                          **(dict(WITHHELD) if 0 < m.sum() < pl.MIN_PLAYERS else _share(mine, m))})
        kp._protect(steps[first:], "share", WITHHELD)
        m = d.transfer.to_numpy(bool)
        few = min(m.sum(), (~m).sum()) < pl.MIN_PLAYERS
        programs.append({"id": team, "team": team, "conference": conf, "players": len(d), "transfers": int(m.sum()),
                         "transfer_share": None if few else _share(mine, m)["share"]})
    mean = lambda d: round(float((d.value * d.seasons).sum() / d.value.sum()), 2)          # noqa: E731
    summary = [{"id": "a4", "season": season, "programs": len(programs), "signed_left": mean(p[~p.transfer]), "transfer_left": mean(p[p.transfer])}]
    return {"ladder_steps": steps, "ladder_programs": programs, "ladder_summary": summary}


def check(con: duckdb.DuckDBPyConnection, season: int = 2026) -> dict:
    """What the steps rest on: how well first roster appearances match recruiting records, how well portal entries and
    records agree on who is a transfer, and how far the shares move with the uncertainty in who is paid what."""
    p = players(con, season)
    dated, known = p[p["class"].notna() & p.first_seen.notna()], p[p.signed_with.notna()]
    recent = dated[dated["class"] > season - kp.YEARS]              # an older class can predate the first roster on file
    width = [s["high"] - s["low"] for s in tables(con, season)["ladder_steps"] if s["share"] is not None]
    return {"from_record": float(p.from_record.mean()), "year_agrees": float((recent["class"] == recent.first_seen).mean()),
            "transfer_agrees": float((known.by_portal == (known.signed_with != known.team)).mean()),
            "share_width": float(np.median(width))}


def ready(con: duckdb.DuckDBPyConnection) -> bool:
    return kp.ready(con)


def export(con: duckdb.DuckDBPyConnection, season: int = 2026, out_dir: Path | None = None) -> list[Path]:
    out_dir = out_dir or config.DATA_DIR / "dashboard"
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, rows in tables(con, season).items():
        path = out_dir / f"{name}.json"
        path.write_text(json.dumps(rows, separators=(",", ":"), ensure_ascii=False, allow_nan=False))
        paths.append(path)
    return paths
