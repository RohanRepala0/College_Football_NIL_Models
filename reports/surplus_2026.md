# Surplus value, 2026

What each A4 roster delivers on the field against what it would cost at market rates. On-field value comes from SP+ team ratings for all 138 FBS teams: a regression of each unit's rating (offense, defense, special teams) on its position groups' quality (starters' scores above a national replacement level, weights kept non-negative) prices each position in rating points. The player score's weights are learned the same way, by cross-validation against every team's rating, so no selection is involved. Points are priced at the A4 market: **$669,534 per rating point** (total A4 roster market value / total A4 points). Market value uses last season's production (what was known when deals were struck); on-field points use this season's. Team totals only. Method: [`docs/ESTIMATION.md`](../docs/ESTIMATION.md).

## Weights learned from team results

Out-of-sample R² of each unit's regression (5 folds) under the best weights on a 0.1 grid, against the prior weights the market value uses.

| unit          |   production |   rating |   class year |   R² learned |   R² prior weights |
|:--------------|-------------:|---------:|-------------:|-------------:|-------------------:|
| offense       |         0.70 |     0.10 |         0.20 |         0.71 |               0.50 |
| defense       |         0.40 |     0.30 |         0.30 |         0.40 |               0.40 |
| special teams |         0.00 |     0.60 |         0.40 |         0.02 |               0.02 |

## What each position is worth

The average team's points from each position's starters (and rotation), above replacement. Summed, player quality correlates 0.81 with SP+ overall team ratings.

| unit          | position          |   starters |   points per starter group |
|:--------------|:------------------|-----------:|---------------------------:|
| offense       | Quarterback       |          1 |                        6.2 |
| offense       | Running Back      |          1 |                        1.9 |
| offense       | Wide Receiver     |          3 |                        1.5 |
| offense       | Tight End         |          1 |                        0.3 |
| offense       | Offensive Lineman |          5 |                        0.9 |
| defense       | Defensive Lineman |          4 |                        3.0 |
| defense       | Linebacker        |          3 |                        3.4 |
| defense       | Defensive Back    |          4 |                        0.6 |
| special teams | Kicker            |          1 |                        0.2 |
| special teams | Punter            |          1 |                        0.0 |

## Surplus by program

On-field value minus market value. One rating point is about 0.30 wins over a 12-game season.

|   rank | program           | conference       | market value   |   on-field points | on-field value   | surplus   |   points per $1M |   SP+ |
|-------:|:------------------|:-----------------|:---------------|------------------:|:-----------------|:----------|-----------------:|------:|
|      1 | Miami             | ACC              | $20.2M         |              43.1 | $28.9M           | +$8.7M    |              2.1 |  23.6 |
|      2 | Louisville        | ACC              | $14.6M         |              33.7 | $22.5M           | +$8.0M    |              2.3 |  17.3 |
|      3 | LSU               | SEC              | $22.2M         |              44.4 | $29.7M           | +$7.5M    |              2.0 |  20.0 |
|      4 | Utah              | Big 12           | $14.5M         |              32.9 | $22.0M           | +$7.5M    |              2.3 |  24.1 |
|      5 | Notre Dame        | FBS Independents | $22.4M         |              44.5 | $29.8M           | +$7.4M    |              2.0 |  25.5 |
|      6 | Ohio State        | Big Ten          | $22.6M         |              43.9 | $29.4M           | +$6.8M    |              1.9 |  25.1 |
|      7 | Wake Forest       | ACC              | $13.0M         |              28.9 | $19.3M           | +$6.3M    |              2.2 |  25.5 |
|      8 | Missouri          | SEC              | $16.0M         |              32.0 | $21.4M           | +$5.4M    |              2.0 |  10.3 |
|      9 | Oklahoma State    | Big 12           | $15.9M         |              31.7 | $21.2M           | +$5.3M    |              2.0 |  14.3 |
|     10 | Georgia           | SEC              | $25.0M         |              44.7 | $29.9M           | +$4.9M    |              1.8 |  36.1 |
|     11 | Duke              | ACC              | $12.5M         |              25.5 | $17.0M           | +$4.5M    |              2.0 |   6.6 |
|     12 | Florida           | SEC              | $18.9M         |              33.5 | $22.4M           | +$3.5M    |              1.8 |  10.0 |
|     13 | South Carolina    | SEC              | $18.0M         |              32.0 | $21.4M           | +$3.4M    |              1.8 |   8.5 |
|     14 | Alabama           | SEC              | $21.3M         |              36.8 | $24.6M           | +$3.3M    |              1.7 |  23.4 |
|     15 | Auburn            | SEC              | $17.2M         |              30.6 | $20.5M           | +$3.2M    |              1.8 |  10.5 |
|     16 | Northwestern      | Big Ten          | $15.2M         |              27.4 | $18.4M           | +$3.2M    |              1.8 |  10.5 |
|     17 | Houston           | Big 12           | $14.8M         |              26.4 | $17.7M           | +$2.9M    |              1.8 |  13.4 |
|     18 | Kentucky          | SEC              | $14.9M         |              26.5 | $17.7M           | +$2.8M    |              1.8 |   6.7 |
|     19 | Oregon            | Big Ten          | $20.1M         |              33.2 | $22.2M           | +$2.1M    |              1.6 |  19.4 |
|     20 | Ole Miss          | SEC              | $21.1M         |              34.1 | $22.8M           | +$1.7M    |              1.6 |  17.7 |
|     21 | Texas Tech        | Big 12           | $17.1M         |              28.0 | $18.8M           | +$1.7M    |              1.6 |  20.5 |
|     22 | BYU               | Big 12           | $12.7M         |              21.5 | $14.4M           | +$1.7M    |              1.7 |  20.6 |
|     23 | Indiana           | Big Ten          | $14.9M         |              24.7 | $16.5M           | +$1.6M    |              1.6 |  21.4 |
|     24 | Mississippi State | SEC              | $16.2M         |              26.3 | $17.6M           | +$1.4M    |              1.6 |   2.3 |
|     25 | Cincinnati        | Big 12           | $13.5M         |              22.1 | $14.8M           | +$1.3M    |              1.6 |  -2.5 |
|     26 | Arizona           | Big 12           | $12.9M         |              21.0 | $14.0M           | +$1.2M    |              1.6 |  18.0 |
|     27 | USC               | Big Ten          | $20.2M         |              31.4 | $21.0M           | +$0.8M    |              1.6 |  17.7 |
|     28 | Stanford          | ACC              | $12.7M         |              20.2 | $13.5M           | +$0.8M    |              1.6 |  -7.0 |
|     29 | SMU               | ACC              | $15.6M         |              24.2 | $16.2M           | +$0.6M    |              1.6 |   7.8 |
|     30 | Washington        | Big Ten          | $14.5M         |              22.3 | $15.0M           | +$0.5M    |              1.5 |  10.2 |
|     31 | North Carolina    | ACC              | $14.0M         |              21.6 | $14.5M           | +$0.4M    |              1.5 |   3.6 |
|     32 | Oklahoma          | SEC              | $18.2M         |              27.7 | $18.5M           | +$0.4M    |              1.5 |  10.0 |
|     33 | Penn State        | Big Ten          | $16.7M         |              24.8 | $16.6M           | -$0.0M    |              1.5 |  11.2 |
|     34 | Nebraska          | Big Ten          | $17.0M         |              25.2 | $16.9M           | -$0.2M    |              1.5 |  12.9 |
|     35 | Texas             | SEC              | $23.2M         |              34.2 | $22.9M           | -$0.3M    |              1.5 |  24.4 |
|     36 | Virginia Tech     | ACC              | $16.5M         |              24.2 | $16.2M           | -$0.3M    |              1.5 |  -0.4 |
|     37 | Kansas            | Big 12           | $14.1M         |              20.2 | $13.5M           | -$0.5M    |              1.4 |   3.4 |
|     38 | West Virginia     | Big 12           | $15.0M         |              21.1 | $14.1M           | -$0.9M    |              1.4 |  -5.7 |
|     39 | UCLA              | Big Ten          | $17.1M         |              23.9 | $16.0M           | -$1.1M    |              1.4 |  15.5 |
|     40 | Pittsburgh        | ACC              | $12.9M         |              17.6 | $11.8M           | -$1.1M    |              1.4 |   3.7 |
|     41 | Baylor            | Big 12           | $14.2M         |              19.4 | $13.0M           | -$1.2M    |              1.4 |   8.9 |
|     42 | Kansas State      | Big 12           | $14.7M         |              20.2 | $13.5M           | -$1.2M    |              1.4 |   2.6 |
|     43 | Tennessee         | SEC              | $19.6M         |              26.7 | $17.9M           | -$1.7M    |              1.4 |  22.8 |
|     44 | Iowa State        | Big 12           | $13.7M         |              17.9 | $12.0M           | -$1.7M    |              1.3 |  -0.9 |
|     45 | Arizona State     | Big 12           | $14.8M         |              19.6 | $13.1M           | -$1.7M    |              1.3 |  -0.1 |
|     46 | Iowa              | Big Ten          | $13.7M         |              17.4 | $11.7M           | -$2.1M    |              1.3 |  19.1 |
|     47 | Colorado          | Big 12           | $15.0M         |              19.2 | $12.9M           | -$2.1M    |              1.3 |  -2.6 |
|     48 | Wisconsin         | Big Ten          | $14.9M         |              19.1 | $12.8M           | -$2.2M    |              1.3 |  14.0 |
|     49 | TCU               | Big 12           | $13.6M         |              16.9 | $11.3M           | -$2.3M    |              1.2 |   2.5 |
|     50 | Maryland          | Big Ten          | $13.9M         |              17.2 | $11.5M           | -$2.4M    |              1.2 |  -2.8 |
|     51 | Illinois          | Big Ten          | $13.8M         |              16.5 | $11.0M           | -$2.8M    |              1.2 |   3.8 |
|     52 | Purdue            | Big Ten          | $13.6M         |              15.9 | $10.7M           | -$2.9M    |              1.2 |  -8.6 |
|     53 | NC State          | ACC              | $15.9M         |              19.3 | $12.9M           | -$3.0M    |              1.2 |  -2.3 |
|     54 | Georgia Tech      | ACC              | $14.5M         |              17.1 | $11.4M           | -$3.1M    |              1.2 | -11.3 |
|     55 | Syracuse          | ACC              | $15.9M         |              19.0 | $12.7M           | -$3.2M    |              1.2 |  -7.2 |
|     56 | Florida State     | ACC              | $15.1M         |              17.3 | $11.6M           | -$3.6M    |              1.1 |   2.2 |
|     57 | Clemson           | ACC              | $18.8M         |              22.7 | $15.2M           | -$3.6M    |              1.2 |   2.6 |
|     58 | California        | ACC              | $13.9M         |              14.2 | $9.5M            | -$4.4M    |              1.0 | -13.9 |
|     59 | Vanderbilt        | SEC              | $14.7M         |              15.3 | $10.3M           | -$4.4M    |              1.1 |  -3.1 |
|     60 | Virginia          | ACC              | $15.5M         |              16.1 | $10.8M           | -$4.7M    |              1.0 |   8.9 |
|     61 | Arkansas          | SEC              | $15.0M         |              14.3 | $9.6M            | -$5.4M    |              0.9 |  -6.1 |
|     62 | Boston College    | ACC              | $13.5M         |              11.8 | $7.9M            | -$5.6M    |              0.9 | -11.4 |
|     63 | Michigan State    | Big Ten          | $12.1M         |               9.3 | $6.3M            | -$5.8M    |              0.8 |  -4.6 |
|     64 | UCF               | Big 12           | $13.5M         |              11.3 | $7.6M            | -$6.0M    |              0.8 |   0.6 |
|     65 | Minnesota         | Big Ten          | $15.4M         |              13.9 | $9.3M            | -$6.2M    |              0.9 |  -3.1 |
|     66 | Rutgers           | Big Ten          | $15.5M         |              13.0 | $8.7M            | -$6.8M    |              0.8 | -11.3 |
|     67 | Michigan          | Big Ten          | $19.9M         |              19.6 | $13.1M           | -$6.8M    |              1.0 |   2.4 |
|     68 | Texas A&M         | SEC              | $22.3M         |              18.3 | $12.3M           | -$10.0M   |              0.8 |   4.1 |

## By conference

| conference       |   programs | surplus   |   efficiency |
|:-----------------|-----------:|:----------|-------------:|
| ACC              |         17 | -$0.2M    |          1.5 |
| Big 12           |         16 | +$0.2M    |          1.5 |
| Big Ten          |         18 | -$1.3M    |          1.3 |
| FBS Independents |          1 | +$7.4M    |          2.0 |
| SEC              |         16 | +$1.0M    |          1.6 |

## Limits

- This season's production partly reflects team quality, so strong teams' players look productive; the regression measures that association, not cause.
- Offensive linemen and specialists have no individual production; special teams show almost no signal.
- Market value is a market price for the roster, not what the school pays; surplus is relative to that price.
- Ratings are SP+ as of this pull, mid-season.