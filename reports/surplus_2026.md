# Surplus value, 2026

What each A4 roster delivers on the field against what it would cost at market rates. On-field value comes from SP+ team ratings for all 138 FBS teams: a regression of each unit's rating (offense, defense, special teams) on its position groups' quality (starters' scores above a national replacement level, weights kept non-negative) prices each position in rating points. The player score's weights are learned the same way, by cross-validation against every team's rating, so no selection is involved. Points are priced at the A4 market: **$626,293 per rating point** (total A4 roster market value / total A4 points). Market value uses last season's production (what was known when deals were struck); on-field points use this season's. Team totals only. Method: [`docs/ESTIMATION.md`](../docs/ESTIMATION.md).

## Weights learned from team results

Out-of-sample R² of each unit's regression (5 folds) under the best weights on a 0.1 grid, against the prior weights the market value uses.

| unit          |   production |   rating |   class year |   R² learned |   R² prior weights |
|:--------------|-------------:|---------:|-------------:|-------------:|-------------------:|
| offense       |         0.70 |     0.10 |         0.20 |         0.73 |               0.51 |
| defense       |         0.30 |     0.20 |         0.50 |         0.42 |               0.41 |
| special teams |         0.00 |     0.90 |         0.10 |         0.03 |               0.03 |

## What each position is worth

The average team's points from each position's starters (and rotation), above replacement. Summed, player quality correlates 0.82 with SP+ overall team ratings.

| unit          | position          |   starters |   points per starter group |
|:--------------|:------------------|-----------:|---------------------------:|
| offense       | Quarterback       |          1 |                        5.5 |
| offense       | Running Back      |          1 |                        2.0 |
| offense       | Wide Receiver     |          3 |                        2.1 |
| offense       | Tight End         |          1 |                        0.5 |
| offense       | Offensive Lineman |          5 |                        0.8 |
| defense       | Defensive Lineman |          4 |                        3.2 |
| defense       | Linebacker        |          3 |                        4.2 |
| defense       | Defensive Back    |          4 |                        0.4 |
| special teams | Kicker            |          1 |                        0.2 |
| special teams | Punter            |          1 |                        0.0 |

## Surplus by program

On-field value minus market value. One rating point is about 0.30 wins over a 12-game season.

|   rank | program           | conference       | market value   |   on-field points | on-field value   | surplus   |   points per $1M |   SP+ |
|-------:|:------------------|:-----------------|:---------------|------------------:|:-----------------|:----------|-----------------:|------:|
|      1 | Miami             | ACC              | $19.3M         |              47.3 | $29.6M           | +$10.4M   |              2.5 |  24.7 |
|      2 | Louisville        | ACC              | $14.0M         |              34.5 | $21.6M           | +$7.6M    |              2.5 |  17.2 |
|      3 | LSU               | SEC              | $20.9M         |              45.2 | $28.3M           | +$7.4M    |              2.2 |  20.0 |
|      4 | Utah              | Big 12           | $14.2M         |              33.2 | $20.8M           | +$6.6M    |              2.3 |  23.8 |
|      5 | Notre Dame        | FBS Independents | $21.3M         |              44.2 | $27.7M           | +$6.4M    |              2.1 |  25.4 |
|      6 | Ohio State        | Big Ten          | $21.2M         |              43.6 | $27.3M           | +$6.1M    |              2.1 |  25.1 |
|      7 | Wake Forest       | ACC              | $12.8M         |              28.9 | $18.1M           | +$5.3M    |              2.3 |  25.4 |
|      8 | Oklahoma State    | Big 12           | $15.5M         |              32.9 | $20.6M           | +$5.1M    |              2.1 |  14.1 |
|      9 | Missouri          | SEC              | $15.5M         |              32.4 | $20.3M           | +$4.8M    |              2.1 |  10.3 |
|     10 | Alabama           | SEC              | $20.2M         |              39.3 | $24.6M           | +$4.4M    |              1.9 |  23.8 |
|     11 | Georgia           | SEC              | $23.6M         |              44.6 | $27.9M           | +$4.3M    |              1.9 |  36.0 |
|     12 | Duke              | ACC              | $12.2M         |              25.9 | $16.2M           | +$4.0M    |              2.1 |   6.6 |
|     13 | Texas Tech        | Big 12           | $16.5M         |              32.8 | $20.5M           | +$4.0M    |              2.0 |  21.1 |
|     14 | Indiana           | Big Ten          | $14.4M         |              28.7 | $18.0M           | +$3.5M    |              2.0 |  22.9 |
|     15 | Florida           | SEC              | $18.1M         |              34.2 | $21.4M           | +$3.3M    |              1.9 |  10.0 |
|     16 | South Carolina    | SEC              | $17.2M         |              32.1 | $20.1M           | +$2.9M    |              1.9 |   8.5 |
|     17 | BYU               | Big 12           | $12.4M         |              24.2 | $15.2M           | +$2.7M    |              1.9 |  20.5 |
|     18 | Auburn            | SEC              | $16.6M         |              30.8 | $19.3M           | +$2.7M    |              1.9 |  10.6 |
|     19 | Northwestern      | Big Ten          | $14.7M         |              27.6 | $17.3M           | +$2.6M    |              1.9 |  10.5 |
|     20 | Kentucky          | SEC              | $14.5M         |              27.1 | $17.0M           | +$2.5M    |              1.9 |   6.8 |
|     21 | Cincinnati        | Big 12           | $13.2M         |              24.8 | $15.5M           | +$2.3M    |              1.9 |  -2.2 |
|     22 | Houston           | Big 12           | $14.3M         |              26.1 | $16.4M           | +$2.1M    |              1.8 |  13.2 |
|     23 | Oregon            | Big Ten          | $18.9M         |              33.5 | $21.0M           | +$2.1M    |              1.8 |  19.3 |
|     24 | Ole Miss          | SEC              | $20.0M         |              34.6 | $21.7M           | +$1.7M    |              1.7 |  17.6 |
|     25 | Texas             | SEC              | $21.8M         |              36.7 | $23.0M           | +$1.2M    |              1.7 |  23.0 |
|     26 | Mississippi State | SEC              | $15.8M         |              26.3 | $16.5M           | +$0.7M    |              1.7 |   2.3 |
|     27 | Arizona           | Big 12           | $12.7M         |              21.3 | $13.3M           | +$0.7M    |              1.7 |  17.8 |
|     28 | Stanford          | ACC              | $12.5M         |              20.5 | $12.8M           | +$0.3M    |              1.6 |  -7.1 |
|     29 | USC               | Big Ten          | $19.5M         |              31.6 | $19.8M           | +$0.3M    |              1.6 |  17.7 |
|     30 | Washington        | Big Ten          | $14.0M         |              22.7 | $14.2M           | +$0.2M    |              1.6 |  10.1 |
|     31 | SMU               | ACC              | $15.1M         |              24.4 | $15.3M           | +$0.1M    |              1.6 |   7.7 |
|     32 | Oklahoma          | SEC              | $17.5M         |              28.0 | $17.5M           | +$0.1M    |              1.6 |  10.0 |
|     33 | Penn State        | Big Ten          | $16.0M         |              25.7 | $16.1M           | +$0.0M    |              1.6 |  11.1 |
|     34 | North Carolina    | ACC              | $13.6M         |              21.8 | $13.7M           | +$0.0M    |              1.6 |   3.5 |
|     35 | West Virginia     | Big 12           | $14.9M         |              23.5 | $14.7M           | -$0.2M    |              1.6 |  -5.9 |
|     36 | Virginia Tech     | ACC              | $16.2M         |              25.3 | $15.8M           | -$0.3M    |              1.6 |  -0.4 |
|     37 | Nebraska          | Big Ten          | $16.6M         |              25.2 | $15.8M           | -$0.8M    |              1.5 |  12.9 |
|     38 | Iowa              | Big Ten          | $13.4M         |              20.1 | $12.6M           | -$0.9M    |              1.5 |  20.3 |
|     39 | UCLA              | Big Ten          | $16.5M         |              25.0 | $15.6M           | -$0.9M    |              1.5 |  15.5 |
|     40 | Tennessee         | SEC              | $18.8M         |              28.5 | $17.9M           | -$0.9M    |              1.5 |  23.7 |
|     41 | Kansas            | Big 12           | $13.8M         |              20.2 | $12.7M           | -$1.1M    |              1.5 |   3.2 |
|     42 | Pittsburgh        | ACC              | $12.7M         |              18.1 | $11.3M           | -$1.4M    |              1.4 |   3.6 |
|     43 | Arizona State     | Big 12           | $14.5M         |              20.6 | $12.9M           | -$1.6M    |              1.4 |  -0.3 |
|     44 | Baylor            | Big 12           | $13.9M         |              19.5 | $12.2M           | -$1.7M    |              1.4 |   8.7 |
|     45 | Kansas State      | Big 12           | $14.4M         |              20.3 | $12.7M           | -$1.7M    |              1.4 |   2.4 |
|     46 | Colorado          | Big 12           | $14.5M         |              20.0 | $12.5M           | -$2.0M    |              1.4 |  -2.7 |
|     47 | Wisconsin         | Big Ten          | $14.5M         |              19.9 | $12.5M           | -$2.0M    |              1.4 |  13.9 |
|     48 | Iowa State        | Big 12           | $13.4M         |              18.1 | $11.4M           | -$2.1M    |              1.4 |  -1.0 |
|     49 | TCU               | Big 12           | $13.3M         |              17.6 | $11.1M           | -$2.2M    |              1.3 |   2.3 |
|     50 | Maryland          | Big Ten          | $13.6M         |              17.8 | $11.2M           | -$2.4M    |              1.3 |  -2.9 |
|     51 | Syracuse          | ACC              | $15.3M         |              20.3 | $12.7M           | -$2.5M    |              1.3 |  -7.2 |
|     52 | Illinois          | Big Ten          | $13.5M         |              17.1 | $10.7M           | -$2.8M    |              1.3 |   3.7 |
|     53 | Georgia Tech      | ACC              | $14.0M         |              17.5 | $10.9M           | -$3.0M    |              1.2 | -11.3 |
|     54 | Purdue            | Big Ten          | $13.3M         |              16.1 | $10.1M           | -$3.2M    |              1.2 |  -8.5 |
|     55 | Clemson           | ACC              | $18.0M         |              23.3 | $14.6M           | -$3.4M    |              1.3 |   2.6 |
|     56 | NC State          | ACC              | $15.4M         |              19.0 | $11.9M           | -$3.6M    |              1.2 |  -2.4 |
|     57 | Florida State     | ACC              | $14.7M         |              17.3 | $10.8M           | -$3.9M    |              1.2 |   2.2 |
|     58 | California        | ACC              | $13.5M         |              15.3 | $9.6M            | -$4.0M    |              1.1 | -13.9 |
|     59 | Virginia          | ACC              | $15.1M         |              16.5 | $10.3M           | -$4.8M    |              1.1 |   8.8 |
|     60 | Vanderbilt        | SEC              | $14.4M         |              15.3 | $9.6M            | -$4.8M    |              1.1 |  -3.0 |
|     61 | Michigan          | Big Ten          | $19.2M         |              22.8 | $14.3M           | -$4.9M    |              1.2 |   2.4 |
|     62 | Arkansas          | SEC              | $14.6M         |              14.6 | $9.2M            | -$5.4M    |              1.0 |  -6.0 |
|     63 | UCF               | Big 12           | $13.2M         |              12.1 | $7.6M            | -$5.7M    |              0.9 |   0.5 |
|     64 | Michigan State    | Big Ten          | $11.9M         |               9.6 | $6.0M            | -$5.9M    |              0.8 |  -4.6 |
|     65 | Minnesota         | Big Ten          | $15.0M         |              14.3 | $9.0M            | -$6.0M    |              0.9 |  -3.0 |
|     66 | Boston College    | ACC              | $13.3M         |              11.5 | $7.2M            | -$6.1M    |              0.9 | -11.5 |
|     67 | Rutgers           | Big Ten          | $15.2M         |              13.8 | $8.6M            | -$6.6M    |              0.9 | -11.3 |
|     68 | Texas A&M         | SEC              | $21.2M         |              18.3 | $11.4M           | -$9.8M    |              0.9 |   4.1 |

## By conference

| conference       |   programs | surplus   |   efficiency |
|:-----------------|-----------:|:----------|-------------:|
| ACC              |         17 | -$0.3M    |          1.6 |
| Big 12           |         16 | +$0.3M    |          1.6 |
| Big Ten          |         18 | -$1.2M    |          1.4 |
| FBS Independents |          1 | +$6.4M    |          2.1 |
| SEC              |         16 | +$0.9M    |          1.7 |

## Limits

- This season's production partly reflects team quality, so strong teams' players look productive; the regression measures that association, not cause.
- Offensive linemen and specialists have no individual production; special teams show almost no signal.
- Market value is a market price for the roster, not what the school pays; surplus is relative to that price.
- Ratings are SP+ as of this pull, mid-season.