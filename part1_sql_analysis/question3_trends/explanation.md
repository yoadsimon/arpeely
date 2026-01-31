# Question 3: Day-over-Day Trends

## Problem

Compute daily metrics and compare to the previous day. For each day, show:
- Total blocks produced
- Total gas used
- Absolute and percentage change from previous day

Constraint: Return only the last 3 days.

## Solution Approach

Use the `LAG()` window function to access the previous day's values:

```sql
LAG(total_blocks) OVER (ORDER BY calendar_day) AS prev_day_blocks
```

Then calculate changes: `current - previous` for absolute, `(current - prev) / prev * 100` for percentage.

## Query Structure (4 CTEs)

```
1. daily_aggregates  → GROUP BY date, COUNT blocks, SUM gas
2. with_previous_day → LAG() to get previous day's values
3. with_changes      → Calculate absolute & percentage changes
4. Final SELECT      → ORDER BY DESC, LIMIT 3
```

## Key Points

| Concept | Purpose |
|---------|---------|
| `LAG()` | Access previous row's value |
| `ORDER BY calendar_day` | Defines what "previous" means |
| `NULLIF(prev, 0)` | Prevents division by zero |
| `WHERE prev IS NOT NULL` | Excludes first day (no baseline) |
| `LIMIT 3` after `ORDER BY DESC` | Gets most recent 3 days |

## Why LAG() vs Self-Join?

- `LAG()`: Single table scan, clean syntax
- Self-JOIN: Multiple scans, harder to extend to N days ago

## Results

Returns 3 rows showing daily block count, gas usage, and how each metric changed from the previous day (both absolute difference and percentage).
