"""`nil` command line."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

import pandas as pd
import typer

from . import benchmark as bm
from . import config, db, pipeline
from .reports import POPULATIONS, benchmark_rows, ordinal

app = typer.Typer(no_args_is_help=True, help="College Sports Commission compensation data and the offer benchmark.")

COHORT_HELP = "A4 or Non-A4; for football Non-A4 FBS or Non-A4 FCS; a conference where the report has one (basketball: ACC, Big Ten, Big 12, SEC)."
GENDER_HELP = "men | women, where the sport has both."


def _con(load: bool = True):
    con = db.connect()
    db.init_db(con)
    if load and con.execute("SELECT count(*) FROM csc_releases").fetchone()[0] == 0:
        pipeline.refresh(con)                   # a fresh checkout: load the archived releases
    return con


def _curves(con) -> list[bm.Curve]:
    return bm.calibrated_curves(con.execute("SELECT * FROM csc_latest").df())[0]


def _table(rows) -> str:
    return pd.DataFrame(rows).to_markdown(index=False, tablefmt="simple")


@app.command()
def refresh(offline: bool = typer.Option(False, help="Use only the archived releases; no network."),
            export: bool = typer.Option(False, help="Rewrite exports and the report even if nothing is new.")):
    """The pipeline: archived releases, both live pages, checks, benchmark, exports when something is new."""
    from .fetch import Fetcher

    con = _con(load=False)
    out = pipeline.refresh(con, None if offline else Fetcher(con), export=export)
    typer.echo(f"{len(out['archived'])} archived releases loaded")
    for r in out["fetched"]:
        typer.echo(f"{r['report']:14s} release {r['release']}  {'NEW' if r['new'] else 'unchanged'}  "
                   f"{r['cohorts']} cohorts")
    for i in out["issues"]:
        typer.echo(f"{i['severity']}: {i['check']} {i['key']}: {i['detail']}")
    for f in out["files"]:
        typer.echo(f"wrote {f}")
    if any(i["severity"] == "error" for i in out["issues"]):
        raise typer.Exit(1)


@app.command()
def benchmark(sport: str = typer.Option(...), position: str = typer.Option("All Positions"),
              cohort: str = typer.Option("A4", help=COHORT_HELP),
              gender: Optional[str] = typer.Option(None, help=GENDER_HELP),
              revenue_share: Optional[float] = typer.Option(None, help="Revenue-share dollars for the window."),
              nil: Optional[float] = typer.Option(None, help="Total contracted value of third-party NIL deals.")):
    """Where an offer sits in its cohort. Each amount is read against its own report only."""
    if revenue_share is None and nil is None:
        raise typer.BadParameter("give --revenue-share, --nil, or both")
    curves = _curves(_con())
    results, windows = [], []
    for report, amount in (("revenue_share", revenue_share), ("nil_go", nil)):
        if amount is None:
            continue
        try:
            curve = bm.find(curves, report, sport, position, cohort, gender)
        except LookupError as e:
            raise typer.BadParameter(str(e))
        results += bm.benchmark(curve, amount)
        windows.append(f"{report}: {curve.key.window_label}")
    typer.echo(_table(benchmark_rows(results)))
    typer.echo("\n" + "\n".join(windows))
    typer.echo("NIL amounts are full contract value, not annualized. The two reports cover different athletes and "
               "windows, so their percentiles are never combined.")


@app.command()
def curve(sport: str = typer.Option(...), position: str = typer.Option("All Positions"),
          cohort: str = typer.Option("A4", help=COHORT_HELP), gender: Optional[str] = typer.Option(None, help=GENDER_HELP),
          report: str = typer.Option("revenue_share", help="revenue_share | nil_go")):
    """What each percentile pays in a cohort. * = published, ~ = extrapolated."""
    try:
        c = bm.find(_curves(_con()), report, sport, position, cohort, gender)
    except LookupError as e:
        raise typer.BadParameter(str(e))
    pops = [c.population] + (["all_rostered"] if c.zero_share is not None else [])
    rows = []
    for p in (5, 10, 15, 20, 25, 30, 40, 50, 60, 70, 75, 80, 85, 90, 95):
        row = {"percentile": ordinal(p)}
        for pop in pops:
            pub = dict(c.published.get(pop, [])).get(p)
            if c.fitted:
                v, extra = bm.value_at(c, p, pop)
                row[POPULATIONS[pop]] = f"${v:,.0f}{' *' if pub is not None else (' ~' if extra else '')}"
            else:
                row[POPULATIONS[pop]] = "" if pub is None else f"${pub:,.0f} *"
        rows.append(row)
    n = f"n={c.n}" + (f", {c.n_all} rostered, {c.zero_share:.0%} unpaid" if c.zero_share is not None else "")
    typer.echo(f"{c.key.label()} ({n})\n{c.key.window_label}\n")
    typer.echo(_table(rows))


@app.command()
def query(sql: str = typer.Argument(..., help="SQL over csc_latest, csc_percentiles, csc_releases, "
                                              "benchmark_curves, benchmark_fits.")):
    """Run SQL against the store."""
    typer.echo(_table(_con().execute(sql).df()))


@app.command()
def triangulate():
    """What the latest release implies about football totals; writes reports/triangulation_<date>.md."""
    from .reports import triangulation_report

    typer.echo(f"wrote {triangulation_report(_con())}")


@app.command()
def claims(path: Path = typer.Argument(..., help="CSV with the columns of data/claims/template.csv.")):
    """Check reported pay claims against the latest release; writes reports/claims_<file>.md."""
    from .reports import claims_report

    typer.echo(f"wrote {claims_report(_con(), path)}")


@app.command()
def simulate(seeds: int = typer.Option(3, help="Synthetic markets per scenario.")):
    """Test the estimation and credibility methods where the truth is known; writes reports/simulation_<date>.md."""
    from .reports import simulation_report

    typer.echo(f"wrote {simulation_report(_con(), tuple(range(seeds)))}")


@app.command()
def players(season: int = typer.Option(2026), fresh: bool = typer.Option(False, help="Call CFBD again instead of reusing snapshots.")):
    """Pull CFBD rosters, recruiting, portal and production; value each A4 roster at market rates."""
    from . import players as pl
    from . import simulate as sim
    from .fetch import Fetcher
    from .reports import rosters_report

    con = _con()
    typer.echo(pl.pull(con, Fetcher(con, min_interval=0.5), season=season, fresh=fresh))
    feats = pl.features(con)
    table, _ = pl.roster_values(feats, sim.football_transports(con.execute("SELECT * FROM csc_latest").df()))
    out = config.DATA_DIR / "players" / f"roster_values_{season}.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    table.round({"value": 0, "low": 0, "high": 0, "paid_players": 0, "top5_share": 3}).to_csv(out, index=False)
    typer.echo(f"wrote {out}\nwrote {rosters_report(con, season, table, feats)}")


@app.command()
def surplus(season: int = typer.Option(2026), fresh: bool = typer.Option(False, help="Call CFBD again.")):
    """On-field value against market value for every A4 roster (needs `nil players` first)."""
    from . import surplus as su
    from .fetch import Fetcher
    from .reports import surplus_report

    con = _con()
    typer.echo(su.pull_season(con, Fetcher(con, min_interval=0.5), season, fresh))
    result = su.run(con, season)
    out = config.DATA_DIR / "players" / f"surplus_{season}.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    result["teams"].drop(columns=["paid_players"]).round(3).to_csv(out, index=False)
    typer.echo(f"wrote {out}\nwrote {surplus_report(con, season, result)}")


@app.command("ratings")
def ratings_cmd(season: int = typer.Option(2026), fresh: bool = typer.Option(False, help="Call CFBD again."),
                weeks_dir: Path = typer.Option(None, help="CollegeFootballRatings2026's season folder of week-NN/ratings.csv "
                                                          "(default: NIL_RATINGS_DIR, or ../CollegeFootballRatings2026/2026)")):
    """Surplus against SP+, FPI, SRS, Elo, a 2026 results-only rating and your model's ratings (4 calls with --fresh)."""
    from . import ratings as rt
    from .fetch import Fetcher
    from .reports import ratings_report

    con = _con()
    if fresh or not con.execute(f"SELECT count(*) FROM information_schema.tables WHERE table_name = 'cfbd_games_{season}'").fetchone()[0]:
        typer.echo(rt.pull(con, Fetcher(con, min_interval=0.5), season, fresh))
    if not rt.prior_season_ready(con, season):      # without it the run falls back to one season and writes no groups
        from .football_validation import pull_prior

        typer.echo(pull_prior(con, Fetcher(con, min_interval=0.5), season))
    from .season import RATINGS_SEASON_DIR, complete

    weeks_dir = weeks_dir or RATINGS_SEASON_DIR
    if not (use := complete(weeks_dir)):
        typer.echo(f"no projections used: {weeks_dir} is missing, or stops before the last week already on the page")
    result = rt.run(con, weeks_dir if use else None, season)
    out = config.DATA_DIR / "players" / f"surplus_by_rating_{season}.csv"
    s = result["surplus"]
    money = [c for c in s.columns if c not in ("conference", "agree", "perf_rating", "expected_rating")]
    s.assign(team=s.index).round({**{c: 0 for c in money}, "perf_rating": 2, "expected_rating": 2}).to_csv(out, index=False)
    typer.echo(f"wrote {out}")
    if "groups" in result:
        gout = config.DATA_DIR / "players" / f"groups_by_rating_{season}.csv"
        result["groups"].round({"market": 0, "on_field": 0, "on_field_low": 0, "on_field_high": 0, "surplus": 0}).to_csv(gout, index=False)
        typer.echo(f"wrote {gout}")
    typer.echo(f"wrote {ratings_report(season, result)}")


@app.command("validate-football")
def validate_football(gate: bool = typer.Option(False, help="Exit 1 when a quality gate fails."),
                      snapshot: bool = typer.Option(False, help="Save this week's outputs under data/players/history/."),
                      pull: bool = typer.Option(False, help="Pull last season's rosters, SP+ and oldest recruits first (3 calls).")):
    """Stress-test the football models: verdicts, quality gates, report and the review page's data."""
    import json
    from datetime import date

    from . import football_validation as fv
    from .reports import football_validation_report

    con = _con()
    today = date.today().isoformat()
    if pull:
        from .fetch import Fetcher

        typer.echo(fv.pull_prior(con, Fetcher(con, min_interval=0.5)))
    result = fv.run(con)
    g, v = fv.gates(result, today), fv.verdicts(result)
    out = config.DATA_DIR / "dashboard" / "football_validation.json"
    payload = {**fv.to_json(result), "gates": fv.to_json(g), "verdicts": fv.to_json(v), "run_on": today}
    out.write_text(json.dumps(payload, separators=(",", ":")))
    typer.echo(f"wrote {out}\nwrote {football_validation_report(result, g, v)}")
    if snapshot:
        typer.echo(f"wrote {fv.snapshot(today)}")
    failed = g[~g.passed]
    for r in failed.itertuples():
        typer.echo(f"GATE FAILED: {r.check} (value {r.value})", err=True)
    if gate and len(failed):
        raise typer.Exit(1)


@app.command("portal")
def portal_cmd(cycle: int = typer.Option(2027, help="The portal cycle: the season players are transferring for."),
               fresh: bool = typer.Option(False, help="Call CFBD again for the cycle's entries (1 call).")):
    """Transfer portal: who has entered, what they produced this season, and how last cycle's moves turned out."""
    from . import portal as pt
    from .fetch import Fetcher

    con = _con()
    typer.echo(pt.pull(con, Fetcher(con, min_interval=0.5), cycle, fresh))
    for path in pt.export(con, cycle):
        typer.echo(f"wrote {path} ({path.stat().st_size:,} bytes)")


@app.command("retention")
def retention_cmd(cycle: int = typer.Option(2027, help="The season players would come back for.")):
    """What each A4 program's returning players would cost, how many seasons its roster has left and how much could still leave (after `nil ratings` and `nil portal`)."""
    from . import forecast, ladder, moves, risk
    from . import retention as kp
    from .fetch import Fetcher

    con = _con()
    typer.echo(kp.pull(con, Fetcher(con, min_interval=0.5), cycle - 1))
    paths = kp.export(con, cycle) + ladder.export(con, cycle - 1)
    if risk.ready(con, cycle - 1):
        paths += risk.export(con, cycle - 1)
    paths += forecast.export(con, cycle) + moves.export(con)
    for path in paths:
        typer.echo(f"wrote {path} ({path.stat().st_size:,} bytes)")


@app.command("portal-moves")
def portal_moves_cmd(check: bool = typer.Option(False, help="Also rerun last cycle's checks (reports/portal_moves.md; needs `nil ratings`).")):
    """What each A4 roster lost and gained in the portal, this cycle and last (`nil retention` runs it too)."""
    from . import moves

    con = _con()
    for path in ([moves.report(con)] if check else []) + moves.export(con):          # the export quotes the check
        typer.echo(f"wrote {path} ({path.stat().st_size:,} bytes)")


@app.command("risk-fit")
def risk_fit_cmd(season: int = typer.Option(2026, help="The season just played.")):
    """Fit the risk-of-leaving model on the last two portal cycles (once a year; `nil retention` then scores it)."""
    from . import risk
    from .fetch import Fetcher

    con = _con()
    typer.echo(risk.pull(con, Fetcher(con, min_interval=0.5), season))
    typer.echo(json.dumps(risk.fit(con, season), indent=1))


@app.command("player-values")
def player_values_cmd(deals: Path = typer.Option(None, help="Reported deals (default: data/private/deals.csv).")):
    """A revenue-share range for each A4 player, tested on reported deals. Writes only to data/private (after `nil retention`)."""
    from . import playervalue as pv
    from . import triangulate as tri

    paths, c = pv.export(_con(), deals)
    for path in paths:
        typer.echo(f"wrote {path} ({path.stat().st_size:,} bytes)")
    if c:
        typer.echo(f"{c['inside']} of {c['revenue_share']} revenue-share deals inside the range; {c['top_tenth']} of {c['found']} "
                   "reported players ranked in the top tenth of their position")
        needed = c["top_end"]["qb_p99_needed"]
        typer.echo(f"the revenue-share deals fit a quarterback 99th percentile of ${needed:,.0f} or more; the program totals use at "
                   f"least ${tri.REPORTED_QB_P99:,.0f}" if needed else "the revenue-share deals fit no top end the outside totals allow")


@app.command("dashboard-data")
def dashboard_data():
    """Write the dashboard's data files to data/dashboard/ from the latest releases."""
    from .dashboard import export

    for path in export(_con()):
        typer.echo(f"wrote {path} ({path.stat().st_size:,} bytes)")


@app.command()
def status():
    """Releases on file and table sizes."""
    con = _con()
    typer.echo(_table(con.execute("""SELECT report, left(payload_sha256, 12) AS release, first_seen_at, last_seen_at,
                                     n_cohorts FROM csc_releases ORDER BY report, first_seen_at""").df()))
    for t in ("csc_percentiles", "benchmark_fits", "benchmark_curves", "raw_snapshots"):
        typer.echo(f"{t:18s} {con.execute(f'SELECT count(*) FROM {t}').fetchone()[0]:>8}")


if __name__ == "__main__":
    app()
