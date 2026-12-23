# Surplus value, 2026

What each A4 roster delivers on the field against what it would cost at market rates. On-field value comes from SP+ team ratings for all 138 FBS teams: a regression of each unit's rating (offense, defense, special teams) on its position groups' quality (starters' scores above a national replacement level, weights kept non-negative) prices each position in rating points. The player score's weights are learned the same way, by cross-validation against every team's rating, so no selection is involved. Points are priced at the A4 market: **$655,814 per rating point** (total A4 roster market value / total A4 points). Market value uses last season's production (what was known when deals were struck); on-field points use this season's. Team totals only. Method: [`docs/ESTIMATION.md`](../docs/ESTIMATION.md).

## Weights learned from team results

Out-of-sample R² of each unit's regression (5 folds) under the best weights on a 0.1 grid, against the prior weights the market value uses.

| unit          |   production |   rating |   class year |   R² learned |   R² prior weights |
|:--------------|-------------:|---------:|-------------:|-------------:|-------------------:|
| offense       |         0.90 |     0.10 |         0.00 |         0.70 |               0.50 |
| defense       |         0.60 |     0.40 |         0.00 |         0.41 |               0.41 |
| special teams |         0.00 |     0.90 |         0.10 |         0.03 |               0.03 |

## What each position is worth

The average team's points from each position's starters (and rotation), above replacement. Summed, player quality correlates 0.81 with SP+ overall team ratings.

| unit          | position          |   starters |   points per starter group |
|:--------------|:------------------|-----------:|---------------------------:|
| offense       | Quarterback       |          1 |                        5.9 |
| offense       | Running Back      |          1 |                        1.9 |
| offense       | Wide Receiver     |          3 |                        1.6 |
| offense       | Tight End         |          1 |                        0.5 |
| offense       | Offensive Lineman |          5 |                        1.0 |
| defense       | Defensive Lineman |          4 |                        3.0 |
| defense       | Linebacker        |          3 |                        3.8 |
| defense       | Defensive Back    |          4 |                        1.0 |
| special teams | Kicker            |          1 |                        0.2 |
| special teams | Punter            |          1 |                        0.0 |

## Surplus by program

On-field value minus market value. One rating point is about 0.30 wins over a 12-game season.

|   rank | program           | conference       | market value   |   on-field points | on-field value   | surplus   |   points per $1M |   SP+ |
|-------:|:------------------|:-----------------|:---------------|------------------:|:-----------------|:----------|-----------------:|------:|
|      1 | Miami             | ACC              | $20.2M         |              47.1 | $30.9M           | +$10.7M   |              2.3 |  24.7 |
|      2 | Louisville        | ACC              | $14.6M         |              33.8 | $22.2M           | +$7.6M    |              2.3 |  17.2 |
|      3 | Utah              | Big 12           | $14.5M         |              33.2 | $21.7M           | +$7.2M    |              2.3 |  23.8 |
|      4 | LSU               | SEC              | $22.2M         |              44.5 | $29.2M           | +$7.0M    |              2.0 |  20.0 |
|      5 | Notre Dame        | FBS Independents | $22.4M         |              43.5 | $28.5M           | +$6.1M    |              1.9 |  25.4 |
|      6 | Wake Forest       | ACC              | $13.0M         |              28.9 | $19.0M           | +$6.0M    |              2.2 |  25.4 |
|      7 | Ohio State        | Big Ten          | $22.6M         |              43.1 | $28.3M           | +$5.7M    |              1.9 |  25.1 |
|      8 | Missouri          | SEC              | $16.0M         |              32.4 | $21.3M           | +$5.3M    |              2.0 |  10.3 |
|      9 | Oklahoma State    | Big 12           | $15.9M         |              31.4 | $20.6M           | +$4.7M    |              2.0 |  14.1 |
|     10 | Alabama           | SEC              | $21.3M         |              39.4 | $25.8M           | +$4.6M    |              1.9 |  23.8 |
|     11 | Georgia           | SEC              | $25.0M         |              44.4 | $29.1M           | +$4.1M    |              1.8 |  36.0 |
|     12 | Texas Tech        | Big 12           | $17.1M         |              32.2 | $21.1M           | +$4.0M    |              1.9 |  21.1 |
|     13 | Indiana           | Big Ten          | $14.9M         |              28.9 | $19.0M           | +$4.0M    |              1.9 |  22.9 |
|     14 | Duke              | ACC              | $12.5M         |              25.1 | $16.5M           | +$4.0M    |              2.0 |   6.6 |
|     15 | Florida           | SEC              | $18.9M         |              33.9 | $22.2M           | +$3.3M    |              1.8 |  10.0 |
|     16 | South Carolina    | SEC              | $18.0M         |              32.0 | $21.0M           | +$3.0M    |              1.8 |   8.5 |
|     17 | BYU               | Big 12           | $12.7M         |              23.9 | $15.7M           | +$2.9M    |              1.9 |  20.5 |
|     18 | Kentucky          | SEC              | $14.9M         |              27.1 | $17.8M           | +$2.9M    |              1.8 |   6.8 |
|     19 | Northwestern      | Big Ten          | $15.2M         |              27.4 | $18.0M           | +$2.8M    |              1.8 |  10.5 |
|     20 | Auburn            | SEC              | $17.2M         |              30.4 | $20.0M           | +$2.7M    |              1.8 |  10.6 |
|     21 | Cincinnati        | Big 12           | $13.5M         |              24.5 | $16.1M           | +$2.5M    |              1.8 |  -2.2 |
|     22 | Houston           | Big 12           | $14.8M         |              25.9 | $17.0M           | +$2.2M    |              1.8 |  13.2 |
|     23 | Oregon            | Big Ten          | $20.1M         |              33.3 | $21.8M           | +$1.7M    |              1.7 |  19.3 |
|     24 | Ole Miss          | SEC              | $21.1M         |              34.4 | $22.5M           | +$1.4M    |              1.6 |  17.6 |
|     25 | Texas             | SEC              | $23.2M         |              37.2 | $24.4M           | +$1.2M    |              1.6 |  23.0 |
|     26 | Mississippi State | SEC              | $16.2M         |              26.2 | $17.2M           | +$1.0M    |              1.6 |   2.3 |
|     27 | Arizona           | Big 12           | $12.9M         |              20.8 | $13.7M           | +$0.8M    |              1.6 |  17.8 |
|     28 | Washington        | Big Ten          | $14.5M         |              23.2 | $15.2M           | +$0.7M    |              1.6 |  10.1 |
|     29 | Stanford          | ACC              | $12.7M         |              20.5 | $13.4M           | +$0.7M    |              1.6 |  -7.1 |
|     30 | Oklahoma          | SEC              | $18.2M         |              28.4 | $18.6M           | +$0.4M    |              1.6 |  10.0 |
|     31 | SMU               | ACC              | $15.6M         |              24.4 | $16.0M           | +$0.4M    |              1.6 |   7.7 |
|     32 | North Carolina    | ACC              | $14.0M         |              21.6 | $14.2M           | +$0.2M    |              1.5 |   3.5 |
|     33 | USC               | Big Ten          | $20.2M         |              31.0 | $20.3M           | +$0.1M    |              1.5 |  17.7 |
|     34 | Penn State        | Big Ten          | $16.7M         |              25.3 | $16.6M           | -$0.1M    |              1.5 |  11.1 |
|     35 | Nebraska          | Big Ten          | $17.0M         |              25.2 | $16.5M           | -$0.5M    |              1.5 |  12.9 |
|     36 | Iowa              | Big Ten          | $13.7M         |              20.1 | $13.2M           | -$0.6M    |              1.5 |  20.3 |
|     37 | Virginia Tech     | ACC              | $16.5M         |              24.0 | $15.7M           | -$0.8M    |              1.4 |  -0.4 |
|     38 | Kansas            | Big 12           | $14.1M         |              20.1 | $13.2M           | -$0.9M    |              1.4 |   3.2 |
|     39 | Pittsburgh        | ACC              | $12.9M         |              18.0 | $11.8M           | -$1.1M    |              1.4 |   3.6 |
|     40 | West Virginia     | Big 12           | $15.0M         |              21.2 | $13.9M           | -$1.1M    |              1.4 |  -5.9 |
|     41 | Tennessee         | SEC              | $19.6M         |              27.8 | $18.3M           | -$1.3M    |              1.4 |  23.7 |
|     42 | UCLA              | Big Ten          | $17.1M         |              23.9 | $15.7M           | -$1.4M    |              1.4 |  15.5 |
|     43 | Baylor            | Big 12           | $14.2M         |              19.4 | $12.7M           | -$1.5M    |              1.4 |   8.7 |
|     44 | Kansas State      | Big 12           | $14.7M         |              20.0 | $13.1M           | -$1.7M    |              1.4 |   2.4 |
|     45 | Wisconsin         | Big Ten          | $14.9M         |              20.0 | $13.1M           | -$1.8M    |              1.3 |  13.9 |
|     46 | Iowa State        | Big 12           | $13.7M         |              18.0 | $11.8M           | -$1.9M    |              1.3 |  -1.0 |
|     47 | Colorado          | Big 12           | $15.0M         |              19.7 | $12.9M           | -$2.0M    |              1.3 |  -2.7 |
|     48 | TCU               | Big 12           | $13.6M         |              17.5 | $11.5M           | -$2.1M    |              1.3 |   2.3 |
|     49 | Arizona State     | Big 12           | $14.8M         |              19.4 | $12.7M           | -$2.1M    |              1.3 |  -0.3 |
|     50 | Maryland          | Big Ten          | $13.9M         |              17.4 | $11.4M           | -$2.6M    |              1.2 |  -2.9 |
|     51 | Illinois          | Big Ten          | $13.8M         |              16.8 | $11.0M           | -$2.8M    |              1.2 |   3.7 |
|     52 | Syracuse          | ACC              | $15.9M         |              19.8 | $13.0M           | -$2.9M    |              1.2 |  -7.2 |
|     53 | Purdue            | Big Ten          | $13.6M         |              16.2 | $10.6M           | -$2.9M    |              1.2 |  -8.5 |
|     54 | Georgia Tech      | ACC              | $14.5M         |              17.3 | $11.3M           | -$3.1M    |              1.2 | -11.3 |
|     55 | NC State          | ACC              | $15.9M         |              19.3 | $12.7M           | -$3.2M    |              1.2 |  -2.4 |
|     56 | Clemson           | ACC              | $18.8M         |              23.2 | $15.2M           | -$3.6M    |              1.2 |   2.6 |
|     57 | Florida State     | ACC              | $15.1M         |              17.2 | $11.3M           | -$3.9M    |              1.1 |   2.2 |
|     58 | California        | ACC              | $13.9M         |              14.6 | $9.5M            | -$4.3M    |              1.1 | -13.9 |
|     59 | Vanderbilt        | SEC              | $14.7M         |              15.7 | $10.3M           | -$4.3M    |              1.1 |  -3.0 |
|     60 | Virginia          | ACC              | $15.5M         |              16.6 | $10.9M           | -$4.7M    |              1.1 |   8.8 |
|     61 | Boston College    | ACC              | $13.5M         |              12.4 | $8.1M            | -$5.4M    |              0.9 | -11.5 |
|     62 | Arkansas          | SEC              | $15.0M         |              14.3 | $9.4M            | -$5.5M    |              1.0 |  -6.0 |
|     63 | Michigan State    | Big Ten          | $12.1M         |               9.5 | $6.2M            | -$5.9M    |              0.8 |  -4.6 |
|     64 | UCF               | Big 12           | $13.5M         |              11.5 | $7.5M            | -$6.0M    |              0.8 |   0.5 |
|     65 | Minnesota         | Big Ten          | $15.4M         |              14.4 | $9.4M            | -$6.0M    |              0.9 |  -3.0 |
|     66 | Rutgers           | Big Ten          | $15.5M         |              13.0 | $8.5M            | -$7.0M    |              0.8 | -11.3 |
|     67 | Michigan          | Big Ten          | $19.9M         |              19.4 | $12.7M           | -$7.2M    |              1.0 |   2.4 |
|     68 | Texas A&M         | SEC              | $22.3M         |              18.6 | $12.2M           | -$10.1M   |              0.8 |   4.1 |

## By conference

| conference       |   programs | surplus   |   efficiency |
|:-----------------|-----------:|:----------|-------------:|
| ACC              |         17 | -$0.2M    |          1.5 |
| Big 12           |         16 | +$0.3M    |          1.6 |
| Big Ten          |         18 | -$1.3M    |          1.4 |
| FBS Independents |          1 | +$6.1M    |          1.9 |
| SEC              |         16 | +$1.0M    |          1.6 |

## Limits

- This season's production partly reflects team quality, so strong teams' players look productive; the regression measures that association, not cause.
- Offensive linemen and specialists have no individual production; special teams show almost no signal.
- Market value is a market price for the roster, not what the school pays; surplus is relative to that price.
- Ratings are SP+ as of this pull, mid-season.