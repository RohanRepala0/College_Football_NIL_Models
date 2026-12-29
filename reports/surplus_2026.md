# Surplus value, 2026

What each A4 roster delivers on the field against what it would cost at market rates. On-field value comes from SP+ team ratings for all 138 FBS teams: a regression of each unit's rating (offense, defense, special teams) on its position groups' quality (starters' scores above a national replacement level, weights kept non-negative) prices each position in rating points. The player score's weights are learned the same way, by cross-validation against every team's rating, so no selection is involved. Points are priced at the A4 market: **$668,344 per rating point** (total A4 roster market value / total A4 points). Market value uses last season's production (what was known when deals were struck); on-field points use this season's. Team totals only. Method: [`docs/ESTIMATION.md`](../docs/ESTIMATION.md).

## Weights learned from team results

Out-of-sample R² of each unit's regression (5 folds) under the best weights on a 0.1 grid, against the prior weights the market value uses.

| unit          |   production |   rating |   class year |   R² learned |   R² prior weights |
|:--------------|-------------:|---------:|-------------:|-------------:|-------------------:|
| offense       |         0.80 |     0.10 |         0.10 |         0.71 |               0.49 |
| defense       |         0.40 |     0.30 |         0.30 |         0.40 |               0.40 |
| special teams |         0.00 |     0.90 |         0.10 |         0.03 |               0.03 |

## What each position is worth

The average team's points from each position's starters (and rotation), above replacement. Summed, player quality correlates 0.81 with SP+ overall team ratings.

| unit          | position          |   starters |   points per starter group |
|:--------------|:------------------|-----------:|---------------------------:|
| offense       | Quarterback       |          1 |                        6.2 |
| offense       | Running Back      |          1 |                        1.9 |
| offense       | Wide Receiver     |          3 |                        1.6 |
| offense       | Tight End         |          1 |                        0.3 |
| offense       | Offensive Lineman |          5 |                        0.9 |
| defense       | Defensive Lineman |          4 |                        3.0 |
| defense       | Linebacker        |          3 |                        3.3 |
| defense       | Defensive Back    |          4 |                        0.7 |
| special teams | Kicker            |          1 |                        0.2 |
| special teams | Punter            |          1 |                        0.0 |

## Surplus by program

On-field value minus market value. One rating point is about 0.30 wins over a 12-game season.

|   rank | program           | conference       | market value   |   on-field points | on-field value   | surplus   |   points per $1M |   SP+ |
|-------:|:------------------|:-----------------|:---------------|------------------:|:-----------------|:----------|-----------------:|------:|
|      1 | Miami             | ACC              | $20.2M         |              43.6 | $29.2M           | +$9.0M    |              2.2 |  24.7 |
|      2 | Louisville        | ACC              | $14.6M         |              33.6 | $22.5M           | +$7.9M    |              2.3 |  17.2 |
|      3 | Utah              | Big 12           | $14.5M         |              33.1 | $22.1M           | +$7.6M    |              2.3 |  23.8 |
|      4 | LSU               | SEC              | $22.2M         |              44.5 | $29.7M           | +$7.6M    |              2.0 |  20.0 |
|      5 | Notre Dame        | FBS Independents | $22.4M         |              44.4 | $29.7M           | +$7.3M    |              2.0 |  25.4 |
|      6 | Ohio State        | Big Ten          | $22.6M         |              43.9 | $29.3M           | +$6.7M    |              1.9 |  25.1 |
|      7 | Wake Forest       | ACC              | $13.0M         |              29.0 | $19.4M           | +$6.4M    |              2.2 |  25.4 |
|      8 | Missouri          | SEC              | $16.0M         |              32.2 | $21.5M           | +$5.5M    |              2.0 |  10.3 |
|      9 | Oklahoma State    | Big 12           | $15.9M         |              31.8 | $21.3M           | +$5.4M    |              2.0 |  14.1 |
|     10 | Georgia           | SEC              | $25.0M         |              44.5 | $29.7M           | +$4.7M    |              1.8 |  36.0 |
|     11 | Duke              | ACC              | $12.5M         |              25.6 | $17.1M           | +$4.6M    |              2.0 |   6.6 |
|     12 | South Carolina    | SEC              | $18.0M         |              32.1 | $21.5M           | +$3.5M    |              1.8 |   8.5 |
|     13 | Florida           | SEC              | $18.9M         |              33.5 | $22.4M           | +$3.5M    |              1.8 |  10.0 |
|     14 | Auburn            | SEC              | $17.2M         |              30.6 | $20.5M           | +$3.2M    |              1.8 |  10.6 |
|     15 | Alabama           | SEC              | $21.3M         |              36.6 | $24.5M           | +$3.2M    |              1.7 |  23.8 |
|     16 | Northwestern      | Big Ten          | $15.2M         |              27.4 | $18.3M           | +$3.1M    |              1.8 |  10.5 |
|     17 | Houston           | Big 12           | $14.8M         |              26.3 | $17.5M           | +$2.8M    |              1.8 |  13.2 |
|     18 | Kentucky          | SEC              | $14.9M         |              26.3 | $17.6M           | +$2.7M    |              1.8 |   6.8 |
|     19 | Oregon            | Big Ten          | $20.1M         |              32.9 | $22.0M           | +$2.0M    |              1.6 |  19.3 |
|     20 | Indiana           | Big Ten          | $14.9M         |              25.0 | $16.7M           | +$1.8M    |              1.7 |  22.9 |
|     21 | Ole Miss          | SEC              | $21.1M         |              34.2 | $22.8M           | +$1.8M    |              1.6 |  17.6 |
|     22 | BYU               | Big 12           | $12.7M         |              21.7 | $14.5M           | +$1.7M    |              1.7 |  20.5 |
|     23 | Texas Tech        | Big 12           | $17.1M         |              28.0 | $18.7M           | +$1.6M    |              1.6 |  21.1 |
|     24 | Mississippi State | SEC              | $16.2M         |              26.3 | $17.6M           | +$1.4M    |              1.6 |   2.3 |
|     25 | Cincinnati        | Big 12           | $13.5M         |              22.2 | $14.8M           | +$1.3M    |              1.6 |  -2.2 |
|     26 | Arizona           | Big 12           | $12.9M         |              21.1 | $14.1M           | +$1.2M    |              1.6 |  17.8 |
|     27 | Stanford          | ACC              | $12.7M         |              20.3 | $13.6M           | +$0.9M    |              1.6 |  -7.1 |
|     28 | USC               | Big Ten          | $20.2M         |              31.5 | $21.1M           | +$0.8M    |              1.6 |  17.7 |
|     29 | SMU               | ACC              | $15.6M         |              24.4 | $16.3M           | +$0.7M    |              1.6 |   7.7 |
|     30 | Washington        | Big Ten          | $14.5M         |              22.7 | $15.2M           | +$0.7M    |              1.6 |  10.1 |
|     31 | Oklahoma          | SEC              | $18.2M         |              28.0 | $18.7M           | +$0.5M    |              1.5 |  10.0 |
|     32 | North Carolina    | ACC              | $14.0M         |              21.6 | $14.5M           | +$0.5M    |              1.5 |   3.5 |
|     33 | Penn State        | Big Ten          | $16.7M         |              24.9 | $16.6M           | -$0.0M    |              1.5 |  11.1 |
|     34 | Nebraska          | Big Ten          | $17.0M         |              25.4 | $17.0M           | -$0.0M    |              1.5 |  12.9 |
|     35 | Texas             | SEC              | $23.2M         |              34.2 | $22.8M           | -$0.4M    |              1.5 |  23.0 |
|     36 | Virginia Tech     | ACC              | $16.5M         |              24.0 | $16.1M           | -$0.5M    |              1.4 |  -0.4 |
|     37 | Kansas            | Big 12           | $14.1M         |              20.2 | $13.5M           | -$0.6M    |              1.4 |   3.2 |
|     38 | West Virginia     | Big 12           | $15.0M         |              21.1 | $14.1M           | -$0.9M    |              1.4 |  -5.9 |
|     39 | Pittsburgh        | ACC              | $12.9M         |              17.5 | $11.7M           | -$1.2M    |              1.4 |   3.6 |
|     40 | UCLA              | Big Ten          | $17.1M         |              23.7 | $15.8M           | -$1.3M    |              1.4 |  15.5 |
|     41 | Kansas State      | Big 12           | $14.7M         |              20.0 | $13.4M           | -$1.4M    |              1.4 |   2.4 |
|     42 | Baylor            | Big 12           | $14.2M         |              19.2 | $12.8M           | -$1.4M    |              1.4 |   8.7 |
|     43 | Iowa State        | Big 12           | $13.7M         |              18.1 | $12.1M           | -$1.6M    |              1.3 |  -1.0 |
|     44 | Tennessee         | SEC              | $19.6M         |              26.6 | $17.8M           | -$1.8M    |              1.4 |  23.7 |
|     45 | Arizona State     | Big 12           | $14.8M         |              19.4 | $13.0M           | -$1.8M    |              1.3 |  -0.3 |
|     46 | Iowa              | Big Ten          | $13.7M         |              17.5 | $11.7M           | -$2.0M    |              1.3 |  20.3 |
|     47 | Wisconsin         | Big Ten          | $14.9M         |              19.2 | $12.8M           | -$2.1M    |              1.3 |  13.9 |
|     48 | Colorado          | Big 12           | $15.0M         |              19.2 | $12.8M           | -$2.2M    |              1.3 |  -2.7 |
|     49 | TCU               | Big 12           | $13.6M         |              17.0 | $11.4M           | -$2.2M    |              1.2 |   2.3 |
|     50 | Maryland          | Big Ten          | $13.9M         |              17.1 | $11.5M           | -$2.5M    |              1.2 |  -2.9 |
|     51 | Illinois          | Big Ten          | $13.8M         |              16.5 | $11.1M           | -$2.7M    |              1.2 |   3.7 |
|     52 | Purdue            | Big Ten          | $13.6M         |              16.0 | $10.7M           | -$2.8M    |              1.2 |  -8.5 |
|     53 | NC State          | ACC              | $15.9M         |              19.3 | $12.9M           | -$3.0M    |              1.2 |  -2.4 |
|     54 | Georgia Tech      | ACC              | $14.5M         |              17.2 | $11.5M           | -$3.0M    |              1.2 | -11.3 |
|     55 | Syracuse          | ACC              | $15.9M         |              19.1 | $12.8M           | -$3.1M    |              1.2 |  -7.2 |
|     56 | Florida State     | ACC              | $15.1M         |              17.3 | $11.6M           | -$3.6M    |              1.1 |   2.2 |
|     57 | Clemson           | ACC              | $18.8M         |              22.7 | $15.2M           | -$3.6M    |              1.2 |   2.6 |
|     58 | California        | ACC              | $13.9M         |              14.3 | $9.5M            | -$4.3M    |              1.0 | -13.9 |
|     59 | Vanderbilt        | SEC              | $14.7M         |              15.2 | $10.2M           | -$4.5M    |              1.0 |  -3.0 |
|     60 | Virginia          | ACC              | $15.5M         |              16.2 | $10.8M           | -$4.7M    |              1.0 |   8.8 |
|     61 | Arkansas          | SEC              | $15.0M         |              14.3 | $9.5M            | -$5.4M    |              0.9 |  -6.0 |
|     62 | Boston College    | ACC              | $13.5M         |              12.0 | $8.0M            | -$5.5M    |              0.9 | -11.5 |
|     63 | Michigan State    | Big Ten          | $12.1M         |               9.4 | $6.3M            | -$5.8M    |              0.8 |  -4.6 |
|     64 | UCF               | Big 12           | $13.5M         |              11.3 | $7.6M            | -$6.0M    |              0.8 |   0.5 |
|     65 | Minnesota         | Big Ten          | $15.4M         |              14.0 | $9.4M            | -$6.1M    |              0.9 |  -3.0 |
|     66 | Rutgers           | Big Ten          | $15.5M         |              13.0 | $8.7M            | -$6.9M    |              0.8 | -11.3 |
|     67 | Michigan          | Big Ten          | $19.9M         |              19.3 | $12.9M           | -$7.0M    |              1.0 |   2.4 |
|     68 | Texas A&M         | SEC              | $22.3M         |              18.5 | $12.4M           | -$9.9M    |              0.8 |   4.1 |

## By conference

| conference       |   programs | surplus   |   efficiency |
|:-----------------|-----------:|:----------|-------------:|
| ACC              |         17 | -$0.1M    |          1.5 |
| Big 12           |         16 | +$0.2M    |          1.5 |
| Big Ten          |         18 | -$1.3M    |          1.4 |
| FBS Independents |          1 | +$7.3M    |          2.0 |
| SEC              |         16 | +$1.0M    |          1.6 |

## Limits

- This season's production partly reflects team quality, so strong teams' players look productive; the regression measures that association, not cause.
- Offensive linemen and specialists have no individual production; special teams show almost no signal.
- Market value is a market price for the roster, not what the school pays; surplus is relative to that price.
- Ratings are SP+ as of this pull, mid-season.