# Football model review

Stress tests for the football models before reading insights off them. Method: [`src/nilmodel/football_validation.py`](../src/nilmodel/football_validation.py). Rerun with `nil validate-football`.

## Verdicts

| output                                                 | status           | evidence                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
|:-------------------------------------------------------|:-----------------|:-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Offer check: revenue share, inside the published range | Ready            | Held-out published values are placed within 1.5 percentile points on average.                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| Offer check: NIL Go                                    | Use with caution | Held-out values miss by 11 percentile points: flat payment tiers and wide gaps make NIL percentiles coarse.                                                                                                                                                                                                                                                                                                                                                                                                            |
| Anything past the published 90th                       | Use with caution | The A4 quarterback revenue-share 99th is $2.6M in the central case, the lowest that fits press reports of revenue-share deals, and up to $5.8M under the most generous total; NIL $5.2M to $9.5M. Quote ranges.                                                                                                                                                                                                                                                                                                        |
| Floor on A4 program spending                           | Ready            | Needs no model: it follows from the published percentiles.                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| Roster market value, program level                     | Ready            | Program rankings hold at a rank correlation of 0.95 or better under other assumptions (median change 5%); each value carries a 30%-wide range.                                                                                                                                                                                                                                                                                                                                                                         |
| Roster surplus, program level                          | Ready            | 60 of 68 programs keep their sign in 90% of bootstrap resamples; shuffled rosters explain nothing (placebo R² -0.05 against 0.63).                                                                                                                                                                                                                                                                                                                                                                                     |
| On-field value across seasons                          | Ready            | Fit on 2025, the model predicts 2026 team ratings at R² 0.64 to 0.68 (correlation 0.83), as well as fitting 2026 itself.                                                                                                                                                                                                                                                                                                                                                                                               |
| Position values                                        | Use with caution | Quarterback (5.1 to 8.1 points), offensive line, linebacker and running back are stable; defensive backs get zero in 24% of resamples and wide receivers in 36%, so those two can't be valued.                                                                                                                                                                                                                                                                                                                         |
| Comparisons within one conference                      | Use with caution | Predicting a held-out conference correlates 0.50 (Big 12) to 0.89 (Big Ten): rankings across FBS are firmer than within a conference.                                                                                                                                                                                                                                                                                                                                                                                  |
| Pre-season market value as a guide to results          | Use with caution | Correlates 0.57 with how A4 teams have played: it explains about 33% of it.                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| Player-score weights                                   | Use with caution | One set fit on 2025 and 2026 together, each season on its own rosters: production 0.9 / rating 0.1 / class year 0.0. Against each rating's own best for this season it gives up at most 0.01 R². Read it as production first, not as exact shares.                                                                                                                                                                                                                                                                     |
| Transfer portal: player production                     | Use with caution | 98% of entries match a roster, and production repeats: 75% of top-third producers who stayed put were top third again, where noise would give a third. It is not adjusted for opponents, and offensive linemen have none.                                                                                                                                                                                                                                                                                              |
| Retention: what returning players cost                 | Use with caution | The rule for who can come back held last cycle: of players with years left who stayed out of the portal, 88% of market value was on the same roster the next fall. It can't see draft entries, and 27% of the value that could return left through the portal.                                                                                                                                                                                                                                                         |
| Seasons left on a roster                               | Use with caution | Enrollment years come from recruiting records for 73% of players; where a player has both, his first roster gives the same year 99.5% of the time. Portal entries and recruiting records agree on who is a transfer for 98%. A step's share of the value typically has a 12-point range. It counts eligibility, not contracts, which aren't public.                                                                                                                                                                    |
| Risk of leaving, program level                         | Use with caution | Fit on one portal cycle and tested on the other, with about a quarter of the entries in: program totals correlate 0.73 and 0.80 with what was finally lost, and the part still to come 0.41 and 0.44. Totals miss by 7 points on average, and 81% fall inside the 80% range. So far this cycle its order of programs correlates 0.30 with who has left. It barely tells players apart (it ranks a leaver above a stayer 66% of the time), so none is shown. Two cycles is a short record, and the draft isn't covered. |
| Individual player values                               | Not ready        | No individual contracts exist to test against, so only program totals are shown.                                                                                                                                                                                                                                                                                                                                                                                                                                       |

## Quality gates

The weekly job stops before publishing when one fails.

| check                                                                              |   value |   threshold | passed   | note   |
|:-----------------------------------------------------------------------------------|--------:|------------:|:---------|:-------|
| A4 rosters within 5% of the CSC's rostered count                                   |    0.00 |        0.05 | pass     |        |
| At least 60% of A4 players have a recruiting or portal rating                      |    0.75 |        0.60 | pass     |        |
| Every published rating explained out of sample (R² at least 0.45)                  |    0.58 |        0.45 | pass     |        |
| Shuffled rosters explain nothing (placebo R² at most 0.15)                         |    0.06 |        0.15 | pass     |        |
| Last season's model predicts this season (R² at least 0.40)                        |    0.64 |        0.40 | pass     |        |
| At least 75% of programs keep one surplus sign under all four ratings              |    0.94 |        0.75 | pass     |        |
| Program surplus ranks hold from the last snapshot (rank correlation at least 0.80) |    0.94 |        0.80 | pass     |        |

## Offer benchmark on football

Mean, median and 90th-percentile miss in percentile points, leave-one-out.

| report        | test         | method    |   points |   mean |   median |   p90 |
|:--------------|:-------------|:----------|---------:|-------:|---------:|------:|
| nil_go        | loo_interior | linear    |       58 |  10.98 |    10.85 | 22.59 |
| nil_go        | loo_interior | lognormal |       58 |  14.06 |     8.62 | 35.74 |
| nil_go        | loo_interior | pchip     |       58 |  11.21 |    12.25 | 18.45 |
| nil_go        | loo_tail     | linear    |       44 |   9.71 |    10.00 | 15.00 |
| nil_go        | loo_tail     | lognormal |       44 |  11.48 |     9.79 | 27.84 |
| nil_go        | loo_tail     | pchip     |       44 |   9.71 |    10.00 | 15.00 |
| revenue_share | cross        | linear    |       75 |   1.29 |     1.08 |  2.47 |
| revenue_share | cross        | lognormal |       75 |   2.49 |     1.72 |  5.22 |
| revenue_share | cross        | pchip     |       75 |   1.22 |     0.94 |  2.26 |
| revenue_share | loo_interior | linear    |      157 |   1.53 |     1.08 |  3.39 |
| revenue_share | loo_interior | lognormal |      157 |   3.00 |     2.37 |  6.46 |
| revenue_share | loo_interior | pchip     |      157 |   1.61 |     1.05 |  4.00 |
| revenue_share | loo_tail     | linear    |       64 |   2.94 |     2.02 |  5.18 |
| revenue_share | loo_tail     | lognormal |       64 |   3.70 |     3.04 |  6.68 |
| revenue_share | loo_tail     | pchip     |       64 |   2.94 |     2.02 |  5.18 |

## The top of the A4 market

| report        | case    |   assumed_share |   tail_mult | qb_p95   | qb_p99   |
|:--------------|:--------|----------------:|------------:|:---------|:---------|
| revenue_share | fitted  |          nan    |        1.00 | $3.03M   | $9.62M   |
| revenue_share | central |            0.78 |        0.27 | $1.93M   | $2.65M   |
| revenue_share | low     |            0.60 |      nan    |          |          |
| revenue_share | high    |            0.88 |        0.72 | $2.54M   | $5.81M   |
| nil_go        | fitted  |          nan    |        1.00 | $2.64M   | $14.76M  |
| nil_go        | central |            0.55 |        0.61 | $1.84M   | $5.23M   |
| nil_go        | low     |            0.40 |        0.20 | $1.26M   | $1.77M   |
| nil_go        | high    |            0.75 |        0.83 | $2.26M   | $9.54M   |

## Roster market value under other assumptions

| variant                                             |   rank_corr_with_shown |   median_abs_change |   max_abs_change |   total_change |
|:----------------------------------------------------|-----------------------:|--------------------:|-----------------:|---------------:|
| rank correlation 0.43                               |                  0.996 |               0.020 |            0.047 |         -0.001 |
| rank correlation 0.66                               |                  0.985 |               0.044 |            0.109 |          0.001 |
| weights learned from team results (0.4 / 0.1 / 0.5) |                  0.954 |               0.051 |            0.146 |          0.000 |

## On-field value

Placebo: players dealt to random teams within their position.

| source   | label    |   cv_r2 |   placebo_mean |   placebo_max |
|:---------|:---------|--------:|---------------:|--------------:|
| sp       | SP+      |   0.599 |         -0.043 |         0.064 |
| fpi      | ESPN FPI |   0.689 |         -0.056 |        -0.013 |
| srs      | SRS      |   0.658 |         -0.054 |         0.019 |
| elo      | Elo      |   0.579 |         -0.050 |         0.031 |

Leave one conference out (correlation of predicted and actual ratings):

| held_out   |   elo |   fpi |   sp |   srs |
|:-----------|------:|------:|-----:|------:|
| ACC        |  0.56 |  0.57 | 0.64 |  0.55 |
| Big 12     |  0.45 |  0.51 | 0.51 |  0.51 |
| Big Ten    |  0.89 |  0.94 | 0.88 |  0.87 |
| Non-A4     |  0.61 |  0.64 | 0.63 |  0.69 |
| SEC        |  0.68 |  0.82 | 0.82 |  0.81 |

Position values, bootstrap over teams (200 resamples, four ratings): average points per team from each group, median and 10th to 90th percentile.

| group             |   median |   low |   high |   zero_share |
|:------------------|---------:|------:|-------:|-------------:|
| Quarterback       |     6.47 |  5.05 |   8.13 |         0.00 |
| Running Back      |     1.87 |  1.09 |   2.60 |         0.00 |
| Wide Receiver     |     0.56 |  0.00 |   2.79 |         0.36 |
| Tight End         |     1.25 |  0.27 |   2.19 |         0.05 |
| Offensive Lineman |     3.78 |  2.84 |   4.71 |         0.00 |
| Defensive Lineman |     2.31 |  0.42 |   4.20 |         0.04 |
| Linebacker        |     4.69 |  2.54 |   6.76 |         0.00 |
| Defensive Back    |     0.80 |  0.00 |   2.63 |         0.24 |
| Kicker            |     0.97 |  0.00 |   1.92 |         0.10 |
| Punter            |     0.87 |  0.04 |   1.65 |         0.08 |

Out of season: fit on 2025 (136 teams, weights {'production': 0.9, 'rating': 0.1, 'experience': 0.0}, CV R² 0.68), predicting 2026.

| target                               |   teams |    r2 |   corr |
|:-------------------------------------|--------:|------:|-------:|
| SP+ 2026                             |     138 | 0.645 |  0.805 |
| median of the four published ratings |     138 | 0.678 |  0.828 |

## Program surplus under resampling

| team              | surplus_median   | surplus_low   | surplus_high   |   rank_median |   rank_low |   rank_high | sign_stable   |
|:------------------|:-----------------|:--------------|:---------------|--------------:|-----------:|------------:|:--------------|
| Miami             | $+9.1M           | $+8.3M        | $+10.2M        |             1 |          1 |           1 | True          |
| Utah              | $+7.5M           | $+6.9M        | $+8.2M         |             2 |          2 |           2 | True          |
| LSU               | $+6.2M           | $+5.4M        | $+7.1M         |             4 |          3 |           6 | True          |
| Alabama           | $+5.9M           | $+5.0M        | $+6.7M         |             4 |          3 |           7 | True          |
| Texas Tech        | $+5.9M           | $+5.1M        | $+6.6M         |             4 |          3 |           7 | True          |
| Missouri          | $+5.0M           | $+4.5M        | $+5.5M         |             7 |          5 |           9 | True          |
| Kentucky          | $+4.9M           | $+4.2M        | $+5.6M         |             8 |          5 |          10 | True          |
| Indiana           | $+4.8M           | $+4.0M        | $+5.6M         |             8 |          5 |          10 | True          |
| Wake Forest       | $+4.6M           | $+3.6M        | $+5.4M         |             9 |          6 |          11 | True          |
| Oklahoma State    | $+4.6M           | $+3.6M        | $+5.6M         |             9 |          5 |          11 | True          |
| Louisville        | $+3.7M           | $+2.9M        | $+4.4M         |            11 |          9 |          15 | True          |
| Notre Dame        | $+2.8M           | $+1.8M        | $+4.0M         |            14 |         11 |          22 | True          |
| SMU               | $+2.8M           | $+2.0M        | $+3.6M         |            15 |         12 |          21 | True          |
| Northwestern      | $+2.7M           | $+2.1M        | $+3.3M         |            15 |         12 |          20 | True          |
| Iowa              | $+2.5M           | $+1.9M        | $+3.1M         |            17 |         12 |          21 | True          |
| South Carolina    | $+2.4M           | $+1.3M        | $+3.3M         |            18 |         12 |          27 | True          |
| West Virginia     | $+2.4M           | $+1.6M        | $+3.2M         |            18 |         13 |          24 | True          |
| Georgia           | $+2.4M           | $+1.4M        | $+3.5M         |            18 |         12 |          26 | True          |
| Cincinnati        | $+2.3M           | $+1.4M        | $+3.1M         |            19 |         13 |          25 | True          |
| Houston           | $+2.2M           | $+1.3M        | $+3.0M         |            19 |         14 |          26 | True          |
| Penn State        | $+1.7M           | $+0.9M        | $+2.4M         |            23 |         18 |          29 | True          |
| Arizona           | $+1.7M           | $+0.8M        | $+2.5M         |            23 |         17 |          30 | True          |
| Stanford          | $+1.7M           | $+1.1M        | $+2.4M         |            23 |         19 |          28 | True          |
| North Carolina    | $+1.7M           | $+1.0M        | $+2.5M         |            23 |         16 |          29 | True          |
| TCU               | $+1.6M           | $+0.6M        | $+2.6M         |            24 |         16 |          32 | True          |
| Virginia Tech     | $+1.5M           | $+0.3M        | $+2.8M         |            25 |         15 |          34 | True          |
| Duke              | $+1.5M           | $+0.1M        | $+2.7M         |            26 |         15 |          34 | True          |
| BYU               | $+1.3M           | $+0.5M        | $+2.0M         |            27 |         20 |          32 | True          |
| Washington        | $+1.2M           | $+0.5M        | $+1.9M         |            28 |         21 |          32 | True          |
| Oklahoma          | $+1.1M           | $+0.3M        | $+1.7M         |            28 |         23 |          32 | True          |
| Ohio State        | $+0.6M           | $-0.4M        | $+1.6M         |            31 |         24 |          37 | False         |
| Florida           | $+0.6M           | $-0.4M        | $+1.3M         |            32 |         25 |          36 | False         |
| Nebraska          | $+0.2M           | $-0.4M        | $+0.9M         |            34 |         30 |          37 | False         |
| Wisconsin         | $+0.2M           | $-0.6M        | $+1.0M         |            34 |         28 |          39 | False         |
| Illinois          | $-0.0M           | $-0.7M        | $+0.7M         |            35 |         31 |          39 | False         |
| Iowa State        | $-0.1M           | $-0.8M        | $+0.7M         |            35 |         30 |          40 | False         |
| Tennessee         | $-0.2M           | $-1.1M        | $+0.5M         |            36 |         32 |          41 | False         |
| Texas             | $-0.6M           | $-1.3M        | $+0.0M         |            38 |         34 |          43 | False         |
| Syracuse          | $-0.7M           | $-1.4M        | $-0.0M         |            39 |         34 |          44 | True          |
| Mississippi State | $-0.9M           | $-1.6M        | $-0.4M         |            40 |         37 |          45 | True          |
| Auburn            | $-1.1M           | $-1.7M        | $-0.6M         |            42 |         38 |          45 | True          |
| Pittsburgh        | $-1.2M           | $-1.8M        | $-0.8M         |            43 |         39 |          47 | True          |
| Purdue            | $-1.3M           | $-1.7M        | $-1.0M         |            43 |         40 |          46 | True          |
| Kansas            | $-1.3M           | $-2.1M        | $-0.4M         |            43 |         37 |          48 | True          |
| Oregon            | $-1.5M           | $-1.9M        | $-0.9M         |            45 |         40 |          49 | True          |
| NC State          | $-1.8M           | $-2.5M        | $-1.2M         |            47 |         42 |          51 | True          |
| Georgia Tech      | $-1.8M           | $-2.5M        | $-1.0M         |            47 |         41 |          51 | True          |
| USC               | $-1.8M           | $-2.6M        | $-1.1M         |            47 |         41 |          51 | True          |
| Kansas State      | $-2.0M           | $-2.4M        | $-1.7M         |            48 |         46 |          51 | True          |
| Baylor            | $-2.1M           | $-2.7M        | $-1.6M         |            49 |         46 |          51 | True          |
| Florida State     | $-2.2M           | $-2.9M        | $-1.7M         |            50 |         46 |          53 | True          |
| Colorado          | $-2.9M           | $-3.7M        | $-2.1M         |            53 |         49 |          57 | True          |
| UCLA              | $-3.0M           | $-3.7M        | $-2.4M         |            54 |         51 |          56 | True          |
| Vanderbilt        | $-3.0M           | $-3.5M        | $-2.5M         |            54 |         51 |          57 | True          |
| Maryland          | $-3.2M           | $-3.6M        | $-2.7M         |            55 |         52 |          57 | True          |
| Ole Miss          | $-3.3M           | $-3.9M        | $-2.7M         |            56 |         52 |          59 | True          |
| Arizona State     | $-3.4M           | $-4.2M        | $-2.7M         |            56 |         52 |          59 | True          |
| Virginia          | $-4.0M           | $-4.5M        | $-3.6M         |            58 |         56 |          61 | True          |
| Michigan State    | $-4.1M           | $-4.7M        | $-3.6M         |            59 |         57 |          61 | True          |
| Boston College    | $-4.3M           | $-5.0M        | $-3.4M         |            59 |         56 |          63 | True          |
| Clemson           | $-4.7M           | $-5.4M        | $-4.1M         |            61 |         59 |          63 | True          |
| Minnesota         | $-4.8M           | $-5.3M        | $-4.3M         |            62 |         59 |          63 | True          |
| California        | $-5.0M           | $-5.8M        | $-4.2M         |            63 |         60 |          64 | True          |
| Michigan          | $-5.3M           | $-6.0M        | $-4.6M         |            64 |         62 |          65 | True          |
| Arkansas          | $-6.1M           | $-6.8M        | $-5.3M         |            65 |         64 |          65 | True          |
| UCF               | $-7.4M           | $-8.3M        | $-6.8M         |            67 |         66 |          67 | True          |
| Texas A&M         | $-7.5M           | $-8.3M        | $-6.6M         |            67 |         66 |          68 | True          |
| Rutgers           | $-8.5M           | $-8.9M        | $-7.8M         |            68 |         67 |          68 | True          |
