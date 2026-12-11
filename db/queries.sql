-- PENDING transfers older than 1 hour, with customer and recipient names
SELECT t.id,
       c.full_name AS customer,
       r.full_name AS recipient,
       t.amount_cents / 100.0 AS amount_usd,
       t.created_at
FROM transfers t
JOIN customers  c ON c.id = t.customer_id
JOIN recipients r ON r.id = t.recipient_id
WHERE t.status = 'PENDING'
  AND t.created_at < datetime('now', '-1 hour')
ORDER BY t.created_at;

-- Total amount and total fees per customer for this month, highest first
SELECT c.id,
       c.full_name,
       SUM(t.amount_cents) / 100.0 AS total_amount_usd,
       SUM(t.fee_cents)    / 100.0 AS total_fees_usd
FROM customers c
JOIN transfers t ON t.customer_id = c.id
WHERE t.created_at >= date('now', 'start of month')
  AND t.created_at <  date('now', 'start of month', '+1 month')
  AND t.status <> 'CANCELLED'
GROUP BY c.id, c.full_name
ORDER BY total_amount_usd DESC;

-- Customers who have never sent a transfer
SELECT c.id, c.full_name, c.email
FROM customers c
LEFT JOIN transfers t ON t.customer_id = c.id
WHERE t.id IS NULL;