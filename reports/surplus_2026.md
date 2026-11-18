# Surplus value, 2026

What each A4 roster delivers on the field against what it would cost at market rates. On-field value comes from SP+ team ratings for all 138 FBS teams: a regression of each unit's rating (offense, defense, special teams) on its position groups' quality (starters' scores above a national replacement level, weights kept non-negative) prices each position in rating points. The player score's weights are learned the same way, by cross-validation against every team's rating, so no selection is involved. Points are priced at the A4 market: **$705,378 per rating point** (total A4 roster market value / total A4 points). Market value uses last season's production (what was known when deals were struck); on-field points use this season's. Team totals only. Method: [`docs/ESTIMATION.md`](../docs/ESTIMATION.md).

## Weights learned from team results

Out-of-sample R² of each unit's regression (5 folds) under the best weights on a 0.1 grid, against the prior weights the market value uses.

| unit          |   production |   rating |   class year |   R² learned |   R² prior weights |
|:--------------|-------------:|---------:|-------------:|-------------:|-------------------:|
| offense       |         0.60 |     0.10 |         0.30 |         0.70 |               0.52 |
| defense       |         0.50 |     0.40 |         0.10 |         0.38 |               0.38 |
| special teams |         0.00 |     0.80 |         0.20 |        -0.00 |              -0.00 |

## What each position is worth

The average team's points from each position's starters (and rotation), above replacement. Summed, player quality correlates 0.79 with SP+ overall team ratings.

| unit          | position          |   starters |   points per starter group |
|:--------------|:------------------|-----------:|---------------------------:|
| offense       | Quarterback       |          1 |                        5.8 |
| offense       | Running Back      |          1 |                        2.0 |
| offense       | Wide Receiver     |          3 |                        1.0 |
| offense       | Tight End         |          1 |                        0.3 |
| offense       | Offensive Lineman |          5 |                        1.0 |
| defense       | Defensive Lineman |          4 |                        3.0 |
| defense       | Linebacker        |          3 |                        3.1 |
| defense       | Defensive Back    |          4 |                        0.1 |
| special teams | Kicker            |          1 |                        0.0 |
| special teams | Punter            |          1 |                        0.0 |

## Surplus by program

On-field value minus market value. One rating point is about 0.30 wins over a 12-game season.

|   rank | program           | conference       | market value   |   on-field points | on-field value   | surplus   |   points per $1M |   SP+ |
|-------:|:------------------|:-----------------|:---------------|------------------:|:-----------------|:----------|-----------------:|------:|
|      1 | LSU               | SEC              | $22.1M         |              44.5 | $31.4M           | +$9.2M    |              2.0 |  22.1 |
|      2 | Louisville        | ACC              | $14.2M         |              33.0 | $23.3M           | +$9.1M    |              2.3 |  17.1 |
|      3 | Notre Dame        | FBS Independents | $21.7M         |              42.4 | $29.9M           | +$8.2M    |              2.0 |  25.6 |
|      4 | Duke              | ACC              | $13.1M         |              29.3 | $20.6M           | +$7.5M    |              2.2 |  11.6 |
|      5 | Miami             | ACC              | $19.7M         |              38.0 | $26.8M           | +$7.2M    |              1.9 |  24.4 |
|      6 | Ohio State        | Big Ten          | $21.9M         |              40.3 | $28.4M           | +$6.6M    |              1.8 |  24.1 |
|      7 | South Carolina    | SEC              | $17.5M         |              32.0 | $22.5M           | +$5.1M    |              1.8 |  11.3 |
|      8 | Alabama           | SEC              | $21.1M         |              36.6 | $25.8M           | +$4.7M    |              1.7 |  22.9 |
|      9 | Utah              | Big 12           | $14.3M         |              26.6 | $18.7M           | +$4.4M    |              1.9 |  21.7 |
|     10 | Kentucky          | SEC              | $14.6M         |              26.5 | $18.7M           | +$4.1M    |              1.8 |   7.4 |
|     11 | Missouri          | SEC              | $15.8M         |              28.1 | $19.8M           | +$4.0M    |              1.8 |  10.7 |
|     12 | Oklahoma State    | Big 12           | $15.3M         |              27.2 | $19.2M           | +$3.9M    |              1.8 |  12.7 |
|     13 | Georgia           | SEC              | $24.3M         |              39.6 | $27.9M           | +$3.7M    |              1.6 |  31.3 |
|     14 | Northwestern      | Big Ten          | $14.8M         |              26.0 | $18.4M           | +$3.6M    |              1.8 |  10.7 |
|     15 | Florida           | SEC              | $18.3M         |              31.0 | $21.9M           | +$3.5M    |              1.7 |   6.6 |
|     16 | Houston           | Big 12           | $14.4M         |              24.3 | $17.2M           | +$2.8M    |              1.7 |  12.7 |
|     17 | Wake Forest       | ACC              | $13.0M         |              22.3 | $15.7M           | +$2.7M    |              1.7 |  22.6 |
|     18 | Auburn            | SEC              | $17.0M         |              27.9 | $19.7M           | +$2.6M    |              1.6 |   5.9 |
|     19 | Cincinnati        | Big 12           | $13.0M         |              22.1 | $15.6M           | +$2.6M    |              1.7 |   0.5 |
|     20 | SMU               | ACC              | $15.4M         |              25.3 | $17.8M           | +$2.4M    |              1.6 |  11.6 |
|     21 | Virginia Tech     | ACC              | $16.0M         |              25.6 | $18.0M           | +$2.1M    |              1.6 |   3.9 |
|     22 | USC               | Big Ten          | $19.7M         |              30.5 | $21.5M           | +$1.8M    |              1.6 |  14.0 |
|     23 | Mississippi State | SEC              | $16.2M         |              25.3 | $17.9M           | +$1.6M    |              1.6 |   0.8 |
|     24 | Oregon            | Big Ten          | $19.5M         |              29.3 | $20.7M           | +$1.2M    |              1.5 |  18.3 |
|     25 | Tennessee         | SEC              | $18.8M         |              28.2 | $19.9M           | +$1.2M    |              1.5 |  21.5 |
|     26 | Arizona           | Big 12           | $12.7M         |              19.5 | $13.8M           | +$1.1M    |              1.5 |  15.0 |
|     27 | Nebraska          | Big Ten          | $16.6M         |              25.0 | $17.6M           | +$1.0M    |              1.5 |  16.8 |
|     28 | North Carolina    | ACC              | $14.0M         |              20.7 | $14.6M           | +$0.6M    |              1.5 |   4.8 |
|     29 | BYU               | Big 12           | $12.4M         |              17.8 | $12.6M           | +$0.1M    |              1.4 |  18.0 |
|     30 | Ole Miss          | SEC              | $20.3M         |              28.8 | $20.3M           | +$0.0M    |              1.4 |  12.9 |
|     31 | Indiana           | Big Ten          | $14.5M         |              20.5 | $14.5M           | -$0.0M    |              1.4 |  23.1 |
|     32 | Texas Tech        | Big 12           | $16.8M         |              23.3 | $16.4M           | -$0.4M    |              1.4 |  19.4 |
|     33 | Washington        | Big Ten          | $14.2M         |              19.5 | $13.8M           | -$0.4M    |              1.4 |   9.7 |
|     34 | Texas             | SEC              | $22.7M         |              31.5 | $22.2M           | -$0.5M    |              1.4 |  22.4 |
|     35 | Stanford          | ACC              | $12.4M         |              16.9 | $11.9M           | -$0.5M    |              1.4 |  -9.3 |
|     36 | Oklahoma          | SEC              | $17.7M         |              24.2 | $17.1M           | -$0.6M    |              1.4 |   7.5 |
|     37 | UCLA              | Big Ten          | $16.8M         |              22.8 | $16.1M           | -$0.7M    |              1.4 |  21.1 |
|     38 | Iowa State        | Big 12           | $13.6M         |              18.2 | $12.8M           | -$0.8M    |              1.3 |   0.1 |
|     39 | West Virginia     | Big 12           | $15.1M         |              20.2 | $14.3M           | -$0.9M    |              1.3 |  -2.3 |
|     40 | Kansas            | Big 12           | $14.2M         |              18.7 | $13.2M           | -$1.0M    |              1.3 |   4.8 |
|     41 | Florida State     | ACC              | $15.1M         |              19.9 | $14.0M           | -$1.1M    |              1.3 |   6.3 |
|     42 | Kansas State      | Big 12           | $14.6M         |              19.2 | $13.5M           | -$1.1M    |              1.3 |   4.5 |
|     43 | Purdue            | Big Ten          | $13.2M         |              17.0 | $12.0M           | -$1.2M    |              1.3 |  -3.6 |
|     44 | Penn State        | Big Ten          | $16.7M         |              21.4 | $15.1M           | -$1.6M    |              1.3 |  12.2 |
|     45 | Pittsburgh        | ACC              | $12.9M         |              16.1 | $11.4M           | -$1.6M    |              1.2 |   8.8 |
|     46 | Arizona State     | Big 12           | $14.4M         |              18.1 | $12.8M           | -$1.7M    |              1.2 |   3.1 |
|     47 | Baylor            | Big 12           | $14.3M         |              18.0 | $12.7M           | -$1.7M    |              1.2 |  10.7 |
|     48 | Georgia Tech      | ACC              | $14.2M         |              17.7 | $12.5M           | -$1.7M    |              1.2 |  -5.8 |
|     49 | TCU               | Big 12           | $13.5M         |              16.0 | $11.3M           | -$2.2M    |              1.2 |   7.9 |
|     50 | Iowa              | Big Ten          | $13.0M         |              15.3 | $10.8M           | -$2.3M    |              1.2 |  17.4 |
|     51 | Syracuse          | ACC              | $15.5M         |              18.7 | $13.2M           | -$2.3M    |              1.2 |  -2.5 |
|     52 | Illinois          | Big Ten          | $13.5M         |              15.8 | $11.1M           | -$2.4M    |              1.2 |   6.9 |
|     53 | Clemson           | ACC              | $18.6M         |              22.6 | $16.0M           | -$2.7M    |              1.2 |   1.5 |
|     54 | NC State          | ACC              | $15.5M         |              17.5 | $12.4M           | -$3.2M    |              1.1 |  -1.7 |
|     55 | Colorado          | Big 12           | $14.9M         |              16.5 | $11.7M           | -$3.2M    |              1.1 |  -3.9 |
|     56 | Wisconsin         | Big Ten          | $14.7M         |              16.3 | $11.5M           | -$3.3M    |              1.1 |   8.3 |
|     57 | Maryland          | Big Ten          | $13.6M         |              14.5 | $10.2M           | -$3.4M    |              1.1 |  -0.9 |
|     58 | Vanderbilt        | SEC              | $14.7M         |              15.3 | $10.8M           | -$3.9M    |              1.0 |  -2.1 |
|     59 | Arkansas          | SEC              | $15.0M         |              14.5 | $10.2M           | -$4.8M    |              1.0 |  -1.2 |
|     60 | Michigan          | Big Ten          | $19.2M         |              20.4 | $14.4M           | -$4.9M    |              1.1 |   7.0 |
|     61 | California        | ACC              | $13.6M         |              12.1 | $8.6M            | -$5.1M    |              0.9 | -12.9 |
|     62 | Virginia          | ACC              | $15.1M         |              13.0 | $9.2M            | -$6.0M    |              0.9 |   4.1 |
|     63 | UCF               | Big 12           | $13.3M         |              10.3 | $7.3M            | -$6.0M    |              0.8 |   0.5 |
|     64 | Michigan State    | Big Ten          | $12.2M         |               8.5 | $6.0M            | -$6.2M    |              0.7 |  -2.9 |
|     65 | Rutgers           | Big Ten          | $15.3M         |              12.2 | $8.6M            | -$6.7M    |              0.8 | -11.2 |
|     66 | Minnesota         | Big Ten          | $15.3M         |              12.1 | $8.5M            | -$6.8M    |              0.8 |  -1.5 |
|     67 | Boston College    | ACC              | $13.4M         |               8.9 | $6.2M            | -$7.1M    |              0.7 |  -8.2 |
|     68 | Texas A&M         | SEC              | $21.7M         |              17.7 | $12.5M           | -$9.2M    |              0.8 |   6.9 |

## By conference

| conference       |   programs | surplus   |   efficiency |
|:-----------------|-----------:|:----------|-------------:|
| ACC              |         17 | +$0.0M    |          1.4 |
| Big 12           |         16 | -$0.3M    |          1.4 |
| Big Ten          |         18 | -$1.4M    |          1.3 |
| FBS Independents |          1 | +$8.2M    |          2.0 |
| SEC              |         16 | +$1.3M    |          1.5 |

## Limits

- This season's production partly reflects team quality, so strong teams' players look productive; the regression measures that association, not cause.
- Offensive linemen and specialists have no individual production; special teams show almost no signal.
- Market value is a market price for the roster, not what the school pays; surplus is relative to that price.
- Ratings are SP+ as of this pull, mid-season.