-- Sample data (SQLite). Amounts are in cents.
-- Dates are relative to now, so the demo queries always return rows.
-- Fee rule: 3% of amount, minimum 200 cents (USD 2.00).
-- All names, emails and phone numbers are fictional.

INSERT INTO customers (id, full_name, email, created_at) VALUES
  (1, 'Tinashe Moyo',     'tinashe.moyo@example.com',     datetime('now', '-60 days')),
  (2, 'Makanaka Pasi',    'makanaka.pasi@example.com',    datetime('now', '-45 days')),
  (3, 'Nothando Sithole', 'nothando.sithole@example.com', datetime('now', '-30 days')),
  (4, 'Kudzai Mapfumo',   'kudzai.mapfumo@example.com',   datetime('now', '-5 days'));
-- Customer 4 has no transfers (used by query c).

INSERT INTO recipients (id, customer_id, full_name, phone, created_at) VALUES
  (1, 1, 'Rutendo Moyo',     '+263 771234567', datetime('now', '-55 days')),
  (2, 1, 'Tapiwa Moyo',      '+263 772345678', datetime('now', '-50 days')),
  (3, 2, 'Anesu Pasi',       '+263 773456789', datetime('now', '-40 days')),
  (4, 3, 'Tariro Sithole',   '+263 774567890', datetime('now', '-25 days')),
  (5, 3, 'Blessing Sithole', '+263 775678901', datetime('now', '-20 days'));

-- columns: customer_id, recipient_id, amount_cents, fee_cents, total_cents, status, created_at
INSERT INTO transfers
  (customer_id, recipient_id, amount_cents, fee_cents, total_cents, status, created_at) VALUES
  (1, 1,   5000,  200,   5200, 'PAID',      datetime('now', '-40 days')),
  (1, 1,  10000,  300,  10300, 'PAID',      datetime('now', '-3 days')),
  (1, 2,  20000,  600,  20600, 'PENDING',   datetime('now', '-3 hours')),
  (1, 2,   1000,  200,   1200, 'CANCELLED', datetime('now', '-2 days')),
  (2, 3,  66670, 2000,  68670, 'PAID',      datetime('now', '-1 days')),
  (2, 3,   3000,  200,   3200, 'FAILED',    datetime('now', '-6 hours')),
  (2, 3,  15000,  450,  15450, 'PENDING',   datetime('now', '-2 hours')),
  (3, 4, 100000, 3000, 103000, 'PAID',      datetime('now', '-20 days')),
  (3, 5,   8000,  240,   8240, 'PENDING',   datetime('now', '-10 minutes')),
  (3, 4,   2500,  200,   2700, 'PAID',      datetime('now', '-1 hours'));