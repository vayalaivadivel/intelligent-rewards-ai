# 06 - Customer, Transaction and Reward E2E Execution

## 1. Objective

Verify the complete customer eligibility and reward processing journey.

The integration flow:

Customer API
    |
    v
Customer database
    |
    v
Customer outbox
    |
    v
Kafka: customer.status.changed.v1-local
    |
    v
Transaction Service customer projection
    |
    v
Transaction API
    |
    v
Transaction database and outbox
    |
    v
Kafka: transaction.approved.v1-local
    |
    v
Reward Service
    |
    v
Reward database and outbox
    |
    v
Kafka: reward.calculated.v1-local
    |
    v
Transaction Service reward status update

## 2. Verify service health

```bash
curl -i http://localhost:8080/actuator/health
curl -i http://localhost:8081/actuator/health
curl -i http://localhost:8082/actuator/health
```

## 3. Create customer

Use Customer Service Swagger:

http://localhost:8081/swagger-ui/index.html

The test customer used during the verified execution:

Customer ID:

7772c4ee-c32a-416e-bc7e-268dfb47ad76

Customer reference:

CUST-8F35FE2EC5D2

Email:

arun.e2e@example.com

Initial status:

ACTIVE

## 4. Change customer status to INACTIVE

```bash
curl -i -X PATCH \
  http://localhost:8081/api/v1/customers/7772c4ee-c32a-416e-bc7e-268dfb47ad76/status \
  -H "Content-Type: application/json" \
  -d '{"status":"INACTIVE"}'
```

Expected:

HTTP 200

Customer status:

INACTIVE

## 5. Verify Customer Service outbox

Connect:

```bash
psql -h localhost -p 5432 \
  -U rewards_customer_app \
  -d intelligent_rewards_customer \
  -W
```

Inspect the outbox table:

```sql
\dt
```

Use the actual outbox table name shown by PostgreSQL.

Verify the event has:

- Event type: CustomerStatusChanged
- Topic: customer.status.changed.v1-local
- Status: PUBLISHED

Exit:

```sql
\q
```

## 6. Verify Kafka customer status event

```bash
docker exec -it intelligent-rewards-kafka-local \
  /opt/kafka/bin/kafka-console-consumer.sh \
  --bootstrap-server localhost:9092 \
  --topic customer.status.changed.v1-local \
  --from-beginning \
  --timeout-ms 10000
```

Expected event fields:

- eventId
- eventType
- eventVersion
- customerId
- oldStatus
- newStatus
- occurredAt

Expected status transition:

ACTIVE -> INACTIVE

## 7. Verify Transaction Service customer projection

Connect:

```bash
psql -h localhost -p 5432 \
  -U rewards_app \
  -d intelligent_rewards \
  -W
```

Run:

```sql
SELECT
    customer_id,
    customer_status,
    status_updated_at
FROM customer
WHERE customer_id = '7772c4ee-c32a-416e-bc7e-268dfb47ad76';
```

Expected:

customer_status = INACTIVE

## 8. Attempt transaction for inactive customer

```bash
curl -i -X POST \
  http://localhost:8080/api/v1/transactions \
  -H "Content-Type: application/json" \
  -d '{
    "transactionReference": "TXN-CUSTOMER-INACTIVE-001",
    "customerId": "7772c4ee-c32a-416e-bc7e-268dfb47ad76",
    "cardNetwork": "VISA",
    "merchantId": "MERCHANT-001",
    "merchantName": "Test Merchant",
    "transactionAmount": 5000.00,
    "currency": "INR",
    "transactionStatus": "APPROVED",
    "transactionTimestamp": "2026-12-05T11:20:00Z"
  }'
```

Verified result:

HTTP 422

Message:

Customer is not eligible to perform transactions. Status: INACTIVE

## 9. Verify rejected transaction was not persisted

Transaction Service database connection:

```bash
psql -h localhost -p 5432 \
  -U rewards_app \
  -d intelligent_rewards \
  -W
```

Run:

```sql
SELECT *
FROM card_transaction
WHERE transaction_reference = 'TXN-CUSTOMER-INACTIVE-001';
```

Verified result during the execution:

0 rows.

Exit:

```sql
\q
```

## 10. Reactivate customer

```bash
curl -i -X PATCH \
  http://localhost:8081/api/v1/customers/7772c4ee-c32a-416e-bc7e-268dfb47ad76/status \
  -H "Content-Type: application/json" \
  -d '{"status":"ACTIVE"}'
```

Expected:

HTTP 200

Customer status:

ACTIVE

Allow time for Kafka event consumption.

## 11. Verify ACTIVE customer projection

```bash
psql -h localhost -p 5432 \
  -U rewards_app \
  -d intelligent_rewards \
  -W
```

```sql
SELECT
    customer_id,
    customer_status,
    status_updated_at
FROM customer
WHERE customer_id = '7772c4ee-c32a-416e-bc7e-268dfb47ad76';
```

Verified result:

customer_status = ACTIVE

## 12. Create transaction for reactivated customer

```bash
curl -i -X POST \
  http://localhost:8080/api/v1/transactions \
  -H "Content-Type: application/json" \
  -d '{
    "transactionReference": "TXN-CUSTOMER-REACTIVATED-001",
    "customerId": "7772c4ee-c32a-416e-bc7e-268dfb47ad76",
    "cardNetwork": "VISA",
    "merchantId": "MERCHANT-001",
    "merchantName": "Test Merchant",
    "transactionAmount": 5000.00,
    "currency": "INR",
    "transactionStatus": "APPROVED",
    "transactionTimestamp": "2026-12-05T11:30:00Z"
  }'
```

Verified result:

HTTP 201

Transaction ID:

06335ed4-710b-439d-9878-2e2ac1afb776

Initial reward status:

PENDING

## 13. Verify Transaction Service record

Connect:

```bash
psql -h localhost -p 5432 \
  -U rewards_app \
  -d intelligent_rewards \
  -W
```

Run:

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
WHERE transaction_reference = 'TXN-CUSTOMER-REACTIVATED-001';
```

Verified result:

- Transaction status: APPROVED
- Reward status: APPROVED

Exit:

```sql
\q
```

## 14. Verify Reward Service database

Connect:

```bash
psql -h localhost -p 5432 \
  -U rewards_reward_app \
  -d intelligent_rewards_reward \
  -W
```

Inspect reward:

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
WHERE transaction_id = '06335ed4-710b-439d-9878-2e2ac1afb776';
```

Verified result:

- Reward ID: 378e3bb6-3bd8-4dce-a34f-97dd83da2537
- Reward reference: RWD-F1DB324ACDCC
- Transaction amount: 5000.00 INR
- Points earned: 50
- Reward Service status: CALCULATED

The configured reward calculation rule produced 50 points for this transaction.

## 15. Verify Reward Service outbox

Important: reward_outbox.aggregate_id refers to the Reward ID,
not the Transaction ID.

Run:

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
WHERE aggregate_id = '378e3bb6-3bd8-4dce-a34f-97dd83da2537'
ORDER BY created_at DESC;
```

Verified result:

- Event type: RewardCalculated
- Topic: reward.calculated.v1-local
- Status: PUBLISHED
- Attempts: 0
- Last error: NULL

Outbox event ID:

6943d276-106b-4a2d-b121-2ec1e1813d0f

Exit:

```sql
\q
```

## 16. E2E execution results

| Test | Result |
|---|---|
| Customer creation | PASS |
| ACTIVE to INACTIVE | PASS |
| Customer status event published | PASS |
| Transaction projection updated | PASS |
| Inactive transaction rejected | PASS |
| HTTP 422 validation | PASS |
| Rejected transaction not persisted | PASS |
| INACTIVE to ACTIVE | PASS |
| ACTIVE projection updated | PASS |
| Reactivated customer transaction accepted | PASS |
| HTTP 201 creation | PASS |
| Reward calculation | PASS |
| 50 reward points calculated | PASS |
| Reward outbox published | PASS |
| Transaction reward status APPROVED | PASS |

## 17. Execution evidence

Execution date:

05 December 2026

Transaction reference:

TXN-CUSTOMER-REACTIVATED-001

Transaction ID:

06335ed4-710b-439d-9878-2e2ac1afb776

Customer ID:

7772c4ee-c32a-416e-bc7e-268dfb47ad76

Amount:

INR 5000.00

Points:

50

Final Transaction Service reward status:

APPROVED

Reward Service status:

CALCULATED

Reward outbox status:

PUBLISHED

## 18. Remaining verification

The reward outbox record was verified as PUBLISHED, and the Transaction Service
record was verified as APPROVED.

An independent Kafka consumer inspection of the exact RewardCalculated
message for this transaction remains a separate verification step.

## 19. Important testing notes

- Use a unique transactionReference for each new transaction.
- Allow time for asynchronous Kafka consumers and outbox publishers.
- Check the customer projection before submitting a transaction.
- Use the actual database and table names configured for each service.
- Do not assume a reward status is updated synchronously.
- Do not delete local databases when performing normal shutdown.
