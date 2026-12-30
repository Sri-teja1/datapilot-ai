SELECT
    customer_id,
    transaction_id,
    transaction_amount,
    transaction_date,
    ROW_NUMBER() OVER (
        PARTITION BY customer_id
        ORDER BY transaction_date DESC
    ) AS transaction_rank
FROM customer_transactions
WHERE transaction_amount > 1000
QUALIFY transaction_rank = 1;