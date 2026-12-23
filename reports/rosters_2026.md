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

Average $16.2M against a calendar-2026 cap of $21.04M. 8 rosters would cost more than the cap at market rates, so their players must take less than market in revenue share or be paid through NIL.

|   rank | program           | conference       |   players | market value   | 80% range        | vs cap   | top-5 share   |
|-------:|:------------------|:-----------------|----------:|:---------------|:-----------------|:---------|:--------------|
|      1 | Georgia           | SEC              |       128 | $25.0M         | $22.1M to $27.7M | 119%     | 19%           |
|      2 | Texas             | SEC              |       111 | $23.2M         | $20.7M to $25.8M | 110%     | 22%           |
|      3 | Ohio State        | Big Ten          |       119 | $22.6M         | $20.1M to $25.3M | 107%     | 23%           |
|      4 | Notre Dame        | FBS Independents |       111 | $22.4M         | $20.0M to $24.9M | 106%     | 19%           |
|      5 | Texas A&M         | SEC              |       122 | $22.3M         | $19.5M to $24.9M | 106%     | 18%           |
|      6 | LSU               | SEC              |       113 | $22.2M         | $19.5M to $24.8M | 105%     | 20%           |
|      7 | Alabama           | SEC              |       128 | $21.3M         | $18.8M to $24.1M | 101%     | 19%           |
|      8 | Ole Miss          | SEC              |       121 | $21.1M         | $18.4M to $23.7M | 100%     | 22%           |
|      9 | USC               | Big Ten          |       128 | $20.2M         | $17.9M to $23.0M | 96%      | 21%           |
|     10 | Miami             | ACC              |       117 | $20.2M         | $18.0M to $22.5M | 96%      | 19%           |
|     11 | Oregon            | Big Ten          |       113 | $20.1M         | $17.6M to $22.7M | 95%      | 26%           |
|     12 | Michigan          | Big Ten          |       119 | $19.9M         | $17.5M to $22.3M | 95%      | 22%           |
|     13 | Tennessee         | SEC              |       112 | $19.6M         | $17.1M to $22.3M | 93%      | 19%           |
|     14 | Florida           | SEC              |       117 | $18.9M         | $16.5M to $21.3M | 90%      | 18%           |
|     15 | Clemson           | ACC              |       121 | $18.8M         | $16.7M to $21.2M | 89%      | 19%           |
|     16 | Oklahoma          | SEC              |       114 | $18.2M         | $16.0M to $20.7M | 86%      | 20%           |
|     17 | South Carolina    | SEC              |       112 | $18.0M         | $15.8M to $20.3M | 85%      | 22%           |
|     18 | Auburn            | SEC              |       113 | $17.2M         | $15.1M to $19.9M | 82%      | 22%           |
|     19 | UCLA              | Big Ten          |       120 | $17.1M         | $14.9M to $19.5M | 81%      | 24%           |
|     20 | Texas Tech        | Big 12           |       110 | $17.1M         | $14.8M to $19.9M | 81%      | 22%           |
|     21 | Nebraska          | Big Ten          |       115 | $17.0M         | $14.7M to $19.7M | 81%      | 22%           |
|     22 | Penn State        | Big Ten          |       112 | $16.7M         | $14.1M to $18.9M | 79%      | 21%           |
|     23 | Virginia Tech     | ACC              |       120 | $16.5M         | $14.2M to $18.9M | 79%      | 21%           |
|     24 | Mississippi State | SEC              |       116 | $16.2M         | $14.1M to $19.0M | 77%      | 22%           |
|     25 | Missouri          | SEC              |       113 | $16.0M         | $13.9M to $18.2M | 76%      | 22%           |
|     26 | Oklahoma State    | Big 12           |       116 | $15.9M         | $13.4M to $18.1M | 75%      | 27%           |
|     27 | NC State          | ACC              |       128 | $15.9M         | $13.8M to $18.8M | 75%      | 24%           |
|     28 | Syracuse          | ACC              |       112 | $15.9M         | $13.6M to $18.9M | 75%      | 26%           |
|     29 | SMU               | ACC              |       107 | $15.6M         | $13.9M to $18.0M | 74%      | 22%           |
|     30 | Rutgers           | Big Ten          |       134 | $15.5M         | $13.3M to $17.5M | 74%      | 22%           |
|     31 | Virginia          | ACC              |       122 | $15.5M         | $13.4M to $18.3M | 74%      | 23%           |
|     32 | Minnesota         | Big Ten          |       113 | $15.4M         | $13.2M to $17.9M | 73%      | 22%           |
|     33 | Northwestern      | Big Ten          |       124 | $15.2M         | $12.6M to $17.7M | 72%      | 26%           |
|     34 | Florida State     | ACC              |       108 | $15.1M         | $13.1M to $17.9M | 72%      | 22%           |
|     35 | West Virginia     | Big 12           |       124 | $15.0M         | $12.9M to $17.2M | 71%      | 22%           |
|     36 | Colorado          | Big 12           |       106 | $15.0M         | $12.9M to $17.1M | 71%      | 23%           |
|     37 | Arkansas          | SEC              |       122 | $15.0M         | $12.8M to $17.5M | 71%      | 21%           |
|     38 | Indiana           | Big Ten          |       106 | $14.9M         | $13.0M to $17.4M | 71%      | 24%           |
|     39 | Wisconsin         | Big Ten          |       113 | $14.9M         | $12.9M to $17.5M | 71%      | 24%           |
|     40 | Kentucky          | SEC              |       111 | $14.9M         | $12.7M to $17.1M | 71%      | 23%           |
|     41 | Arizona State     | Big 12           |       107 | $14.8M         | $12.4M to $17.1M | 71%      | 24%           |
|     42 | Houston           | Big 12           |       115 | $14.8M         | $12.5M to $17.0M | 70%      | 29%           |
|     43 | Kansas State      | Big 12           |       112 | $14.7M         | $12.9M to $17.3M | 70%      | 24%           |
|     44 | Vanderbilt        | SEC              |       117 | $14.7M         | $12.8M to $17.1M | 70%      | 21%           |
|     45 | Louisville        | ACC              |       108 | $14.6M         | $12.5M to $17.0M | 69%      | 23%           |
|     46 | Utah              | Big 12           |       112 | $14.5M         | $12.4M to $17.0M | 69%      | 24%           |
|     47 | Washington        | Big Ten          |       104 | $14.5M         | $12.3M to $17.0M | 69%      | 25%           |
|     48 | Georgia Tech      | ACC              |       108 | $14.5M         | $12.4M to $16.6M | 69%      | 21%           |
|     49 | Baylor            | Big 12           |       112 | $14.2M         | $12.1M to $16.7M | 67%      | 25%           |
|     50 | Kansas            | Big 12           |       116 | $14.1M         | $12.1M to $16.1M | 67%      | 21%           |
|     51 | North Carolina    | ACC              |       111 | $14.0M         | $12.2M to $16.5M | 67%      | 22%           |
|     52 | Maryland          | Big Ten          |       110 | $13.9M         | $11.8M to $16.4M | 66%      | 27%           |
|     53 | California        | ACC              |       112 | $13.9M         | $11.9M to $16.3M | 66%      | 23%           |
|     54 | Illinois          | Big Ten          |       117 | $13.8M         | $12.0M to $16.1M | 66%      | 23%           |
|     55 | Iowa              | Big Ten          |       111 | $13.7M         | $11.6M to $16.0M | 65%      | 22%           |
|     56 | Iowa State        | Big 12           |       126 | $13.7M         | $11.6M to $16.2M | 65%      | 24%           |
|     57 | TCU               | Big 12           |       114 | $13.6M         | $11.6M to $15.8M | 65%      | 24%           |
|     58 | Purdue            | Big Ten          |       118 | $13.6M         | $11.9M to $15.8M | 64%      | 22%           |
|     59 | Cincinnati        | Big 12           |       112 | $13.5M         | $11.5M to $16.3M | 64%      | 27%           |
|     60 | UCF               | Big 12           |       109 | $13.5M         | $11.7M to $15.7M | 64%      | 23%           |
|     61 | Boston College    | ACC              |       123 | $13.5M         | $11.6M to $15.5M | 64%      | 21%           |
|     62 | Wake Forest       | ACC              |       118 | $13.0M         | $11.0M to $15.2M | 62%      | 23%           |
|     63 | Pittsburgh        | ACC              |       113 | $12.9M         | $11.0M to $15.3M | 61%      | 24%           |
|     64 | Arizona           | Big 12           |       109 | $12.9M         | $11.2M to $15.2M | 61%      | 24%           |
|     65 | BYU               | Big 12           |       119 | $12.7M         | $10.8M to $14.6M | 61%      | 24%           |
|     66 | Stanford          | ACC              |       113 | $12.7M         | $10.8M to $14.7M | 60%      | 22%           |
|     67 | Duke              | ACC              |       102 | $12.5M         | $10.3M to $14.9M | 59%      | 26%           |
|     68 | Michigan State    | Big Ten          |       110 | $12.1M         | $10.2M to $14.3M | 57%      | 25%           |

## By conference

| conference       |   programs | mean   | low    | high   |
|:-----------------|-----------:|:-------|:-------|:-------|
| ACC              |         17 | $15.0M | $12.5M | $20.2M |
| Big 12           |         16 | $14.4M | $12.7M | $17.1M |
| Big Ten          |         18 | $16.2M | $12.1M | $22.6M |
| FBS Independents |          1 | $22.4M | $22.4M | $22.4M |
| SEC              |         16 | $19.0M | $14.7M | $25.0M |

## Limits

- Ranks come from public features with prior weights, not from contracts.
- Transfers are matched to the portal by name and school; transfers from outside FBS have no production here.
- Linemen on offense and specialists rank on rating and class year alone.
- Rosters include walk-ons; they rank low and mostly add $0, as the CSC's unpaid share says they should.