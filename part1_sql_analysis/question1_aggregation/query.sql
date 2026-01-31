-- Question 1
SELECT
    number AS block_number,
    ARRAY_LENGTH(withdrawals) AS withdrawal_count,
    (SELECT SUM(CAST(w.amount AS INT64)) FROM UNNEST(withdrawals) AS w) AS total_withdrawal_amount
FROM
    `bigquery-public-data.crypto_ethereum.blocks`
WHERE
    timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
    AND ARRAY_LENGTH(withdrawals) >= 5
ORDER BY
    number DESC;
