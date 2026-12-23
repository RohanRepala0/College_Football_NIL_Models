"""The transfer portal: who has entered for next season, what each produced this season, and how last
cycle's moves turned out. Entries, rosters and statistics are CollegeFootballData's.

The list of named players is written to data/private/, which git ignores: the repository and the site are public,
and CollegeFootballData grants no rights to player names. The public files hold counts by position and program.

Players carry public facts and a production percentile, never a pay estimate: the stress tests show only
program totals (`football_validation`), and no contracts exist to check a single player's figure against.
What the market pays is shown by position group, straight from the CSC's percentiles.

CFBD has no player id on portal entries, so an entry joins its roster row by name and school (suffixes and
punctuation ignored). An entry that matches no roster row keeps its facts and has no production.

- Production percentile: within the position group, among FBS players with statistics this season. Offense is
  usage and expected points added, defense a count of tackles, sacks, tackles for loss, passes defended and
  interceptions, the same as in the roster model. Linemen on offense and specialists have no such statistics.
- Level: A4 (the ACC, Big Ten, Big 12, SEC and Notre Dame), Non-A4 FBS, or below FBS.
- A program's share leaving: of its plays used on offense (usage) and of its tackles, by players in the portal.
- Last cycle: every entry for the season just played, by the level it left and the level it went to.
- Carry-over: of last season's top-third producers at a position who are on an FBS roster this season, the share
  who are top third again, by whether they moved. No statistics this season counts as no. Players are followed by
  CFBD's athlete id, so this doesn't depend on portal entries or names.
- Class is the high school class from the player's recruiting record. CFBD's roster `year` can't be used: in
  December 2026 it said first-year for 20,032 of 31,615 players.
"""

from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from . import config
from . import players as pl
from .fetch import Fetcher

HISTORY = 3                 # earlier cycles read to see who has transferred before
LEVELS = ["A4", "Non-A4 FBS", "Below FBS"]
RANK = {"A4": 2, "Non-A4 FBS": 1, "Below FBS": 0}
# Portal position labels the roster map doesn't carry.
POSITIONS = {**pl.POSITION_GROUPS, "ATH": "Position Unspecified"}
TOP_THIRD = 200 / 3
MIN_GROUP = 10              # groups smaller than this get no rate
PRIVATE = {"portal"}        # tables with one row per player: never written to the public data directory


def pull(con: duckdb.DuckDBPyConnection, fetcher: Fetcher, cycle: int = 2027, fresh: bool = False) -> dict:
    """This cycle's entries (1 call, repeated when `fresh`) and the earlier cycles (once each)."""
    api = pl.CFBD(fetcher, config.secret("CFBD_API_KEY") or "")
    now = pd.DataFrame(api.get("/player/portal", fresh, year=cycle))
    past = pd.concat([pd.DataFrame(api.get("/player/portal", False, year=y))
                      for y in range(cycle - HISTORY, cycle)], ignore_index=True)
    return {"cfbd_portal_next": pl._store(con, "cfbd_portal_next", now.astype({c: str for c in now if now[c].dtype == object})),
            "cfbd_portal_past": pl._store(con, "cfbd_portal_past", past.astype({c: str for c in past if past[c].dtype == object}))}


def name_key(first: str, last: str) -> str:
    """'Rueben', 'Owens II' -> 'rueben owens': accents, punctuation and suffixes dropped."""
    s = unicodedata.normalize("NFKD", f"{first} {last}").encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z ]", "", s.replace("-", " "))
    return " ".join(w for w in s.split() if w not in {"jr", "sr", "ii", "iii", "iv", "v"})


def _blank(s: pd.Series) -> pd.Series:
    """CFBD nulls stored as text ('None', 'nan') back to missing."""
    return s.where(~s.astype(str).isin(["None", "nan", "", "NaT"]), None)


def levels(con: duckdb.DuckDBPyConnection) -> dict[str, str]:
    t = con.execute("SELECT school, conference FROM cfbd_teams").df()
    return {r.school: "A4" if r.conference in pl.A4_CONFERENCES or r.school in pl.A4_INDEPENDENTS else "Non-A4 FBS"
            for r in t.itertuples()}


def produced(con: duckdb.DuckDBPyConnection, season: str = "current") -> pd.DataFrame:
    """Every FBS player with his group and production percentile (NaN without statistics) for one season:
    "current" (this season's rosters and statistics) or "prior" (last season's)."""
    if season == "current":
        prev, tables = 2026, dict(usage="cfbd_usage_2026", ppa="cfbd_ppa_2026", stats="cfbd_stats_2026", roster="cfbd_roster")
    else:
        prev, tables = 2025, dict(usage="cfbd_usage", ppa="cfbd_ppa", stats="cfbd_stats", roster="cfbd_roster_2025")
    f = pl.base_frame(con, "fbs", **tables)
    f["season"] = prev
    f["percentile"] = f.groupby("group").production.rank(pct=True, method="average") * 100
    f["key"] = [name_key(a, b) for a, b in zip(f.firstName, f.lastName)]
    t = con.execute(f"""SELECT playerId AS id, sum(TRY_CAST(stat AS DOUBLE)) AS tackles FROM {tables['stats']}
                        WHERE category = 'defensive' AND statType = 'TOT' GROUP BY 1""").df()
    f["tackles"] = f.id.map(dict(zip(t.id.astype(str), t.tackles)))
    return f[["season", "id", "key", "team", "conference", "group", "position", "usage", "tackles", "production", "percentile"]]


def _stat_lines(con: duckdb.DuckDBPyConnection) -> dict[str, str]:
    """A short line of this season's statistics per player id, the ones a position is read by."""
    st = con.execute("SELECT playerId AS id, category || '_' || statType AS k, TRY_CAST(stat AS DOUBLE) AS v FROM cfbd_stats_2026").df()
    w = st.pivot_table(index="id", columns="k", values="v", aggfunc="sum").fillna(0)
    get = lambda r, k: float(r.get(k, 0) or 0)         # noqa: E731
    n = lambda v: f"{v:,.0f}" if float(v).is_integer() else f"{v:,.1f}"     # noqa: E731
    out = {}
    for pid, r in w.iterrows():
        bits = []
        if get(r, "passing_ATT") >= 20:
            bits.append(f"{n(get(r, 'passing_YDS'))} pass yards, {n(get(r, 'passing_TD'))} TD, {n(get(r, 'passing_INT'))} INT")
        if get(r, "rushing_CAR") >= 10:
            bits.append(f"{n(get(r, 'rushing_YDS'))} rush yards, {n(get(r, 'rushing_TD'))} TD")
        if get(r, "receiving_REC") >= 3:
            bits.append(f"{n(get(r, 'receiving_REC'))} catches, {n(get(r, 'receiving_YDS'))} yards, {n(get(r, 'receiving_TD'))} TD")
        if get(r, "defensive_TOT") >= 3:
            d = [f"{n(get(r, 'defensive_TOT'))} tackles"]
            for k, one, many in (("defensive_SACKS", "sack", "sacks"), ("interceptions_INT", "INT", "INT"), ("defensive_PD", "pass defended", "passes defended")):
                if (v := get(r, k)) > 0:
                    d.append(f"{n(v)} {one if v == 1 else many}")
            bits.append(", ".join(d))
        if get(r, "kicking_FGA") >= 3:
            bits.append(f"{n(get(r, 'kicking_FGM'))} of {n(get(r, 'kicking_FGA'))} field goals")
        if get(r, "punting_NO") >= 5:
            bits.append(f"{n(get(r, 'punting_NO'))} punts, {get(r, 'punting_YDS') / get(r, 'punting_NO'):.1f} yards each")
        if bits:
            out[str(pid)] = "; ".join(bits[:2])
    return out


def _classes(con: duckdb.DuckDBPyConnection) -> dict[str, int]:
    """High school class per player id, from his recruiting record."""
    year = {str(i): int(y) for i, y in con.execute("SELECT id, year FROM cfbd_recruits WHERE year IS NOT NULL").fetchall()}
    out = {}
    for pid, ids in con.execute("SELECT id, recruitIds FROM cfbd_roster").fetchall():
        ys = [year[str(i)] for i in (ids if ids is not None else []) if str(i) in year]
        if ys:
            out[str(pid)] = min(ys)
    return out


def _entries(con: duckdb.DuckDBPyConnection, table: str, where: str = "") -> pd.DataFrame:
    e = con.execute(f"SELECT * FROM {table} {where}").df()
    for c in ("destination", "origin", "eligibility", "transferDate"):
        e[c] = _blank(e[c])
    e["key"] = [name_key(a, b) for a, b in zip(e.firstName, e.lastName)]
    e["group"] = e.position.map(POSITIONS).fillna("Position Unspecified")
    e["stars"] = pd.to_numeric(e.stars, errors="coerce")
    return e.sort_values("transferDate").drop_duplicates(["key", "origin"], keep="last")


def entries(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """This cycle's entries from FBS programs, joined to this season's roster and production."""
    lev = levels(con)
    e = _entries(con, "cfbd_portal_next")
    e["level"] = e.origin.map(lev).fillna("Below FBS")
    f = produced(con).drop_duplicates(["key", "team"])
    e = e.merge(f[["key", "team", "id", "conference", "percentile", "group"]].rename(columns={"group": "roster_group"}),
                left_on=["key", "origin"], right_on=["key", "team"], how="left")
    # an athlete listed without a position takes his roster's; otherwise the portal's label stands
    e["group"] = np.where((e.group == "Position Unspecified") & e.roster_group.notna(), e.roster_group, e.group)
    e.loc[e.group != e.roster_group, "percentile"] = np.nan       # the percentile is within the roster's group
    past = _entries(con, "cfbd_portal_past")
    moved = past[past.destination.notna()].groupby(["key", "destination"]).season.max()
    e["moved_before"] = [moved.get((k, o)) for k, o in zip(e.key, e.origin)]
    return e


def last_cycle(con: duckdb.DuckDBPyConnection, cycle: int = 2027) -> pd.DataFrame:
    """Entries for the season just played, the level left and joined, and production before and after."""
    lev = levels(con)
    e = _entries(con, "cfbd_portal_past", f"WHERE season = {cycle - 1}")
    e = e[e.origin.isin(lev)].copy()
    e["level"] = e.origin.map(lev)
    withdrew = (e.eligibility == "Withdrawn") | (e.destination == e.origin)
    e["to_level"] = np.where(e.destination.notna(), e.destination.map(lev).fillna("Below FBS"), None)
    step = e.to_level.map(RANK) - e.level.map(RANK)
    e["outcome"] = np.select([withdrew, e.destination.isna(), step > 0, step < 0], ["stayed", "none", "up", "down"], "same")
    return e


def carry_over(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Last season's top-third producers still in FBS: group, move (stayed, or the level left and joined), and
    whether each is top third again this season."""
    lev = levels(con)
    was = produced(con, "prior").drop_duplicates("id")
    now = produced(con).drop_duplicates("id")[["id", "team", "percentile"]].rename(columns={"team": "now", "percentile": "after"})
    b = was[was.percentile >= TOP_THIRD].merge(now, on="id")
    b["level"], b["to_level"] = b.team.map(lev), b.now.map(lev)
    b = b[b.level.notna() & b.to_level.notna()]
    up = b.to_level.map(RANK) - b.level.map(RANK)
    b["move"] = np.select([b.team == b.now, up > 0, up < 0, b.level == "A4"], ["stayed", "up", "down", "a4"], "non_a4")
    b["again"] = b.after >= TOP_THIRD
    return b


def quality(con: duckdb.DuckDBPyConnection) -> dict:
    """How far the portal view can be trusted: entries found on a roster, and how often last season's top-third
    producers who stayed put were top third again (a third would be, if production were noise)."""
    e, c = entries(con), carry_over(con)
    fbs, stayed = e[e.level != "Below FBS"], c[c.move == "stayed"]
    return {"entries": int(len(fbs)), "matched": float(fbs.id.notna().mean()), "stayed": int(len(stayed)),
            "stayed_again": float(stayed.again.mean())}


def _r(v, nd=0):
    return None if v is None or pd.isna(v) else (int(round(float(v))) if nd == 0 else round(float(v), nd))


def _text(v):
    return v if isinstance(v, str) else None


def tables(con: duckdb.DuckDBPyConnection, cycle: int = 2027) -> dict[str, list[dict]]:
    e, last, lines, hs = entries(con), last_cycle(con, cycle), _stat_lines(con), _classes(con)
    fbs = e[e.level != "Below FBS"]
    players = [{"id": f"{r.key}|{r.origin}", "name": f"{r.firstName} {r.lastName}", "group": r.group, "position": _text(r.position),
                "origin": r.origin, "conference": _text(r.conference), "level": r.level,
                "class": hs.get(str(r.id)) if pd.notna(r.id) else None, "stars": _r(r.stars), "production": _r(r.percentile),
                "line": lines.get(str(r.id)) if pd.notna(r.id) else None, "moved_before": _r(r.moved_before),
                "reported": (_text(r.transferDate) or "")[:10] or None, "destination": _text(r.destination)}
               for r in fbs.sort_values(["percentile", "stars"], ascending=False, na_position="last").itertuples()]

    groups = []
    for g in [x for x in dict.fromkeys(pl.POSITION_GROUPS.values())] + ["All positions"]:
        now, then = (fbs, last) if g == "All positions" else (fbs[fbs.group == g], last[last.group == g])
        left = then[then.outcome != "stayed"]
        rate = lambda k: _r((left.outcome == k).mean(), 4) if len(left) >= MIN_GROUP else None      # noqa: E731, B023
        row = {"id": g, "group": g, "entered": len(now), "open": int(now.destination.isna().sum()),
               "from_a4": int((now.level == "A4").sum()), "top_third": int((now.percentile >= TOP_THIRD).sum()),
               "moved_before": int(now.moved_before.notna().sum()), "latest": max((str(d)[:10] for d in now.transferDate if _text(d)), default=None),
               "last_entered": len(left), "last_up": rate("up"), "last_same": rate("same"), "last_down": rate("down"), "last_none": rate("none")}
        groups.append(row)

    c = carry_over(con)
    carry = [{"id": f"{m}|{g}", "move": m, "group": g, "players": len(d), "again": int(d.again.sum()),
              "share": _r(d.again.mean(), 4) if len(d) >= MIN_GROUP else None}
             for m in ("stayed", "a4", "non_a4", "up", "down")
             for g, d in [("All positions", c[c.move == m]), *c[c.move == m].groupby("group")]]

    prod = produced(con)
    gone = prod.id.isin(fbs[fbs.destination.ne(fbs.origin)].id.dropna())
    share = lambda col: (prod[col].where(gone, 0).groupby(prod.team).sum() / prod.groupby("team")[col].sum())     # noqa: E731
    offense, tackles = share("usage"), share("tackles")
    came, went = last[last.outcome.isin(["up", "same", "down"])].destination.value_counts(), last[last.outcome != "stayed"].origin.value_counts()
    conf = prod.drop_duplicates("team").set_index("team").conference
    lev = levels(con)
    programs = [{"id": t, "team": t, "conference": conf.get(t), "level": lev[t], "out": int((fbs.origin == t).sum()),
                 "out_top_third": int(((fbs.origin == t) & (fbs.percentile >= TOP_THIRD)).sum()),
                 "in": int((e.destination == t).sum()), "offense_out": _r(offense.get(t), 4), "tackles_out": _r(tackles.get(t), 4),
                 "last_out": int(went.get(t, 0)), "last_in": int(came.get(t, 0))} for t in sorted(lev)]
    return {"portal": players, "portal_groups": groups, "portal_programs": programs, "portal_carry": carry}


def export(con: duckdb.DuckDBPyConnection, cycle: int = 2027, out_dir: Path | None = None,
           private_dir: Path | None = None) -> list[Path]:
    """Counts to `out_dir` (committed, public); the named player list to `private_dir` (ignored by git)."""
    out_dir, private_dir = out_dir or config.DATA_DIR / "dashboard", private_dir or config.DATA_DIR / "private"
    paths = []
    for name, rows in tables(con, cycle).items():
        folder = private_dir if name in PRIVATE else out_dir
        folder.mkdir(parents=True, exist_ok=True)
        p = folder / f"{name}.json"
        p.write_text(json.dumps(rows, separators=(",", ":"), ensure_ascii=False, allow_nan=False))
        paths.append(p)
    return paths
