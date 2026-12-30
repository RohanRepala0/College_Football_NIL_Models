# Football model review

Stress tests for the football models before reading insights off them. Method: [`src/nilmodel/football_validation.py`](../src/nilmodel/football_validation.py). Rerun with `nil validate-football`.

## Verdicts

| output                                                 | status           | evidence                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
|:-------------------------------------------------------|:-----------------|:-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Offer check: revenue share, inside the published range | Ready            | Published values left out of the curve land within 1.5 percentile points on average.                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| Offer check: NIL Go                                    | Use with caution | Published values left out of the curve miss by 11 percentile points on average, because NIL pay comes in flat amounts with wide gaps.                                                                                                                                                                                                                                                                                                                                                                                    |
| Pay above the published 90th percentile                | Use with caution | Quote a range. In revenue share the A4 quarterback 99th percentile is $2.6M, the lowest that fits press reports of deals, and could be as high as $5.8M. In NIL Go's own tables it is $5.2M to $9.5M.                                                                                                                                                                                                                                                                                                                    |
| Least an average A4 program pays                       | Ready            | Needs no model: it follows from the published percentiles.                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| Roster market value                                    | Ready            | Programs keep nearly the same order when the assumptions change (rank correlation 0.95 or better), and a typical value moves 5%. Each value carries a range about 30% wide.                                                                                                                                                                                                                                                                                                                                              |
| Roster surplus                                         | Ready            | 57 of 68 programs stay in surplus, or in deficit, in at least nine of ten reruns. With players shuffled between teams the model explains nothing (R² -0.05, against 0.63 with real rosters).                                                                                                                                                                                                                                                                                                                             |
| On-field value across seasons                          | Ready            | Built on 2025 alone, the model predicts 2026 team ratings as well as one built on 2026 (R² 0.65 to 0.68, correlation up to 0.83).                                                                                                                                                                                                                                                                                                                                                                                        |
| Position values                                        | Use with caution | Quarterback (5.6 to 8.6 rating points), offensive line, linebacker and running back hold steady. Defensive backs come out at zero in 20% of reruns and wide receivers in 36%, so those two can't be valued.                                                                                                                                                                                                                                                                                                              |
| Comparisons within one conference                      | Use with caution | Rankings across FBS are firmer than within a conference. For a conference the model hasn't seen, predicted and actual ratings correlate 0.47 at worst (Big 12) and 0.86 at best (Big Ten).                                                                                                                                                                                                                                                                                                                               |
| Preseason market value as a guide to results           | Use with caution | It explains about 33% of how A4 teams have played (correlation 0.57).                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| Player-score weights                                   | Use with caution | Read them as production first, not as exact shares: production 0.9, recruiting or portal rating 0.1, class year 0.0. One set covers 2025 and 2026, and gives up at most 0.01 R² against each team rating's own best.                                                                                                                                                                                                                                                                                                     |
| Transfer portal: player production                     | Use with caution | Production repeats: 75% of top-third producers who stayed put were top third again, where chance would give a third. It isn't adjusted for opponents, and offensive linemen have none. 98% of entries match a roster.                                                                                                                                                                                                                                                                                                    |
| Cost to keep returning players                         | Use with caution | The rule for who can come back held last cycle: 88% of the market value it said could stay, outside the portal, was on the same roster the next fall. Another 27% of the value that could return left through the portal, and the rule can't see who enters the draft.                                                                                                                                                                                                                                                   |
| Seasons left on a roster                               | Use with caution | Enrollment years come from recruiting records for 73% of players. Where a player has both, their first roster gives the same year 99.5% of the time, and portal entries and recruiting records agree on who is a transfer for 98%. A step's share of the value typically has a 12-point range. It counts eligibility, not contracts, which aren't public.                                                                                                                                                                |
| Risk of leaving                                        | Use with caution | Built on one portal cycle and tested on the other, with about a quarter of the entries in, program totals correlate 0.73 and 0.80 with what was finally lost, and the part still to come 0.41 and 0.44. Totals miss by 7 points on average, and 81% fall inside the 80% range. So far this cycle its order of programs correlates 0.36 with who has left. It barely tells players apart (it ranks a leaver above a stayer 66% of the time), so none is shown. Two cycles is a short record, and the draft isn't covered. |
| Individual player values                               | Not ready        | No individual contracts exist to test against, so only program totals are shown.                                                                                                                                                                                                                                                                                                                                                                                                                                         |

## Quality gates

The weekly job stops before publishing when one fails.

| check                                                           |   value |   threshold | passed   | note   |
|:----------------------------------------------------------------|--------:|------------:|:---------|:-------|
| A4 rosters match the CSC's rostered count within 5%             |    0.00 |        0.05 | pass     |        |
| A4 players with a recruiting or portal rating                   |    0.75 |        0.60 | pass     |        |
| The model explains every team rating (R²)                       |    0.57 |        0.45 | pass     |        |
| Shuffled rosters explain nothing (R²)                           |    0.07 |        0.15 | pass     |        |
| Last season's model predicts this season (R²)                   |    0.65 |        0.40 | pass     |        |
| Programs in surplus, or in deficit, under all four ratings      |    0.96 |        0.75 | pass     |        |
| Surplus order holds from the last saved week (rank correlation) |    0.96 |        0.80 | pass     |        |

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

| variant                                                         |   rank_corr_with_shown |   median_abs_change |   max_abs_change |   total_change |
|:----------------------------------------------------------------|-----------------------:|--------------------:|-----------------:|---------------:|
| Public data ranks players less accurately (0.43 instead of 0.5) |                  0.996 |               0.020 |            0.047 |         -0.001 |
| Public data ranks players more accurately (0.66 instead of 0.5) |                  0.985 |               0.044 |            0.109 |          0.001 |
| Player scores weighted to fit team results                      |                  0.954 |               0.051 |            0.146 |          0.000 |

## On-field value

Placebo: players dealt to random teams within their position.

| source   | label    |   cv_r2 |   placebo_mean |   placebo_max |
|:---------|:---------|--------:|---------------:|--------------:|
| sp       | SP+      |   0.609 |         -0.043 |         0.066 |
| fpi      | ESPN FPI |   0.691 |         -0.056 |        -0.016 |
| srs      | SRS      |   0.660 |         -0.054 |         0.015 |
| elo      | Elo      |   0.574 |         -0.050 |         0.028 |

Leave one conference out (correlation of predicted and actual ratings):

| held_out   |   elo |   fpi |   sp |   srs |
|:-----------|------:|------:|-----:|------:|
| ACC        |  0.57 |  0.61 | 0.67 |  0.59 |
| Big 12     |  0.42 |  0.47 | 0.49 |  0.49 |
| Big Ten    |  0.83 |  0.91 | 0.85 |  0.85 |
| Non-A4     |  0.61 |  0.65 | 0.64 |  0.68 |
| SEC        |  0.66 |  0.81 | 0.80 |  0.80 |

Position values, bootstrap over teams (200 resamples, four ratings): average points per team from each group, median and 10th to 90th percentile.

| group             |   median |   low |   high |   zero_share |
|:------------------|---------:|------:|-------:|-------------:|
| Quarterback       |     7.00 |  5.61 |   8.58 |         0.00 |
| Running Back      |     1.97 |  1.25 |   2.69 |         0.00 |
| Wide Receiver     |     0.61 |  0.00 |   2.67 |         0.36 |
| Tight End         |     1.08 |  0.10 |   2.04 |         0.08 |
| Offensive Lineman |     3.70 |  2.78 |   4.61 |         0.00 |
| Defensive Lineman |     2.69 |  0.80 |   4.63 |         0.03 |
| Linebacker        |     4.66 |  2.51 |   6.70 |         0.00 |
| Defensive Back    |     1.00 |  0.00 |   2.79 |         0.20 |
| Kicker            |     0.95 |  0.00 |   1.90 |         0.10 |
| Punter            |     0.91 |  0.09 |   1.70 |         0.08 |

Out of season: fit on 2025 (136 teams, weights {'production': 0.9, 'rating': 0.1, 'experience': 0.0}, CV R² 0.68), predicting 2026.

| target                               |   teams |    r2 |   corr |
|:-------------------------------------|--------:|------:|-------:|
| SP+ 2026                             |     138 | 0.649 |  0.807 |
| median of the four published ratings |     138 | 0.681 |  0.830 |

## Program surplus under resampling

| team              | surplus_median   | surplus_low   | surplus_high   |   rank_median |   rank_low |   rank_high | sign_stable   |
|:------------------|:-----------------|:--------------|:---------------|--------------:|-----------:|------------:|:--------------|
| Utah              | $+8.0M           | $+7.4M        | $+8.7M         |             1 |          1 |           2 | True          |
| Miami             | $+7.2M           | $+6.3M        | $+8.1M         |             2 |          1 |           3 | True          |
| LSU               | $+6.2M           | $+5.4M        | $+7.1M         |             3 |          2 |           5 | True          |
| Wake Forest       | $+5.4M           | $+4.5M        | $+6.3M         |             5 |          3 |           7 | True          |
| Missouri          | $+5.3M           | $+4.7M        | $+5.8M         |             5 |          4 |           7 | True          |
| Oklahoma State    | $+5.0M           | $+4.2M        | $+6.1M         |             6 |          3 |           9 | True          |
| Kentucky          | $+4.7M           | $+4.1M        | $+5.4M         |             7 |          4 |          10 | True          |
| Louisville        | $+4.2M           | $+3.6M        | $+5.0M         |             9 |          6 |          11 | True          |
| Alabama           | $+4.2M           | $+3.3M        | $+5.1M         |             9 |          6 |          12 | True          |
| Texas Tech        | $+3.8M           | $+3.2M        | $+4.5M         |            10 |          8 |          13 | True          |
| Indiana           | $+3.4M           | $+2.7M        | $+4.2M         |            12 |          9 |          17 | True          |
| Northwestern      | $+3.1M           | $+2.5M        | $+3.6M         |            13 |         11 |          16 | True          |
| Notre Dame        | $+3.1M           | $+2.1M        | $+4.3M         |            13 |          9 |          19 | True          |
| SMU               | $+2.9M           | $+2.1M        | $+3.7M         |            14 |         11 |          20 | True          |
| West Virginia     | $+2.7M           | $+1.9M        | $+3.5M         |            16 |         12 |          21 | True          |
| Houston           | $+2.6M           | $+1.8M        | $+3.3M         |            16 |         12 |          22 | True          |
| South Carolina    | $+2.3M           | $+1.3M        | $+3.1M         |            18 |         14 |          26 | True          |
| North Carolina    | $+2.2M           | $+1.4M        | $+2.9M         |            19 |         14 |          25 | True          |
| Georgia           | $+2.1M           | $+1.1M        | $+3.3M         |            19 |         14 |          27 | True          |
| Arizona           | $+2.1M           | $+1.2M        | $+2.8M         |            20 |         16 |          27 | True          |
| Duke              | $+2.0M           | $+0.7M        | $+3.2M         |            20 |         13 |          29 | True          |
| Stanford          | $+1.8M           | $+1.3M        | $+2.5M         |            22 |         18 |          26 | True          |
| Cincinnati        | $+1.6M           | $+0.8M        | $+2.3M         |            24 |         19 |          29 | True          |
| Virginia Tech     | $+1.6M           | $+0.5M        | $+2.7M         |            23 |         15 |          32 | True          |
| Penn State        | $+1.6M           | $+0.9M        | $+2.3M         |            24 |         19 |          29 | True          |
| TCU               | $+1.4M           | $+0.4M        | $+2.4M         |            25 |         18 |          32 | True          |
| Iowa              | $+1.3M           | $+0.7M        | $+1.9M         |            26 |         22 |          31 | True          |
| Washington        | $+1.2M           | $+0.6M        | $+1.9M         |            27 |         21 |          31 | True          |
| Oklahoma          | $+1.0M           | $+0.3M        | $+1.6M         |            29 |         23 |          33 | True          |
| Ohio State        | $+0.8M           | $-0.1M        | $+1.8M         |            29 |         22 |          35 | False         |
| Florida           | $+0.6M           | $-0.2M        | $+1.3M         |            31 |         26 |          36 | False         |
| Nebraska          | $+0.3M           | $-0.4M        | $+1.0M         |            33 |         28 |          38 | False         |
| BYU               | $+0.2M           | $-0.6M        | $+0.9M         |            34 |         29 |          38 | False         |
| Illinois          | $+0.2M           | $-0.4M        | $+0.8M         |            33 |         29 |          38 | False         |
| Iowa State        | $+0.1M           | $-0.6M        | $+0.9M         |            34 |         29 |          38 | False         |
| Wisconsin         | $-0.0M           | $-0.8M        | $+0.8M         |            35 |         30 |          40 | False         |
| Mississippi State | $-0.5M           | $-1.1M        | $+0.1M         |            38 |         34 |          42 | False         |
| Syracuse          | $-0.6M           | $-1.4M        | $+0.1M         |            39 |         34 |          44 | False         |
| Kansas            | $-0.7M           | $-1.5M        | $+0.1M         |            39 |         34 |          46 | False         |
| Tennessee         | $-0.7M           | $-1.4M        | $+0.0M         |            39 |         35 |          45 | False         |
| Auburn            | $-0.8M           | $-1.3M        | $-0.3M         |            40 |         36 |          44 | True          |
| Pittsburgh        | $-1.0M           | $-1.5M        | $-0.5M         |            42 |         38 |          45 | True          |
| Purdue            | $-1.0M           | $-1.4M        | $-0.7M         |            42 |         39 |          45 | True          |
| Oregon            | $-1.5M           | $-2.0M        | $-1.0M         |            46 |         41 |          50 | True          |
| Georgia Tech      | $-1.6M           | $-2.3M        | $-0.8M         |            46 |         41 |          52 | True          |
| NC State          | $-1.7M           | $-2.4M        | $-1.1M         |            47 |         42 |          52 | True          |
| Baylor            | $-1.7M           | $-2.2M        | $-1.2M         |            47 |         44 |          50 | True          |
| USC               | $-1.7M           | $-2.6M        | $-1.0M         |            48 |         41 |          52 | True          |
| Texas             | $-1.9M           | $-2.5M        | $-1.2M         |            48 |         44 |          52 | True          |
| Kansas State      | $-1.9M           | $-2.2M        | $-1.5M         |            49 |         46 |          51 | True          |
| Florida State     | $-2.0M           | $-2.6M        | $-1.5M         |            49 |         45 |          53 | True          |
| Colorado          | $-2.6M           | $-3.4M        | $-1.7M         |            52 |         47 |          56 | True          |
| UCLA              | $-2.7M           | $-3.4M        | $-2.2M         |            54 |         50 |          56 | True          |
| Vanderbilt        | $-2.8M           | $-3.3M        | $-2.3M         |            54 |         51 |          57 | True          |
| Arizona State     | $-3.0M           | $-3.7M        | $-2.2M         |            55 |         51 |          58 | True          |
| Ole Miss          | $-3.0M           | $-3.6M        | $-2.5M         |            56 |         52 |          58 | True          |
| Maryland          | $-3.1M           | $-3.5M        | $-2.7M         |            56 |         53 |          58 | True          |
| Virginia          | $-3.8M           | $-4.2M        | $-3.3M         |            58 |         56 |          60 | True          |
| Boston College    | $-3.9M           | $-4.7M        | $-3.0M         |            59 |         55 |          62 | True          |
| Michigan State    | $-4.1M           | $-4.7M        | $-3.5M         |            60 |         58 |          62 | True          |
| Minnesota         | $-4.6M           | $-5.1M        | $-4.1M         |            61 |         59 |          63 | True          |
| Clemson           | $-4.7M           | $-5.4M        | $-4.0M         |            62 |         60 |          63 | True          |
| California        | $-5.2M           | $-5.9M        | $-4.4M         |            63 |         61 |          64 | True          |
| Michigan          | $-5.3M           | $-6.1M        | $-4.7M         |            64 |         62 |          65 | True          |
| Arkansas          | $-6.0M           | $-6.6M        | $-5.2M         |            65 |         64 |          65 | True          |
| UCF               | $-7.2M           | $-7.9M        | $-6.4M         |            66 |         66 |          67 | True          |
| Texas A&M         | $-7.7M           | $-8.4M        | $-6.8M         |            67 |         66 |          68 | True          |
| Rutgers           | $-8.1M           | $-8.6M        | $-7.5M         |            68 |         67 |          68 | True          |
