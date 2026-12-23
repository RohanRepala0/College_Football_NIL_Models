# Football model review

Stress tests for the football models before reading insights off them. Method: [`src/nilmodel/football_validation.py`](../src/nilmodel/football_validation.py). Rerun with `nil validate-football`.

## Verdicts

| output                                                 | status           | evidence                                                                                                                                                                                                                                                       |
|:-------------------------------------------------------|:-----------------|:---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Offer check: revenue share, inside the published range | Ready            | Held-out published values are placed within 1.5 percentile points on average.                                                                                                                                                                                  |
| Offer check: NIL Go                                    | Use with caution | Held-out values miss by 11 percentile points: flat payment tiers and wide gaps make NIL percentiles coarse.                                                                                                                                                    |
| Anything past the published 90th                       | Use with caution | The A4 quarterback revenue-share 99th is $2.0M at the central assumption and up to $5.8M under the most generous total; NIL $5.2M to $9.5M. Quote ranges.                                                                                                      |
| Floor on A4 program spending                           | Ready            | Needs no model: it follows from the published percentiles.                                                                                                                                                                                                     |
| Roster market value, program level                     | Ready            | Program rankings hold at a rank correlation of 0.95 or better under other assumptions (median change 5%); each value carries a 28%-wide range.                                                                                                                 |
| Roster surplus, program level                          | Ready            | 60 of 68 programs keep their sign in 90% of bootstrap resamples; shuffled rosters explain nothing (placebo R² -0.05 against 0.63).                                                                                                                             |
| On-field value across seasons                          | Ready            | Fit on 2025, the model predicts 2026 team ratings at R² 0.64 to 0.68 (correlation 0.83), as well as fitting 2026 itself.                                                                                                                                       |
| Position values                                        | Use with caution | Quarterback (5.1 to 8.1 points), offensive line, linebacker and running back are stable; defensive backs get zero in 24% of resamples and wide receivers in 36%, so those two can't be valued.                                                                 |
| Comparisons within one conference                      | Use with caution | Predicting a held-out conference correlates 0.50 (Big 12) to 0.89 (Big Ten): rankings across FBS are firmer than within a conference.                                                                                                                          |
| Pre-season market value as a guide to results          | Use with caution | Correlates 0.57 with how A4 teams have played: it explains about 32% of it.                                                                                                                                                                                    |
| Player-score weights                                   | Use with caution | One set fit on 2025 and 2026 together, each season on its own rosters: production 0.9 / rating 0.1 / class year 0.0. Against each rating's own best for this season it gives up at most 0.01 R². Read it as production first, not as exact shares.             |
| Transfer portal: player production                     | Use with caution | 98% of entries match a roster, and production repeats: 75% of top-third producers who stayed put were top third again, where noise would give a third. It is not adjusted for opponents, and offensive linemen have none.                                      |
| Retention: what returning players cost                 | Use with caution | The rule for who can come back held last cycle: of players with years left who stayed out of the portal, 88% of market value was on the same roster the next fall. It can't see draft entries, and 27% of the value that could return left through the portal. |
| Individual player values                               | Not ready        | No individual contracts exist to test against, so only program totals are shown.                                                                                                                                                                               |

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
| Program surplus ranks hold from the last snapshot (rank correlation at least 0.80) |    0.93 |        0.80 | pass     |        |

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
| revenue_share | central |            0.75 |        0.10 | $1.74M   | $1.96M   |
| revenue_share | low     |            0.60 |      nan    |          |          |
| revenue_share | high    |            0.88 |        0.72 | $2.54M   | $5.81M   |
| nil_go        | fitted  |          nan    |        1.00 | $2.64M   | $14.76M  |
| nil_go        | central |            0.55 |        0.61 | $1.84M   | $5.23M   |
| nil_go        | low     |            0.40 |        0.20 | $1.26M   | $1.77M   |
| nil_go        | high    |            0.75 |        0.83 | $2.26M   | $9.54M   |

## Roster market value under other assumptions

| variant                                             |   rank_corr_with_shown |   median_abs_change |   max_abs_change |   total_change |
|:----------------------------------------------------|-----------------------:|--------------------:|-----------------:|---------------:|
| rank correlation 0.43                               |                  0.995 |               0.017 |            0.046 |         -0.000 |
| rank correlation 0.66                               |                  0.987 |               0.040 |            0.106 |          0.001 |
| weights learned from team results (0.4 / 0.1 / 0.5) |                  0.951 |               0.046 |            0.137 |          0.000 |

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
| Miami             | $+9.0M           | $+8.2M        | $+10.0M        |             1 |          1 |           1 | True          |
| Utah              | $+7.1M           | $+6.5M        | $+7.8M         |             2 |          2 |           3 | True          |
| LSU               | $+6.5M           | $+5.6M        | $+7.3M         |             3 |          2 |           5 | True          |
| Alabama           | $+6.0M           | $+5.1M        | $+6.8M         |             4 |          3 |           6 | True          |
| Texas Tech        | $+5.6M           | $+4.9M        | $+6.3M         |             5 |          4 |           7 | True          |
| Missouri          | $+4.8M           | $+4.3M        | $+5.3M         |             7 |          6 |           9 | True          |
| Indiana           | $+4.6M           | $+3.9M        | $+5.4M         |             8 |          5 |          11 | True          |
| Kentucky          | $+4.6M           | $+4.0M        | $+5.3M         |             8 |          6 |          10 | True          |
| Oklahoma State    | $+4.6M           | $+3.6M        | $+5.6M         |             8 |          5 |          11 | True          |
| Wake Forest       | $+4.2M           | $+3.3M        | $+5.1M         |             9 |          6 |          12 | True          |
| Louisville        | $+3.6M           | $+2.8M        | $+4.3M         |            11 |          9 |          15 | True          |
| Notre Dame        | $+3.0M           | $+2.0M        | $+4.1M         |            12 |         10 |          19 | True          |
| Georgia           | $+2.8M           | $+1.8M        | $+3.8M         |            14 |         11 |          22 | True          |
| SMU               | $+2.6M           | $+1.8M        | $+3.4M         |            15 |         12 |          21 | True          |
| Northwestern      | $+2.6M           | $+2.0M        | $+3.1M         |            16 |         13 |          20 | True          |
| South Carolina    | $+2.4M           | $+1.4M        | $+3.3M         |            17 |         12 |          26 | True          |
| West Virginia     | $+2.2M           | $+1.5M        | $+3.0M         |            18 |         14 |          25 | True          |
| Iowa              | $+2.2M           | $+1.7M        | $+2.8M         |            19 |         13 |          23 | True          |
| Houston           | $+2.2M           | $+1.3M        | $+2.9M         |            18 |         14 |          25 | True          |
| Cincinnati        | $+2.1M           | $+1.2M        | $+2.8M         |            20 |         14 |          27 | True          |
| Penn State        | $+1.7M           | $+1.0M        | $+2.4M         |            23 |         18 |          29 | True          |
| North Carolina    | $+1.6M           | $+0.9M        | $+2.3M         |            24 |         17 |          29 | True          |
| Stanford          | $+1.5M           | $+0.9M        | $+2.2M         |            24 |         19 |          29 | True          |
| Arizona           | $+1.5M           | $+0.6M        | $+2.2M         |            25 |         19 |          32 | True          |
| TCU               | $+1.4M           | $+0.5M        | $+2.4M         |            25 |         17 |          33 | True          |
| Duke              | $+1.3M           | $+0.0M        | $+2.5M         |            26 |         16 |          35 | True          |
| Virginia Tech     | $+1.3M           | $+0.1M        | $+2.5M         |            26 |         16 |          34 | True          |
| Ohio State        | $+1.2M           | $+0.3M        | $+2.2M         |            27 |         19 |          32 | True          |
| BYU               | $+1.2M           | $+0.4M        | $+1.9M         |            27 |         21 |          33 | True          |
| Washington        | $+1.1M           | $+0.5M        | $+1.8M         |            28 |         21 |          32 | True          |
| Oklahoma          | $+1.1M           | $+0.4M        | $+1.7M         |            28 |         22 |          32 | True          |
| Florida           | $+0.6M           | $-0.3M        | $+1.4M         |            31 |         25 |          36 | False         |
| Nebraska          | $+0.1M           | $-0.5M        | $+0.8M         |            34 |         30 |          38 | False         |
| Wisconsin         | $+0.1M           | $-0.7M        | $+0.9M         |            34 |         29 |          39 | False         |
| Tennessee         | $-0.1M           | $-0.9M        | $+0.6M         |            36 |         31 |          40 | False         |
| Texas             | $-0.1M           | $-0.8M        | $+0.6M         |            36 |         31 |          39 | False         |
| Illinois          | $-0.2M           | $-0.8M        | $+0.5M         |            36 |         32 |          39 | False         |
| Iowa State        | $-0.3M           | $-1.0M        | $+0.5M         |            36 |         32 |          41 | False         |
| Syracuse          | $-0.6M           | $-1.3M        | $+0.0M         |            39 |         34 |          43 | False         |
| Oregon            | $-1.0M           | $-1.5M        | $-0.4M         |            41 |         38 |          45 | True          |
| Mississippi State | $-1.0M           | $-1.6M        | $-0.5M         |            41 |         38 |          46 | True          |
| Auburn            | $-1.1M           | $-1.7M        | $-0.6M         |            42 |         38 |          45 | True          |
| Purdue            | $-1.4M           | $-1.8M        | $-1.1M         |            44 |         41 |          47 | True          |
| Pittsburgh        | $-1.4M           | $-2.0M        | $-1.0M         |            44 |         41 |          48 | True          |
| Kansas            | $-1.4M           | $-2.2M        | $-0.6M         |            45 |         39 |          49 | True          |
| USC               | $-1.7M           | $-2.5M        | $-1.0M         |            46 |         41 |          51 | True          |
| Georgia Tech      | $-1.7M           | $-2.4M        | $-1.0M         |            46 |         41 |          50 | True          |
| NC State          | $-1.8M           | $-2.5M        | $-1.2M         |            47 |         42 |          51 | True          |
| Kansas State      | $-2.1M           | $-2.5M        | $-1.8M         |            49 |         46 |          52 | True          |
| Baylor            | $-2.2M           | $-2.8M        | $-1.7M         |            50 |         47 |          52 | True          |
| Florida State     | $-2.2M           | $-2.8M        | $-1.7M         |            50 |         46 |          54 | True          |
| Ole Miss          | $-2.8M           | $-3.5M        | $-2.3M         |            53 |         50 |          57 | True          |
| UCLA              | $-2.9M           | $-3.5M        | $-2.3M         |            53 |         50 |          56 | True          |
| Colorado          | $-2.9M           | $-3.7M        | $-2.1M         |            54 |         49 |          57 | True          |
| Vanderbilt        | $-3.1M           | $-3.6M        | $-2.6M         |            55 |         52 |          57 | True          |
| Maryland          | $-3.1M           | $-3.6M        | $-2.7M         |            55 |         53 |          57 | True          |
| Arizona State     | $-3.4M           | $-4.2M        | $-2.7M         |            57 |         53 |          59 | True          |
| Virginia          | $-4.0M           | $-4.5M        | $-3.6M         |            59 |         57 |          61 | True          |
| Michigan State    | $-4.1M           | $-4.6M        | $-3.6M         |            59 |         57 |          62 | True          |
| Boston College    | $-4.3M           | $-5.0M        | $-3.5M         |            60 |         57 |          63 | True          |
| Clemson           | $-4.5M           | $-5.1M        | $-3.9M         |            61 |         58 |          63 | True          |
| Minnesota         | $-4.7M           | $-5.2M        | $-4.2M         |            62 |         59 |          64 | True          |
| Michigan          | $-4.8M           | $-5.5M        | $-4.2M         |            63 |         60 |          64 | True          |
| California        | $-5.0M           | $-5.7M        | $-4.2M         |            63 |         60 |          64 | True          |
| Arkansas          | $-6.1M           | $-6.7M        | $-5.3M         |            65 |         64 |          66 | True          |
| Texas A&M         | $-7.0M           | $-7.7M        | $-6.1M         |            66 |         65 |          67 | True          |
| UCF               | $-7.3M           | $-8.2M        | $-6.7M         |            67 |         66 |          67 | True          |
| Rutgers           | $-8.3M           | $-8.7M        | $-7.6M         |            68 |         67 |          68 | True          |
