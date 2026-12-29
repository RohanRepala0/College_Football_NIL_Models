# College_Football_NIL_Models

The College Sports Commission publishes what college athletes are paid, but not as data. Its
[NIL Go](https://www.collegesportscommission.org/nil-go-transparency-report/) and
[revenue-share](https://www.collegesportscommission.org/school-revenue-share-compensation-report/) reports
are dropdowns over base64 blobs, and nobody keeps old versions. This repository turns them into tables you
can query, captures every release daily, and builds an **offer benchmark** on top:

```text
$ nil benchmark --sport Football --position Linebacker --cohort A4 --revenue-share 150000 --nil 40000

report         cohort                          among                   n  amount    percentile    published percentiles
-------------  ------------------------------  --------------------  ---  --------  ------------  -------------------------
revenue_share  men's Football Linebacker · A4  paid athletes         643  $150,000  59th          between the 50th and 75th
revenue_share  men's Football Linebacker · A4  everyone rostered     858  $150,000  70th          between the 63rd and 75th
nil_go         men's Football Linebacker · A4  athletes with a deal  391  $40,000   62nd          between the 50th and 75th
```

## How it works

```mermaid
flowchart LR
    CSC["CSC report pages<br/>NIL Go · revenue share · NIL Data Reports"] -->|daily, GitHub Actions| CAP["capture<br/>decode · hash · archive"]
    CAP --> REL[("data/csc/releases/<br/>every version, committed")]
    REL --> DB[("DuckDB<br/>csc_percentiles · benchmark_curves")]
    DB --> OUT["percentiles.csv · curves.csv<br/>release report · nil CLI"]
```

- **Capture.** `nil refresh` fetches both pages, decodes the embedded payloads, and stores any payload it
  has not seen as a new release, archived in `data/csc/releases/`. `.github/workflows/capture.yml` runs
  it daily and commits only when something changed.
- **Check.** Every release must pass its checks: monotone percentiles, suppression thresholds, the
  With $0 vs Without $0 identity, football coverage, and SVG vs table data.
- **Benchmark.** A curve per cohort through the published percentiles. It is validated out of sample
  (within about 2 percentile points on revenue share) and stored as a value at every whole percentile.

The two reports are never compared or combined.

**Site:** [rohanrepala0.github.io/College_Football_NIL_Models](https://rohanrepala0.github.io/College_Football_NIL_Models/) (GitHub Pages, public, deployed by `.github/workflows/pages.yml` after every capture and refresh; `python dashboard/build_html.py --site DIR` builds it locally). The pages: self-contained HTML pages in [Board UI](https://www.boardui.com)'s look, built by
`dashboard/build_html.py` from `dashboard/*.html` and `data/dashboard/*.json` (`nil dashboard-data` rewrites the data).

- [Football Roster Market](https://claude.ai/artifact/9v4QgdKc6xqCNpqV6FuWuB), for NIL analysts and roster managers: an
  overview of the A4 football market, one program's season, how many seasons its roster has left and how much of it could still leave (`nil retention`), the transfer portal (who has entered, what each produced,
  what the position pays, how last cycle's moves turned out, and what each program lost and gained; `nil portal`; the public site shows it by position and
  program only, without the list of players), what each program would pay at market rates to keep the players who can come
  back (`nil retention`), an offer check, pay by position, each A4 roster's market value against its
  on-field value under SP+, ESPN FPI, SRS and Elo (median and range; `nil ratings`), a report card on our own portal forecast, and expectations: SP+ and
  BCF Toys FEI pre-game projections (from CollegeFootballRatings2026's weekly files) against results, with a
  week-by-week walk through the season. The page has no betting content (no lines, picks or units), so it suits
  athletic department staff.
  `python dashboard/build_html.py OUT.html football.html`
- [Football Model Review](https://claude.ai/artifact/Qw7RPvegvpVaXS3P9shGEq): which football outputs are ready to draw
  insights from (ready, use with caution, not ready), the stress tests behind each verdict (`nil validate-football`,
  `reports/football_validation.md`), this week's quality gates, and when the numbers update.
  `python dashboard/build_html.py OUT.html football_review.html`
- [College Athlete Pay Benchmarks](https://claude.ai/artifact/HddyzuWahnocHREU1FsbXD), every sport: an overview, an offer
  check, football and basketball markets, every published group, and the method. `python dashboard/build_html.py OUT.html`

`.github/workflows/football-weekly.yml` (Mondays, and daily January 1 to 20 for the transfer portal) runs the football refresh from an empty database: CSC
releases from the archive, `nil players`, `nil surplus`, `nil ratings`, `nil portal` and `nil retention` (about 30 CollegeFootballData calls),
`nil dashboard-data`, then `nil validate-football --gate --snapshot`, which stops the job before anything is
committed when a quality gate fails, and saves the week's outputs under `data/players/history/`. The Pages workflow
then rebuilds and deploys the site. It needs the `CFBD_API_KEY` repository secret, and `RATINGS_REPO_TOKEN` for the pre-game
projections. By hand: the same commands in that order. The hosted dashboard (claude.ai/artifact/QbV3GphFyEs3L5mZNhggdU) is no
longer updated.

**Switching it on.** Three settings only the repository's owner can change:

1. Add the `CFBD_API_KEY` secret (Settings, Secrets and variables, Actions). The weekly job stops at its first step without it.
2. Optional: add a `RATINGS_REPO_TOKEN` secret that can read CollegeFootballRatings2026, for the Expectations view. Without it
   the job keeps last week's projections.
3. Turn on GitHub Pages: Settings, Pages, Build and deployment, Source: GitHub Actions. The site is public, like the repository.

GitHub emails the owner when a gate or a capture fails.

**How the pages share parts.** `dashboard/index.html` holds the styles, helpers and drawings every page uses. Markup two pages
share sits there between `<!-- block:NAME -->` and `<!-- /block -->`, and the other page names it with `<!-- use:NAME -->`. A button
with `data-set` and `data-value` makes a choice, a field with `data-param` holds one, and every choice is kept in the address. A
page's tabs are its sections, and a section with several views lists them in a second row, `.pb-views`.

**Project map:** [NIL Project Map](https://claude.ai/artifact/5YqTJbgYPaGe4WZ8NvwBcm) walks through every step
of the project, with its results and the decisions behind them.

## Setup

```bash
uv sync
uv run pytest
uv run nil refresh --offline     # build data/nil.duckdb from the archived releases
```

## Commands

```bash
nil refresh                      # fetch both pages; store, check, fit; export if a release is new
nil refresh --offline --export   # rebuild from the archive and rewrite every export
nil benchmark --sport Football --position Quarterback --cohort A4 --revenue-share 400000 --nil 50000
nil curve --sport Football --position Quarterback --cohort A4 [--report nil_go]
nil query "SELECT position, value_usd FROM csc_latest WHERE sport = 'Football' AND cohort = 'A4'
           AND population = 'paid' AND percentile = 50 ORDER BY value_usd DESC"
nil triangulate                  # floors and calibrated tails for football totals
nil claims my_claims.csv         # credibility of reported deals (columns: data/claims/template.csv)
nil simulate                     # test the estimation methods on synthetic markets (about 2 minutes)
nil players                      # CFBD rosters, recruiting, portal, production; A4 roster market values (needs CFBD_API_KEY in .env)
nil portal --fresh               # transfer portal entries, production and last cycle's outcomes (needs CFBD_API_KEY);
                                 # named players go to data/private/, which git ignores
nil retention                    # cost of keeping each A4 program's returning players, and each roster's value by seasons of
                                 # eligibility left, and how much could still enter the portal (after `nil ratings` and `nil portal`)
                                 # also grades our December 25 forecast of who would leave (data/forecasts/) and prices what each
                                 # program lost and gained in the portal
nil portal-moves --check         # once a year: how far to discount players moving up, and whether a net gain meant a better team
nil risk-fit                     # once a year: refit the risk-of-leaving model on the last two portal cycles (7 CFBD calls); add each
                                 # winter's new head coaches to data/players/coach_changes.csv first
nil player-values                # prototype: a revenue-share range per A4 player, tested on data/private/deals.csv
                                 # (after `nil retention`; writes only to data/private/; not ready to price a player)
nil dashboard-data               # rewrite data/dashboard/*.json for the dashboard
nil status
```

`--cohort` is `A4`, `Non-A4 FBS` or `Non-A4 FCS` for football (`A4` or `Non-A4` for other sports), or `ACC`, `Big Ten`, `Big 12` or `SEC` for basketball. `--gender men|women`
is needed where a sport has both.

## Files

| Path | What |
|---|---|
| `data/csc/releases/` | every release seen, `report_firstseen_sha.json.gz`, never rewritten |
| `data/csc/percentiles.csv` | latest release of each report, one row per cohort |
| `data/benchmark/curves.csv` | benchmark curves, p1–p99 per cohort and population |
| `reports/release_DATE.md` | checks, football in each report, and benchmark validation for a release |
| `docs/ARCHITECTURE.md` | sources, schema, pipeline, checks, rules for using the numbers |
| `docs/BENCHMARK.md` | the curve method and its validation |
| `docs/SCHOOL_LAYER.md` | research: proxies for school-level pay, which the CSC does not publish |
| `data/players/roster_values_2026.csv` | each A4 roster's revenue-share market value with its range (team totals only) |
| `docs/ESTIMATION.md` | the estimation approach: floors, calibrated tails, rank-to-pay transport, claims as anchors, credibility tests, and the simulation that validates them |
| `docs/MARKET_RESEARCH.md` | research: Dropback and the market for NIL intelligence tools; where this data fits |

The rating model this started next to is
[CollegeFootballRatings2026](https://github.com/RohanRepala0/CollegeFootballRatings2026).
