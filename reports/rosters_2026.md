# A4 roster market values, 2026

What each A4 football roster would cost in revenue share if every player were paid his position's A4 market rate at his rank. The rates are the CSC's published distributions (with the cap-calibrated tail); the ranks come from public data. **This is not what a school spends**: it is the market price of the roster, the first half of a surplus-value comparison. Team totals only; individual estimates stay in the local database. Data: CollegeFootballData, 32 API calls. Method: [`docs/ESTIMATION.md`](../docs/ESTIMATION.md).

## Rosters against the CSC

A4 players on 2026 rosters by CSC group, against the CSC's count of everyone on a 2026 roster during the calendar year. They agree within a few percent, except that the CSC leaves 162 players' positions unspecified and counts fewer defensive linemen.

| group                |   rosters_now |   csc_calendar_2026 |
|:---------------------|--------------:|--------------------:|
| Defensive Back       |          1465 |                1463 |
| Defensive Lineman    |          1243 |                1078 |
| Kicker               |           200 |                 197 |
| Linebacker           |           872 |                 869 |
| Long Snapper         |           163 |                 151 |
| Offensive Lineman    |          1337 |                1426 |
| Position Unspecified |             1 |                 162 |
| Punter               |           141 |                 132 |
| Quarterback          |           365 |                 370 |
| Running Back         |           514 |                 501 |
| Tight End            |           511 |                 504 |
| Wide Receiver        |          1017 |                1007 |

## What ranks the players

Within each group: last season's production (usage and expected points added on offense; tackles, sacks, tackles for loss, pass breakups and interceptions on defense) 45%, recruiting or portal rating 35%, class year 20%. Groups without individual production (linemen on offense, specialists) use rating 60% and class year 40%. Class year is left out this season: CollegeFootballData lists nearly every A4 player as first-year. These weights are a stated prior. A missing rating counts as the group's 10th percentile; no production last season counts as the group's lowest. Ranks are treated as tracking pay at 0.5, inside the simulation's 0.43 to 0.66 range, and that uncertainty gives each program's range.

| group                |   players | rating   | production   | transfers   |
|:---------------------|----------:|:---------|:-------------|:------------|
| Defensive Back       |      1465 | 79%      | 55%          | 20%         |
| Defensive Lineman    |      1243 | 81%      | 55%          | 23%         |
| Kicker               |       200 | 44%      | 0%           | 22%         |
| Linebacker           |       872 | 76%      | 56%          | 17%         |
| Long Snapper         |       163 | 20%      | 0%           | 22%         |
| Offensive Lineman    |      1337 | 79%      | 0%           | 18%         |
| Position Unspecified |         1 | 0%       | 0%           | 0%          |
| Punter               |       141 | 44%      | 0%           | 28%         |
| Quarterback          |       365 | 76%      | 47%          | 24%         |
| Running Back         |       514 | 74%      | 59%          | 21%         |
| Tight End            |       511 | 77%      | 40%          | 19%         |
| Wide Receiver        |      1017 | 73%      | 43%          | 20%         |

## Market value by program

Average $15.7M against a calendar-2026 cap of $21.04M. 5 rosters would cost more than the cap at market rates, so their players must take less than market in revenue share or be paid through NIL.

|   rank | program           | conference       |   players | market value   | 80% range        | vs cap   | top-5 share   |
|-------:|:------------------|:-----------------|----------:|:---------------|:-----------------|:---------|:--------------|
|      1 | Georgia           | SEC              |       128 | $23.7M         | $21.1M to $26.0M | 113%     | 17%           |
|      2 | Texas             | SEC              |       111 | $21.9M         | $19.7M to $24.1M | 104%     | 20%           |
|      3 | Notre Dame        | FBS Independents |       111 | $21.4M         | $19.1M to $23.6M | 102%     | 17%           |
|      4 | Texas A&M         | SEC              |       122 | $21.3M         | $18.9M to $23.7M | 101%     | 17%           |
|      5 | Ohio State        | Big Ten          |       119 | $21.2M         | $19.1M to $23.7M | 101%     | 20%           |
|      6 | LSU               | SEC              |       113 | $21.0M         | $18.7M to $23.2M | 100%     | 19%           |
|      7 | Alabama           | SEC              |       128 | $20.3M         | $18.0M to $22.8M | 96%      | 17%           |
|      8 | Ole Miss          | SEC              |       121 | $20.1M         | $17.6M to $22.2M | 95%      | 20%           |
|      9 | USC               | Big Ten          |       128 | $19.5M         | $17.3M to $21.9M | 93%      | 20%           |
|     10 | Miami             | ACC              |       117 | $19.3M         | $17.1M to $21.4M | 92%      | 17%           |
|     11 | Michigan          | Big Ten          |       119 | $19.0M         | $16.8M to $21.1M | 90%      | 20%           |
|     12 | Oregon            | Big Ten          |       113 | $19.0M         | $16.8M to $21.0M | 90%      | 23%           |
|     13 | Tennessee         | SEC              |       112 | $18.8M         | $16.4M to $21.4M | 89%      | 17%           |
|     14 | Florida           | SEC              |       117 | $18.2M         | $16.0M to $20.3M | 86%      | 17%           |
|     15 | Clemson           | ACC              |       121 | $18.1M         | $16.2M to $20.4M | 86%      | 17%           |
|     16 | Oklahoma          | SEC              |       114 | $17.5M         | $15.4M to $19.9M | 83%      | 18%           |
|     17 | South Carolina    | SEC              |       112 | $17.3M         | $15.3M to $19.5M | 82%      | 20%           |
|     18 | Auburn            | SEC              |       113 | $16.7M         | $14.7M to $19.1M | 79%      | 21%           |
|     19 | Nebraska          | Big Ten          |       115 | $16.6M         | $14.4M to $18.9M | 79%      | 21%           |
|     20 | Texas Tech        | Big 12           |       110 | $16.5M         | $14.4M to $19.0M | 79%      | 22%           |
|     21 | UCLA              | Big Ten          |       120 | $16.5M         | $14.4M to $18.6M | 78%      | 22%           |
|     22 | Virginia Tech     | ACC              |       120 | $16.2M         | $13.9M to $18.4M | 77%      | 20%           |
|     23 | Penn State        | Big Ten          |       112 | $16.1M         | $13.7M to $18.2M | 76%      | 20%           |
|     24 | Mississippi State | SEC              |       116 | $15.7M         | $13.8M to $18.3M | 75%      | 21%           |
|     25 | Missouri          | SEC              |       113 | $15.5M         | $13.6M to $17.6M | 74%      | 21%           |
|     26 | NC State          | ACC              |       128 | $15.4M         | $13.5M to $18.1M | 73%      | 22%           |
|     27 | Syracuse          | ACC              |       112 | $15.3M         | $13.2M to $18.0M | 73%      | 25%           |
|     28 | Oklahoma State    | Big 12           |       116 | $15.2M         | $13.1M to $17.1M | 72%      | 25%           |
|     29 | SMU               | ACC              |       107 | $15.1M         | $13.4M to $17.3M | 72%      | 21%           |
|     30 | Virginia          | ACC              |       122 | $15.1M         | $13.0M to $17.7M | 72%      | 22%           |
|     31 | Rutgers           | Big Ten          |       134 | $15.1M         | $13.0M to $17.1M | 72%      | 20%           |
|     32 | Minnesota         | Big Ten          |       113 | $15.0M         | $12.9M to $17.2M | 71%      | 21%           |
|     33 | Florida State     | ACC              |       108 | $14.7M         | $12.9M to $17.3M | 70%      | 21%           |
|     34 | Northwestern      | Big Ten          |       124 | $14.7M         | $12.5M to $17.1M | 70%      | 25%           |
|     35 | Arkansas          | SEC              |       122 | $14.6M         | $12.7M to $17.0M | 69%      | 20%           |
|     36 | West Virginia     | Big 12           |       124 | $14.6M         | $12.6M to $16.6M | 69%      | 20%           |
|     37 | Colorado          | Big 12           |       106 | $14.6M         | $12.6M to $16.5M | 69%      | 21%           |
|     38 | Wisconsin         | Big Ten          |       113 | $14.5M         | $12.6M to $16.8M | 69%      | 23%           |
|     39 | Arizona State     | Big 12           |       107 | $14.5M         | $12.1M to $16.4M | 69%      | 23%           |
|     40 | Kentucky          | SEC              |       111 | $14.5M         | $12.4M to $16.6M | 69%      | 21%           |
|     41 | Indiana           | Big Ten          |       106 | $14.4M         | $12.5M to $16.7M | 69%      | 22%           |
|     42 | Vanderbilt        | SEC              |       117 | $14.4M         | $12.5M to $16.7M | 68%      | 20%           |
|     43 | Kansas State      | Big 12           |       112 | $14.4M         | $12.6M to $16.5M | 68%      | 23%           |
|     44 | Houston           | Big 12           |       115 | $14.2M         | $12.1M to $16.4M | 68%      | 27%           |
|     45 | Utah              | Big 12           |       112 | $14.2M         | $12.1M to $16.4M | 67%      | 22%           |
|     46 | Louisville        | ACC              |       108 | $14.1M         | $12.1M to $16.3M | 67%      | 22%           |
|     47 | Washington        | Big Ten          |       104 | $14.0M         | $12.1M to $16.3M | 67%      | 23%           |
|     48 | Georgia Tech      | ACC              |       108 | $14.0M         | $12.2M to $16.2M | 67%      | 20%           |
|     49 | Baylor            | Big 12           |       112 | $13.9M         | $11.9M to $16.2M | 66%      | 24%           |
|     50 | Kansas            | Big 12           |       116 | $13.8M         | $11.9M to $15.7M | 66%      | 20%           |
|     51 | North Carolina    | ACC              |       111 | $13.6M         | $12.0M to $15.9M | 65%      | 20%           |
|     52 | Maryland          | Big Ten          |       110 | $13.6M         | $11.5M to $15.7M | 64%      | 26%           |
|     53 | California        | ACC              |       112 | $13.5M         | $11.6M to $16.0M | 64%      | 22%           |
|     54 | Illinois          | Big Ten          |       117 | $13.5M         | $11.9M to $15.6M | 64%      | 23%           |
|     55 | Iowa              | Big Ten          |       111 | $13.5M         | $11.4M to $15.5M | 64%      | 21%           |
|     56 | Iowa State        | Big 12           |       126 | $13.4M         | $11.5M to $15.8M | 64%      | 23%           |
|     57 | Purdue            | Big Ten          |       118 | $13.3M         | $11.7M to $15.4M | 63%      | 21%           |
|     58 | TCU               | Big 12           |       114 | $13.3M         | $11.4M to $15.3M | 63%      | 23%           |
|     59 | Cincinnati        | Big 12           |       112 | $13.3M         | $11.4M to $15.7M | 63%      | 25%           |
|     60 | Boston College    | ACC              |       123 | $13.2M         | $11.5M to $15.1M | 63%      | 21%           |
|     61 | UCF               | Big 12           |       109 | $13.2M         | $11.3M to $15.4M | 63%      | 22%           |
|     62 | Wake Forest       | ACC              |       118 | $12.8M         | $10.8M to $14.8M | 61%      | 22%           |
|     63 | Pittsburgh        | ACC              |       113 | $12.7M         | $10.9M to $14.9M | 60%      | 23%           |
|     64 | Arizona           | Big 12           |       109 | $12.6M         | $11.0M to $14.8M | 60%      | 23%           |
|     65 | Stanford          | ACC              |       113 | $12.4M         | $10.7M to $14.3M | 59%      | 21%           |
|     66 | BYU               | Big 12           |       119 | $12.4M         | $10.6M to $14.3M | 59%      | 23%           |
|     67 | Duke              | ACC              |       102 | $12.2M         | $10.1M to $14.4M | 58%      | 25%           |
|     68 | Michigan State    | Big Ten          |       110 | $11.8M         | $10.1M to $13.9M | 56%      | 24%           |

## By conference

| conference       |   programs | mean   | low    | high   |
|:-----------------|-----------:|:-------|:-------|:-------|
| ACC              |         17 | $14.6M | $12.2M | $19.3M |
| Big 12           |         16 | $14.0M | $12.4M | $16.5M |
| Big Ten          |         18 | $15.6M | $11.8M | $21.2M |
| FBS Independents |          1 | $21.4M | $21.4M | $21.4M |
| SEC              |         16 | $18.2M | $14.4M | $23.7M |

## Limits

- Ranks come from public features with prior weights, not from contracts.
- Transfers are matched to the portal by name and school; transfers from outside FBS have no production here.
- Linemen on offense and specialists rank on rating and class year alone.
- Rosters include walk-ons; they rank low and mostly add $0, as the CSC's unpaid share says they should.