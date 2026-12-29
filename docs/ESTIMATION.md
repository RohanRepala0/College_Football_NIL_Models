# Estimation

How this repository gets from cohort percentiles to school totals, individual players and the
credibility of reported deals, using only public data. The contracts themselves are private; this
works around that instead of guessing at them.

## What is public, and what each source is for

| Source | What it gives | Used as |
|---|---|---|
| CSC percentiles (this repo's capture) | Every cohort's full pay distribution, official | The anchor: every estimate reproduces it |
| Outside totals: the revenue-share cap, NIL Go's cleared value per period | Ceilings on what a whole report can sum to | Calibrate the unpublished tail past the 90th |
| School disclosures (public records, NCAA financial reports) | A few schools' totals | Aggregate labels for school effects |
| Reported deals (claims) | Named players, mostly stars, noisy and biased | Anchors for those players, and a test of each source |
| Player features (recruiting, portal, usage; CFBD) | Ordering within a cohort | The ranker |

Revenue share and NIL Go are separate reports throughout: nothing compares, joins or adds them.

## Principles

1. **Certain things first.** Before any model: the floors the percentiles imply (each athlete is paid
   at least the published value below him) and the most athletes that can sit above a published
   percentile. These need no assumptions (partial identification).
2. **Calibrated by construction.** A player's estimate is his cohort's quantile at his rank
   (one-dimensional optimal transport), so the estimates reproduce the published distribution
   whatever the ranker. The only thing learned is the ranking.
3. **Aggregates as supervision.** Totals that individual numbers must sum to are training signal:
   the cap and NIL Go's totals fix the tail, and a school's disclosed total fixes its spending effect
   (raking, a form of learning from label proportions).
4. **Noisy labels are measurements.** Each source has a bias; it is estimated from athletes reported by
   more than one source (truth discovery), anchored to school records.
5. **Respect the selection.** Claims cover the stars. Fitting the ranker to them learns what separates
   stars and ranks everyone else worse, and cross-validating on held-out claims can't see the harm,
   because the held-out claims are stars too. Claims are therefore anchors, not training labels.
6. **Validate where the truth is known.** The real contracts are private, so the methods are tested on
   synthetic markets built from the real curves, with ablations and interval calibration.
7. **Two levels of evidence, and every assumption printed.** A claim fails strongly when it fails
   under the most generous tail the totals allow, moderately when only under the central tail.

## The pieces

```mermaid
flowchart LR
    P["CSC percentiles"] --> T["triangulate.py<br/>floors · tails calibrated<br/>to the cap and NIL Go totals"]
    O["outside totals"] --> T
    T --> X["extend.py<br/>rank → pay transport"]
    F["player features"] --> X
    C["claims"] --> K["claims.py<br/>tail counts · order test ·<br/>source bias"]
    K -- "debiased claims as anchors" --> X
    S["school totals"] -- "raking" --> X
    X --> E["estimates with intervals"]
    M["simulate.py<br/>synthetic markets on the real curves"] -. "validates" .-> X
    M -. "validates" .-> K
```

| Module | What it does |
|---|---|
| `triangulate.py` | Floors on totals; totals under tail scenarios; the tail multiplier at which a report's football total meets its outside constraint |
| `claims.py` | Places each claim on its report's curve; tail counts (no model); the order test (the k-th largest claim against the k-th largest pay, a Beta order statistic) at two levels; source bias by least squares |
| `extend.py` | Rank-to-pay transport per cohort; anchoring claimed players; raking school effects to disclosed totals; rank-uncertainty intervals; optional pairwise ranking weights (RankNet) for claims that cover a whole cohort |
| `simulate.py` | Synthetic A4 football markets and the comparison of methods |
| `ladder.py` | Each A4 roster's market value by seasons of eligibility left, and how much of it is transfers |
| `risk.py` | How much of each A4 roster's returning value could still enter the portal: a logistic model of the last two cycles, tested on each from the other, less the entries already in |
| `forecast.py` | The December 25 forecast from `risk.py`, frozen in `data/forecasts/` with four tests and their pass marks, and graded after the portal closes |
| `moves.py` | What each A4 roster lost and gained through the portal at one set of rates, with players moving up marked down for the step in competition ([`reports/portal_moves.md`](../reports/portal_moves.md)) |

## Results on the 2026-10-30 release

**Triangulation** ([`reports/triangulation_2026-10-30.md`](../reports/triangulation_2026-10-30.md)):

- A4 football revenue share is at least **$11.7M per program** in calendar 2026, **56% of a cap that covers
  every sport**, with no model.
- The fitted lognormal tail would put football at 97% of the cap, and NIL Go football above every sport's
  cleared value through August. Calibrated to the cap (football at 75% of it) and to NIL Go's totals
  (football at 55%), the upper tails are **x0.20 and x0.44** of the fitted slope. (Since December the revenue-share tail
  is also held high enough to fit reported deals: see "What's next".) The A4 QB 99th percentile
  moves from $9.4M to $2.3M in revenue share, and from $13.6M to $3.2M in NIL. NIL Go's all-sports total for
  Jan 1 to Sep 30 comes from the captured NIL Data Reports ($550.01M; September is its share of the September-October
  report's days); before that report it was an assumed September, which gave x0.48 and $3.5M
  ([`reports/triangulation_2026-11-09.md`](../reports/triangulation_2026-11-09.md)). The benchmark, the offer check
  and the dashboard now answer with these tails for A4 football revenue share and all football NIL.

**Checked against CAPS's year one** (the CSC's Oct 19, 2026 release: $1,770.5M in revenue share to 34,915 athletes,
July 2025 to June 2026; `tri.caps_check`, reported in the triangulation report):

- The published cohorts' floors total $1,232.9M, safely under what schools paid; the cohorts cover 23,346 paid athletes.
- With A4 football calibrated and fitted tails elsewhere they would total $1,934.6M (A4 football in cap-year terms),
  more than was paid. So every non-A4 revenue-share cohort's tail is calibrated too (`tri.calibrate_non_a4`): CAPS's
  total less the A4 schools (the 68 at or near the cap, paying 97.5% of it; 95-100% as the range) leaves $411.3M for
  the non-A4 cohorts, which holds their tails to **x0.42** of the fitted slope (x0.16 to x0.61). The non-A4 men's
  basketball 99th moves from $1.32M to $504k, the non-A4 quarterback 99th from $1.51M to $546k. With it the published
  cohorts total $1,773.4M, against CAPS's $1,770.5M. Sports too small to publish get no allowance, so this thins the
  tails only as far as the total forces.
- A4 schools pay at most 68 x the cap, and their other sports were paid at least $167.5M, so football can take at
  most **88%** of the A4 cap. The revenue-share calibration's high case is held there (it was 90%); the published
  sports put football near 77% before unpublished sports are counted, which fits the assumed 75%.

**Simulation** ([`reports/simulation_2026-10-30.md`](../reports/simulation_2026-10-30.md)), 3 markets per
scenario, rank correlation between estimated and true pay:

| | Weak features | Strong features |
|---|---|---|
| Features only | 0.425 | 0.661 |
| Claims as training labels | **0.335** | 0.636 |
| Claims as anchors | 0.437 | 0.664 |
| Anchors + 10 schools' totals (all players) | 0.450 | 0.675 |
| … players at the disclosed schools | 0.511 | 0.732 |

Anchoring leaves unclaimed players exactly where the features put them and cuts the typical miss for
claimed players from x1.99 to x1.09 (weak features) and from x1.27 to x1.10 (strong). The 80% intervals cover
the truth 86–93% of the time, and 89% for claimed players.

**Credibility**, same markets: truth discovery recovers each source's bias (+28% for a +30% outlet, +132%
for a +150% one, 0% for school records). The order test at moderate evidence flags 74 of 75 claims from the
+150% source and 76 of 120 from the +30% outlet. It also flags 29 of 120 from an honest but noisy outlet and
7 of 75 school records, where noise pushed claims above the truth. No claim reaches strong evidence, because
even the most generous tail allows a single quarterback near $11M; that level is reserved for impossible
claims.

## Using it

```bash
nil triangulate                 # reports/triangulation_<date>.md
nil claims my_claims.csv        # columns of data/claims/template.csv; reports/claims_my_claims.md
nil simulate                    # reports/simulation_<date>.md (about 2 minutes)
```

A claims file has one row per reported deal: `report` is `revenue_share`, `nil_go`, or `package` (kept,
never placed); `amount` with `years` for multi-year revenue share; `source_type` is `school_record`,
`reporter`, `agent`, `athlete` or `other`. A `player` name lets the tests count athletes, not claims,
and lets truth discovery compare sources.

## What's next

- **Real features: started.** `nil players` pulls CollegeFootballData rosters, recruiting, the transfer
  portal and last season's production (12 calls), maps positions to the CSC's groups (the 2026 A4 rosters,
  7,844 players, agree with the CSC's 7,743 within a few percent by group), and values each A4 roster at
  market rates ([`reports/rosters_2026.md`](../reports/rosters_2026.md)). The feature weights are a prior
  until representative claims can teach better ones.
- **This season's production leaves out bowls and the playoff.** Only some teams play them, up to four more games, and
  counts of tackles or points added ranked their players higher for it: last season a bowl lifted a defender 2.8
  percentile points on average, and an offensive player 1.9. CollegeFootballData can filter the statistics by season
  type but not usage or points added, so `players.without_bowls` takes the bowls out using the bowl game log and each
  player's share of touches in bowls. Against exact box scores (1,215 players over two seasons) it ranks the top third
  within 0.7 points, where leaving bowls in misses by 1.6 to 1.8. The exact way would cost about 45 calls a run
  instead of two.
  - This is for even treatment, not accuracy. Regular-season production predicted the next season slightly worse
    (correlation 0.42 against 0.43 on offense, 0.51 against 0.52 on defense), and lined up with the portal's transfer
    ratings the same on offense and slightly worse on defense (0.24 against 0.25).
  - Last season's production, which prices this season's rosters, keeps its bowls: the market set those prices after them.
- **One player's value: prototype, not ready.** `nil player-values` (`src/nilmodel/playervalue.py`) gives each A4
  player a range and tests it on a private list of reported deals; nothing it writes is public. Its score learns from
  1,191 transfers' portal ratings how much production counts, and ranks held-out ones better than the program model's
  score (0.59 against 0.48). In dollars it isn't usable: of three deals described as revenue share only, one fell
  inside its 80% range and two above. It ranked 16 of 18 players with a reported deal in the top tenth of their
  position, but giving everyone his position's average put the amounts in better order (0.59 against 0.43). About 30
  revenue-share-only deals, not all of them stars, would be needed to know the range's real coverage within 15 points.
- **The top of the market: raised.** Those three deals were too large for the central tail, which held A4 football to 75%
  of the cap. The central case is now the higher of that and the lowest tail the deals fit (`tri.REPORTED_QB_P99`): the
  quarterback 99th percentile goes from $2.0M to $2.6M, the tail from x0.10 to x0.27 of the fitted slope, and football's
  share of the cap from 75% to 78%, close to the 77% the other A4 sports' published pay leaves for it. A typical program's
  market value rises 2.9%; the order of programs hardly moves (rank correlation 0.999) and no surplus call changes. The
  cost is a looser fit to CAPS's year one: the published cohorts now add up to 2% more than schools paid. This rests on
  three press reports, all of stars, so it is a floor under the top, not an estimate of it. `nil claims` and the player
  prototype's test still use the tail from outside totals alone, because a deal can't be tested against a curve it set.
- **Football totals from public records.** UCLA ($14.1M) and California ($14.0M) disclosed football revenue share for
  2025-26. Adding up the prototype's players gives $13.6M to $20.2M and $11.9M to $17.0M.
- **Your claims.** The ledger you research goes straight into `nil claims`; sources reporting the same
  athletes, and any school records, make the bias estimates sharp.
- **Other school totals.** San Diego State's disclosure and the NCAA financial reports are
  all-sports totals; raking needs football's share of each, so they enter as ranges.
