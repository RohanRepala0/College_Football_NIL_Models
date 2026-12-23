# Surplus value, 2026

What each A4 roster delivers on the field against what it would cost at market rates. On-field value comes from SP+ team ratings for all 138 FBS teams: a regression of each unit's rating (offense, defense, special teams) on its position groups' quality (starters' scores above a national replacement level, weights kept non-negative) prices each position in rating points. The player score's weights are learned the same way, by cross-validation against every team's rating, so no selection is involved. Points are priced at the A4 market: **$634,223 per rating point** (total A4 roster market value / total A4 points). Market value uses last season's production (what was known when deals were struck); on-field points use this season's. Team totals only. Method: [`docs/ESTIMATION.md`](../docs/ESTIMATION.md).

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
|      1 | Miami             | ACC              | $19.3M         |              47.1 | $29.9M           | +$10.6M   |              2.4 |  24.7 |
|      2 | Louisville        | ACC              | $14.1M         |              33.8 | $21.5M           | +$7.4M    |              2.4 |  17.2 |
|      3 | LSU               | SEC              | $21.0M         |              44.5 | $28.2M           | +$7.3M    |              2.1 |  20.0 |
|      4 | Utah              | Big 12           | $14.2M         |              33.2 | $21.0M           | +$6.9M    |              2.3 |  23.8 |
|      5 | Notre Dame        | FBS Independents | $21.4M         |              43.5 | $27.6M           | +$6.2M    |              2.0 |  25.4 |
|      6 | Ohio State        | Big Ten          | $21.2M         |              43.1 | $27.3M           | +$6.1M    |              2.0 |  25.1 |
|      7 | Wake Forest       | ACC              | $12.8M         |              28.9 | $18.4M           | +$5.6M    |              2.3 |  25.4 |
|      8 | Missouri          | SEC              | $15.5M         |              32.4 | $20.6M           | +$5.1M    |              2.1 |  10.3 |
|      9 | Oklahoma State    | Big 12           | $15.2M         |              31.4 | $19.9M           | +$4.7M    |              2.1 |  14.1 |
|     10 | Alabama           | SEC              | $20.3M         |              39.4 | $25.0M           | +$4.7M    |              1.9 |  23.8 |
|     11 | Georgia           | SEC              | $23.7M         |              44.4 | $28.1M           | +$4.4M    |              1.9 |  36.0 |
|     12 | Indiana           | Big Ten          | $14.4M         |              28.9 | $18.4M           | +$3.9M    |              2.0 |  22.9 |
|     13 | Texas Tech        | Big 12           | $16.5M         |              32.2 | $20.4M           | +$3.9M    |              1.9 |  21.1 |
|     14 | Duke              | ACC              | $12.2M         |              25.1 | $15.9M           | +$3.7M    |              2.1 |   6.6 |
|     15 | Florida           | SEC              | $18.2M         |              33.9 | $21.5M           | +$3.3M    |              1.9 |  10.0 |
|     16 | South Carolina    | SEC              | $17.3M         |              32.0 | $20.3M           | +$3.1M    |              1.9 |   8.5 |
|     17 | BYU               | Big 12           | $12.4M         |              23.9 | $15.1M           | +$2.7M    |              1.9 |  20.5 |
|     18 | Kentucky          | SEC              | $14.5M         |              27.1 | $17.2M           | +$2.7M    |              1.9 |   6.8 |
|     19 | Northwestern      | Big Ten          | $14.7M         |              27.4 | $17.4M           | +$2.7M    |              1.9 |  10.5 |
|     20 | Auburn            | SEC              | $16.7M         |              30.4 | $19.3M           | +$2.6M    |              1.8 |  10.6 |
|     21 | Cincinnati        | Big 12           | $13.3M         |              24.5 | $15.5M           | +$2.3M    |              1.9 |  -2.2 |
|     22 | Houston           | Big 12           | $14.2M         |              25.9 | $16.4M           | +$2.2M    |              1.8 |  13.2 |
|     23 | Oregon            | Big Ten          | $19.0M         |              33.3 | $21.1M           | +$2.1M    |              1.8 |  19.3 |
|     24 | Ole Miss          | SEC              | $20.1M         |              34.4 | $21.8M           | +$1.7M    |              1.7 |  17.6 |
|     25 | Texas             | SEC              | $21.9M         |              37.2 | $23.6M           | +$1.7M    |              1.7 |  23.0 |
|     26 | Mississippi State | SEC              | $15.7M         |              26.2 | $16.6M           | +$0.9M    |              1.7 |   2.3 |
|     27 | Washington        | Big Ten          | $14.0M         |              23.2 | $14.7M           | +$0.7M    |              1.6 |  10.1 |
|     28 | Arizona           | Big 12           | $12.6M         |              20.8 | $13.2M           | +$0.6M    |              1.6 |  17.8 |
|     29 | Stanford          | ACC              | $12.4M         |              20.5 | $13.0M           | +$0.5M    |              1.6 |  -7.1 |
|     30 | Oklahoma          | SEC              | $17.5M         |              28.4 | $18.0M           | +$0.5M    |              1.6 |  10.0 |
|     31 | SMU               | ACC              | $15.1M         |              24.4 | $15.5M           | +$0.4M    |              1.6 |   7.7 |
|     32 | USC               | Big Ten          | $19.5M         |              31.0 | $19.7M           | +$0.2M    |              1.6 |  17.7 |
|     33 | North Carolina    | ACC              | $13.6M         |              21.6 | $13.7M           | +$0.1M    |              1.6 |   3.5 |
|     34 | Penn State        | Big Ten          | $16.1M         |              25.3 | $16.0M           | -$0.0M    |              1.6 |  11.1 |
|     35 | Nebraska          | Big Ten          | $16.6M         |              25.2 | $16.0M           | -$0.6M    |              1.5 |  12.9 |
|     36 | Iowa              | Big Ten          | $13.5M         |              20.1 | $12.7M           | -$0.7M    |              1.5 |  20.3 |
|     37 | Virginia Tech     | ACC              | $16.2M         |              24.0 | $15.2M           | -$1.0M    |              1.5 |  -0.4 |
|     38 | Kansas            | Big 12           | $13.8M         |              20.1 | $12.7M           | -$1.1M    |              1.4 |   3.2 |
|     39 | Tennessee         | SEC              | $18.8M         |              27.8 | $17.7M           | -$1.2M    |              1.5 |  23.7 |
|     40 | West Virginia     | Big 12           | $14.6M         |              21.2 | $13.4M           | -$1.2M    |              1.4 |  -5.9 |
|     41 | Pittsburgh        | ACC              | $12.7M         |              18.0 | $11.4M           | -$1.3M    |              1.4 |   3.6 |
|     42 | UCLA              | Big Ten          | $16.5M         |              23.9 | $15.2M           | -$1.4M    |              1.4 |  15.5 |
|     43 | Baylor            | Big 12           | $13.9M         |              19.4 | $12.3M           | -$1.6M    |              1.4 |   8.7 |
|     44 | Kansas State      | Big 12           | $14.4M         |              20.0 | $12.7M           | -$1.7M    |              1.4 |   2.4 |
|     45 | Wisconsin         | Big Ten          | $14.5M         |              20.0 | $12.7M           | -$1.8M    |              1.4 |  13.9 |
|     46 | Iowa State        | Big 12           | $13.4M         |              18.0 | $11.4M           | -$2.0M    |              1.4 |  -1.0 |
|     47 | Colorado          | Big 12           | $14.6M         |              19.7 | $12.5M           | -$2.1M    |              1.4 |  -2.7 |
|     48 | TCU               | Big 12           | $13.3M         |              17.5 | $11.1M           | -$2.2M    |              1.3 |   2.3 |
|     49 | Arizona State     | Big 12           | $14.5M         |              19.4 | $12.3M           | -$2.2M    |              1.3 |  -0.3 |
|     50 | Maryland          | Big Ten          | $13.6M         |              17.4 | $11.0M           | -$2.5M    |              1.3 |  -2.9 |
|     51 | Syracuse          | ACC              | $15.3M         |              19.8 | $12.5M           | -$2.7M    |              1.3 |  -7.2 |
|     52 | Illinois          | Big Ten          | $13.5M         |              16.8 | $10.6M           | -$2.8M    |              1.2 |   3.7 |
|     53 | Purdue            | Big Ten          | $13.3M         |              16.2 | $10.3M           | -$3.0M    |              1.2 |  -8.5 |
|     54 | Georgia Tech      | ACC              | $14.0M         |              17.3 | $11.0M           | -$3.0M    |              1.2 | -11.3 |
|     55 | NC State          | ACC              | $15.4M         |              19.3 | $12.3M           | -$3.2M    |              1.2 |  -2.4 |
|     56 | Clemson           | ACC              | $18.1M         |              23.2 | $14.7M           | -$3.4M    |              1.3 |   2.6 |
|     57 | Florida State     | ACC              | $14.7M         |              17.2 | $10.9M           | -$3.8M    |              1.2 |   2.2 |
|     58 | California        | ACC              | $13.5M         |              14.6 | $9.2M            | -$4.3M    |              1.1 | -13.9 |
|     59 | Vanderbilt        | SEC              | $14.4M         |              15.7 | $10.0M           | -$4.4M    |              1.1 |  -3.0 |
|     60 | Virginia          | ACC              | $15.1M         |              16.6 | $10.5M           | -$4.6M    |              1.1 |   8.8 |
|     61 | Boston College    | ACC              | $13.2M         |              12.4 | $7.8M            | -$5.4M    |              0.9 | -11.5 |
|     62 | Arkansas          | SEC              | $14.6M         |              14.3 | $9.1M            | -$5.5M    |              1.0 |  -6.0 |
|     63 | Michigan State    | Big Ten          | $11.8M         |               9.5 | $6.0M            | -$5.8M    |              0.8 |  -4.6 |
|     64 | Minnesota         | Big Ten          | $15.0M         |              14.4 | $9.1M            | -$5.9M    |              1.0 |  -3.0 |
|     65 | UCF               | Big 12           | $13.2M         |              11.5 | $7.3M            | -$5.9M    |              0.9 |   0.5 |
|     66 | Michigan          | Big Ten          | $19.0M         |              19.4 | $12.3M           | -$6.7M    |              1.0 |   2.4 |
|     67 | Rutgers           | Big Ten          | $15.1M         |              13.0 | $8.2M            | -$6.9M    |              0.9 | -11.3 |
|     68 | Texas A&M         | SEC              | $21.3M         |              18.6 | $11.8M           | -$9.5M    |              0.9 |   4.1 |

## By conference

| conference       |   programs | surplus   |   efficiency |
|:-----------------|-----------:|:----------|-------------:|
| ACC              |         17 | -$0.3M    |          1.5 |
| Big 12           |         16 | +$0.2M    |          1.6 |
| Big Ten          |         18 | -$1.2M    |          1.4 |
| FBS Independents |          1 | +$6.2M    |          2.0 |
| SEC              |         16 | +$1.1M    |          1.7 |

## Limits

- This season's production partly reflects team quality, so strong teams' players look productive; the regression measures that association, not cause.
- Offensive linemen and specialists have no individual production; special teams show almost no signal.
- Market value is a market price for the roster, not what the school pays; surplus is relative to that price.
- Ratings are SP+ as of this pull, mid-season.