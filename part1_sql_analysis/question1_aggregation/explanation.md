# Question 1: Aggregation & Filtering

## Problem

Get withdrawal statistics per block from Ethereum blockchain data. Return block number, withdrawal count, and total withdrawal amount. Filter to blocks with ≥5 withdrawals in the last 7 days.

## Solution Approach

Use BigQuery's native array functions to work with nested `withdrawals` data:
- `ARRAY_LENGTH()` to count withdrawals per block
- `UNNEST()` with correlated subquery to sum amounts

This approach avoids JOINs since withdrawals are stored as nested arrays in BigQuery's denormalized schema.

## Key Points

| Concept | Why |
|---------|-----|
| `ARRAY_LENGTH(withdrawals)` | Counts array elements without flattening |
| `UNNEST()` in subquery | Sums amounts while keeping one row per block |
| `CAST(amount AS INT64)` | Amount stored as STRING for precision |
| No GROUP BY needed | Each block is already one row |

## BigQuery vs Traditional SQL

In a traditional RDBMS, this would require a JOIN to a separate `withdrawals` table. BigQuery stores withdrawals as nested arrays within each block row, enabling more efficient columnar scans.

## Results

| Metric | Value |
|--------|-------|
| Blocks found | ~40,000 |
| Avg withdrawals/block | 16 |
| Data scanned | ~49 MB |
