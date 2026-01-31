-- Question 2: Ranking
-- Top 3 blocks by gas usage per calendar day

WITH daily_blocks AS (
    SELECT
        DATE(timestamp) AS calendar_day,
        number AS block_number,
        gas_used,
        ROW_NUMBER() OVER (
            PARTITION BY DATE(timestamp)
            ORDER BY gas_used DESC
        ) AS ranking
    FROM
        `bigquery-public-data.crypto_ethereum.blocks`
    WHERE
        timestamp IS NOT NULL
        AND gas_used IS NOT NULL
)

SELECT
    calendar_day,
    block_number,
    gas_used,
    ranking
FROM
    daily_blocks
WHERE
    ranking <= 3
ORDER BY
    calendar_day DESC,
    ranking ASC;
