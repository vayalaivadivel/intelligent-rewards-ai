# 02 - PostgreSQL Database Setup

## 1. PostgreSQL connection details

PostgreSQL runs locally on port 5432.

The platform uses separate databases for the services.

| Service | Database | Database user |
|---|---|---|
| Transaction Service | intelligent_rewards | rewards_app |
| Customer Service | intelligent_rewards_customer | rewards_customer_app |
| Reward Service | intelligent_rewards_reward | rewards_reward_app |

Passwords are managed locally and must not be committed.

## 2. Verify PostgreSQL

```bash
pg_isready -h localhost -p 5432
```

## 3. Transaction Service database

Connect:

```bash
psql -h localhost -p 5432 \
  -U rewards_app \
  -d intelligent_rewards \
  -W
```

List tables:

```sql
\dt
```

Important tables:

- card_transaction
- customer
- outbox_event
- databasechangelog
- databasechangeloglock

Inspect transaction:

```sql
SELECT
    id,
    transaction_reference,
    customer_id,
    transaction_amount,
    transaction_status,
    reward_status,
    created_at
FROM card_transaction
ORDER BY created_at DESC
LIMIT 10;
```

Inspect customer projection:

```sql
SELECT
    customer_id,
    customer_status,
    status_updated_at
FROM customer
ORDER BY status_updated_at DESC
LIMIT 10;
```

Inspect transaction outbox:

```sql
SELECT *
FROM outbox_event
ORDER BY created_at DESC
LIMIT 10;
```

Exit:

```sql
\q
```

## 4. Customer Service database

Connect:

```bash
psql -h localhost -p 5432 \
  -U rewards_customer_app \
  -d intelligent_rewards_customer \
  -W
```

List tables:

```sql
\dt
```

Inspect customer records:

```sql
SELECT *
FROM customer
ORDER BY created_at DESC
LIMIT 10;
```

Inspect customer outbox events:

```sql
SELECT *
FROM customer_outbox_event
ORDER BY created_at DESC
LIMIT 10;
```

Note: Confirm the actual outbox table name with \dt if the schema changes.

Exit:

```sql
\q
```

## 5. Reward Service database

Connect:

```bash
psql -h localhost -p 5432 \
  -U rewards_reward_app \
  -d intelligent_rewards_reward \
  -W
```

List tables:

```sql
\dt
```

Known tables:

- reward
- reward_outbox
- databasechangelog
- databasechangeloglock

Inspect reward records:

```sql
SELECT
    id,
    reward_reference,
    transaction_id,
    customer_id,
    transaction_amount,
    currency,
    points_earned,
    reward_status,
    created_at,
    updated_at
FROM reward
ORDER BY created_at DESC
LIMIT 10;
```

Inspect reward outbox:

```sql
SELECT
    id,
    aggregate_type,
    aggregate_id,
    event_type,
    topic,
    status,
    attempts,
    created_at,
    published_at,
    last_error
FROM reward_outbox
ORDER BY created_at DESC
LIMIT 10;
```

Exit:

```sql
\q
```

## 6. Database migration

Liquibase manages database schema migrations.

Each Spring Boot service should execute its configured Liquibase changelog
during startup.

Verify successful startup logs and the databasechangelog table.

Do not manually modify production schemas.
