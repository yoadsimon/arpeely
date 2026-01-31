-- Question 3: Day-over-Day Trends
-- Daily metrics with comparison to previous day (last 3 days)

WITH daily_aggregates AS (
    SELECT
        DATE(timestamp) AS calendar_day,
        COUNT(*) AS total_blocks,
        SUM(gas_used) AS total_gas_used
    FROM
        `bigquery-public-data.crypto_ethereum.blocks`
    WHERE
        timestamp IS NOT NULL
        AND gas_used IS NOT NULL
    GROUP BY
        DATE(timestamp)
),

with_previous_day AS (
    SELECT
        calendar_day,
        total_blocks,
        total_gas_used,
        LAG(total_blocks) OVER (ORDER BY calendar_day) AS prev_day_blocks,
        LAG(total_gas_used) OVER (ORDER BY calendar_day) AS prev_day_gas_used
    FROM
        daily_aggregates
),

with_changes AS (
    SELECT
        calendar_day,
        total_blocks,
        total_gas_used,
        total_blocks - prev_day_blocks AS blocks_absolute_change,
        total_gas_used - prev_day_gas_used AS gas_absolute_change,
        ROUND(100.0 * (total_blocks - prev_day_blocks) / NULLIF(prev_day_blocks, 0), 2) AS blocks_percentage_change,
        ROUND(100.0 * (total_gas_used - prev_day_gas_used) / NULLIF(prev_day_gas_used, 0), 2) AS gas_percentage_change
    FROM
        with_previous_day
    WHERE
        prev_day_blocks IS NOT NULL
)

SELECT
    calendar_day,
    total_blocks,
    total_gas_used,
    blocks_absolute_change,
    blocks_percentage_change,
    gas_absolute_change,
    gas_percentage_change
FROM
    with_changes
ORDER BY
    calendar_day DESC
LIMIT 3;
