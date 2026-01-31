# Question 2: Ranking

## Problem

Find the top 3 blocks by gas usage for each calendar day. Return the day, block number, gas used, and rank (1-3).

## Solution Approach

Use a window function with `PARTITION BY` to rank blocks within each day:

```sql
ROW_NUMBER() OVER (
    PARTITION BY DATE(timestamp)  -- Restart ranking each day
    ORDER BY gas_used DESC        -- Highest gas first
) AS ranking
```

Then filter to `ranking <= 3` in an outer query.

## Key Points

| Concept | Purpose |
|---------|---------|
| `ROW_NUMBER()` | Assigns unique sequential rank |
| `PARTITION BY DATE(timestamp)` | Rankings restart each calendar day |
| `ORDER BY gas_used DESC` | Highest gas = rank 1 |
| CTE + WHERE filter | Window functions can't be filtered in same SELECT |

## Why ROW_NUMBER() vs RANK()?

- `ROW_NUMBER()`: Always unique (1, 2, 3) - guarantees exactly 3 results per day
- `RANK()`: Allows ties (1, 1, 3) - could return more than 3 results

We use `ROW_NUMBER()` because the question asks for "three blocks" specifically.

## Results

Query returns 3 rows per day, ordered by most recent days first, showing which blocks consumed the most gas.
