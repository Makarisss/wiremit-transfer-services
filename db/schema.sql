-- Transfers service schema (SQLite)
-- Money is stored as integer cents to avoid floating-point errors.
-- Dates are stored as UTC text, e.g. '2026-12-11 08:30:00'.

PRAGMA foreign_keys = ON;

CREATE TABLE customers (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name   TEXT NOT NULL CHECK (length(trim(full_name)) > 0),
    email       TEXT NOT NULL UNIQUE,
    created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE recipients (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id  INTEGER NOT NULL,
    full_name    TEXT NOT NULL CHECK (length(trim(full_name)) > 0),
    phone        TEXT,
    created_at   TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (customer_id) REFERENCES customers(id)
);

CREATE TABLE transfers (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id   INTEGER NOT NULL,
    recipient_id  INTEGER NOT NULL,
    amount_cents  INTEGER NOT NULL CHECK (amount_cents BETWEEN 1000 AND 100000),
    fee_cents     INTEGER NOT NULL CHECK (fee_cents >= 200),
    total_cents   INTEGER NOT NULL,
    status        TEXT NOT NULL DEFAULT 'PENDING'
                  CHECK (status IN ('PENDING', 'PAID', 'FAILED', 'CANCELLED')),
    created_at    TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (customer_id)  REFERENCES customers(id),
    FOREIGN KEY (recipient_id) REFERENCES recipients(id),
    CHECK (total_cents = amount_cents + fee_cents)
);

CREATE INDEX idx_recipients_customer ON recipients(customer_id);
CREATE INDEX idx_transfers_customer_created ON transfers(customer_id, created_at);
CREATE INDEX idx_transfers_status_created ON transfers(status, created_at);