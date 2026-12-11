# Transfers Service

![CI](https://github.com/Makarisss/wiremit-transfer-services/actions/workflows/ci.yml/badge.svg)

A small REST API that lets customers send money in USD to saved recipients.
It validates each request, calculates the fee (3% of the amount, minimum
USD 2.00), stores the transfer as PENDING, and lets you fetch, list or cancel it.

**Stack:** Python 3, Flask, SQLite, gunicorn, pytest, GitHub Actions (Docker: see below)

## Where I focused

**Backend.** I spent most of my extra time on strict input validation, consistent
error responses, safe money handling and thorough tests (see "Design decisions").

## How to run it (without Docker)

Requires Python 3.11 or newer.

```powershell
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m flask --app app run
```

The API is at http://127.0.0.1:5000. On first start the database is created
automatically from `db/schema.sql` and `db/sample_data.sql`.

Optional: copy `.env.example` to `.env` to change the database path. No secrets are
needed, because SQLite is a local file.

## How to run the tests

```powershell
python -m pytest -v
```

Tests run on every push through GitHub Actions (see the Actions tab).

## Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/health` | `{"status": "ok"}`, or 503 if the database is unreachable |
| POST | `/transfers` | Create a transfer. Body: `customerId`, `recipientId`, `amount`. Returns 201, or 400 |
| GET | `/transfers/{id}` | One transfer, or 404 |
| PATCH | `/transfers/{id}/cancel` | Cancels a PENDING transfer. 409 if not PENDING, 404 if missing |
| GET | `/customers/{id}/transfers` | A customer's transfers, newest first. Optional `?status=` filter |

Example:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/transfers -ContentType "application/json" -Body '{"customerId":1,"recipientId":1,"amount":100}'
```

Every error has the same shape: `{"error": "message"}`.

## SQL files

- `db/schema.sql`: tables, keys and constraints
- `db/sample_data.sql`: 4 customers, 5 recipients, 10 transfers (all fictional)
- `db/queries.sql`: the three required queries

## Design decisions

- **Money is never a float.** The database stores integer cents, the code uses
  `Decimal`, and the API returns amounts as strings such as `"103.00"`.
- **Fee function fixed.** The original had four problems: rate `0.3` instead of
  `0.03`, `fee == 2` (a comparison, so the minimum never applied), `round()` dropping
  the cents (and rounding halves to even), and float arithmetic.
- **Rules are enforced twice.** The API validates input, and the database has CHECK
  constraints (status values, amount range, minimum fee, total = amount + fee).
- **Safe cancellation.** One atomic `UPDATE ... WHERE status = 'PENDING'`, so two
  simultaneous cancels cannot both succeed.
- **Clear status codes.** 400 invalid input, 404 not found, 409 wrong state, 503
  database down.
- **SQL injection safe.** Every query uses `?` placeholders.

## Assumptions

- SQLite is used for simplicity and zero setup. The SQL is standard and would move to
  PostgreSQL in production, where concurrent writes matter.
- The amount range (10 to 1,000) is inclusive. Amounts with more than 2 decimal
  places are rejected, not rounded. The fee is rounded half-up to the cent.
- Only USD is supported.
- An unknown customer or recipient returns 400 (invalid input). A recipient owned by
  another customer returns the same message, so it does not reveal other customers' data.
- There is no authentication in this version.
- `?status=` is case-insensitive and an invalid value returns 400.
- Query (b) excludes CANCELLED transfers, because the money never moved.
- Timestamps are UTC. Sample data uses dates relative to "now" so the demo queries
  always return rows.

## Docker
- docker compose up --build


## What I would do next

- Authentication, so a customer can only create and view their own transfers
- Idempotency keys, so a retry cannot create a duplicate transfer
- Marking transfers PAID or FAILED from a payment provider
- Pagination on the list endpoint
- PostgreSQL and database migrations
- Rate limiting and request logging
- A simple web page that uses the API

Everything in the brief is built. I did not build a web or mobile front end, because I chose to focus on the backend. The Docker setup was tested locally on Windows and the tests run in GitHub Actions.