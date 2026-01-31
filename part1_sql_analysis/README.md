# Part 1: SQL Analysis

Analysis of Ethereum blockchain data using `bigquery-public-data.crypto_ethereum.blocks`.

## Questions

| Question | Goal | Key Concept |
|----------|------|-------------|
| [Question 1](question1_aggregation/) | Withdrawal stats per block | ARRAY_LENGTH, UNNEST |
| [Question 2](question2_ranking/) | Top 3 blocks by gas per day | ROW_NUMBER, PARTITION BY |
| [Question 3](question3_trends/) | Day-over-day comparisons | LAG window function |

## How to Run

**Option 1: BigQuery Console**
1. Open [BigQuery Console](https://console.cloud.google.com/bigquery)
2. Copy any `query.sql` and run

**Option 2: Python**
```bash
# From any question folder
cd question1_aggregation
python run.py

# Or use the shared runner directly
python run_query.py question1_aggregation/query.sql output.csv
```

## File Structure

```
part1_sql_analysis/
├── run_query.py          # Shared query runner
├── question1_aggregation/
│   ├── query.sql         # The SQL query
│   ├── run.py            # Simple runner script
│   ├── results.csv       # Query output
│   └── explanation.md    # Solution explanation
└── ...
```
