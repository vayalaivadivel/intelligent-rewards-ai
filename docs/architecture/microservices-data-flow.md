# Intelligent Rewards AI
# Microservices Architecture and Data Flow

**Document:** Microservices Data Flow  
**Version:** 1.0  
**Last Updated:** 05 December 2026  
**Architecture:** Event-Driven Microservices  
**Status:** Local E2E Integration Verified

---

# 1. Overview

Intelligent Rewards AI is a microservices-based rewards platform consisting
of three core backend services:

1. Customer Service
2. Transaction Service
3. Reward Service

The services communicate through REST APIs for synchronous operations and
Apache Kafka for asynchronous event-driven communication.

Each microservice maintains its own PostgreSQL database.

The transactional outbox pattern is used to publish business events reliably.

## 1.1 Architecture principles

- Microservice independence
- Database per service
- Event-driven communication
- REST API-based synchronous requests
- Kafka-based asynchronous events
- Transactional outbox pattern
- Customer eligibility validation
- Idempotent event processing
- Environment-specific resource naming
- Independent service deployment

---

# 2. Technology Stack

| Component | Technology |
|---|---|
| Backend language | Java 21 |
| Backend framework | Spring Boot 4.2.0 |
| API Gateway | Kong 3.9 |
| Messaging | Apache Kafka 4.1.1 |
| Database | PostgreSQL 16 |
| Database migration | Liquibase |
| API documentation | Swagger / OpenAPI |
| Containerization | Docker |
| Infrastructure | Terraform |
| CI/CD | GitHub Actions |

---

# 3. Microservice Responsibilities

## 3.1 Customer Service

**Port:** 8081

**Database:** intelligent_rewards_customer

**Database user:** rewards_customer_app

### Responsibilities

- Create customer profiles.
- Retrieve customer details.
- Update customer information.
- Activate customers.
- Deactivate customers.
- Maintain customer status history as applicable.
- Generate customer status change events.
- Persist events in the transactional outbox.
- Publish customer status events to Kafka.

### Customer statuses

- ACTIVE
- INACTIVE

### API

Update customer status:

PATCH /api/v1/customers/{customerId}/status

Example request:

```json
{
  "status": "INACTIVE"
}
```

Example activation request:

```json
{
  "status": "ACTIVE"
}
```

### Customer database responsibilities

Customer Service owns the customer master data.

Transaction Service does not directly access the Customer Service database.

Customer status changes are propagated through Kafka events.

---

## 3.2 Transaction Service

**Port:** 8080

**Database:** intelligent_rewards

**Database user:** rewards_app

### Responsibilities

- Accept card transactions.
- Validate customer eligibility.
- Maintain a local customer status projection.
- Reject transactions for inactive customers.
- Prevent duplicate transaction references.
- Persist transaction details.
- Generate transaction approval events.
- Maintain transaction outbox records.
- Consume customer status events.
- Consume reward calculation events.
- Update transaction reward status.

### Transaction validation rules

Before accepting a transaction:

1. Check whether the transaction reference already exists.
2. Check whether the customer exists in the local projection.
3. Verify that the customer status is ACTIVE.
4. Validate transaction request fields.
5. Persist the transaction.
6. Create the corresponding outbox event when applicable.

### Expected HTTP responses

| Scenario | HTTP response |
|---|---|
| Transaction successfully created | 201 |
| Duplicate transaction reference | 409 |
| Customer not found in projection | 422 |
| Customer INACTIVE | 422 |
| Invalid request | 400 |

### Transaction statuses

Transaction status represents the result of the card transaction.

Example:

- APPROVED
- DECLINED

### Reward statuses

Reward status represents the downstream reward processing state.

Example:

- PENDING
- APPROVED

The exact available enum values are defined by the application implementation.

---

## 3.3 Reward Service

**Port:** 8082

**Database:** intelligent_rewards_reward

**Database user:** rewards_reward_app

### Responsibilities

- Consume approved transaction events.
- Calculate reward points.
- Persist reward records.
- Generate reward calculation events.
- Maintain reward outbox records.
- Publish reward calculation events to Kafka.

### Reward calculation

The currently verified example uses:

Reward points = floor(transaction amount / 100)

Example:

Transaction amount = INR 5,000

Reward points = 5,000 / 100

Reward points = 50

This is the configured rule used in the local E2E test. Future reward rules may be configurable.

### Reward statuses

The verified Reward Service status is:

CALCULATED

This is different from the Transaction Service reward status:

APPROVED

---

# 4. Database Architecture

Each microservice owns an independent PostgreSQL database.

| Microservice | Database | Important tables |
|---|---|---|
| Customer Service | intelligent_rewards_customer | Customer and customer outbox |
| Transaction Service | intelligent_rewards | card_transaction, customer, outbox_event |
| Reward Service | intelligent_rewards_reward | reward, reward_outbox |

## 4.1 Customer database

Database:

intelligent_rewards_customer

Ownership:

Customer Service

Stores:

- Customer master records.
- Customer status.
- Customer status change outbox events.

## 4.2 Transaction database

Database:

intelligent_rewards

Ownership:

Transaction Service

Stores:

- Card transaction records.
- Customer status projection.
- Transaction outbox events.

The customer table is a local projection maintained from Customer Service events.

## 4.3 Reward database

Database:

intelligent_rewards_reward

Ownership:

Reward Service

Stores:

- Reward records.
- Reward references.
- Transaction references.
- Customer references.
- Transaction amounts.
- Points earned.
- Reward status.
- Reward outbox events.

---

# 5. Kafka Topics and Event Communication

The platform uses the following Kafka topics.

| Kafka topic | Producer | Consumer | Purpose |
|---|---|---|---|
| customer.status.changed.v1-local | Customer Service | Transaction Service | Synchronize customer status |
| transaction.approved.v1-local | Transaction Service | Reward Service | Trigger reward calculation |
| reward.calculated.v1-local | Reward Service | Transaction Service | Update transaction reward status |

## 5.1 CustomerStatusChanged event

Producer:

Customer Service

Consumer:

Transaction Service

Topic:

customer.status.changed.v1-local

Purpose:

Synchronize customer status into the Transaction Service customer projection.

Example event:

```json
{
  "eventId": "774519bb-b08f-46b6-b8ff-6ee8b881522e",
  "eventType": "CustomerStatusChanged",
  "eventVersion": 1,
  "customerId": "7772c4ee-c32a-416e-bc7e-268dfb47ad76",
  "oldStatus": "ACTIVE",
  "newStatus": "INACTIVE",
  "occurredAt": "2026-12-05T16:20:53.033659799+05:30"
}
```

## 5.2 TransactionApproved event

Producer:

Transaction Service

Consumer:

Reward Service

Topic:

transaction.approved.v1-local

Purpose:

Notify Reward Service that an approved transaction is available for reward calculation.

The event carries the transaction information required by Reward Service.

## 5.3 RewardCalculated event

Producer:

Reward Service

Consumer:

Transaction Service

Topic:

reward.calculated.v1-local

Purpose:

Notify Transaction Service that reward calculation has completed.

Transaction Service consumes this event and updates the corresponding transaction reward status.

---

# 6. Overall Architecture and Data Flow

```mermaid
flowchart TB
    U["Client / API Consumer"]
    K["Kong API Gateway :8000"]

    subgraph CS["Customer Service :8081"]
        CA["Customer REST API"]
        CDB[("Customer PostgreSQL DB")]
        COB[("Customer Outbox")]
        CP["Customer Outbox Publisher"]
        CA --> CDB
        CA --> COB
        COB --> CP
    end

    subgraph TS["Transaction Service :8080"]
        TA["Transaction REST API"]
        TDB[("Transaction PostgreSQL DB")]
        CPROJ[("Customer Projection")]
        TOB[("Transaction Outbox")]
        TP["Transaction Outbox Publisher"]
        TL["Customer Status Kafka Consumer"]
        TR["Reward Calculated Kafka Consumer"]
        TA --> CPROJ
        TA --> TDB
        TA --> TOB
        TOB --> TP
        TL --> CPROJ
        TR --> TDB
    end

    subgraph RS["Reward Service :8082"]
        RL["Transaction Approved Kafka Consumer"]
        RDB[("Reward PostgreSQL DB")]
        ROB[("Reward Outbox")]
        RP["Reward Outbox Publisher"]
        RL --> RDB
        RDB --> ROB
        ROB --> RP
    end

    subgraph KF["Apache Kafka"]
        K1["customer.status.changed.v1-local"]
        K2["transaction.approved.v1-local"]
        K3["reward.calculated.v1-local"]
    end

    U --> K
    K --> CA
    K --> TA

    CP --> K1
    K1 --> TL

    TP --> K2
    K2 --> RL

    RP --> K3
    K3 --> TR
```

---

# 7. Complete Successful Transaction Sequence

The following sequence represents an approved transaction for an ACTIVE customer.

```mermaid
sequenceDiagram
    autonumber
    actor Client
    participant CS as Customer Service
    participant CDB as Customer DB
    participant K as Kafka
    participant TS as Transaction Service
    participant TDB as Transaction DB
    participant RS as Reward Service
    participant RDB as Reward DB

    Client->>CS: Create or update customer
    CS->>CDB: Save customer
    CS->>CDB: Save customer outbox event
    CS->>K: Publish CustomerStatusChanged
    K-->>TS: CustomerStatusChanged
    TS->>TDB: Update customer projection

    Client->>TS: Create transaction
    TS->>TDB: Validate customer ACTIVE
    TDB-->>TS: Customer ACTIVE
    TS->>TDB: Save transaction and outbox
    TS->>K: Publish TransactionApproved
    K-->>RS: TransactionApproved

    RS->>RDB: Calculate and save reward
    RS->>RDB: Save reward outbox
    RS->>K: Publish RewardCalculated
    K-->>TS: RewardCalculated
    TS->>TDB: Update reward_status APPROVED
```

---

# 8. Customer Lifecycle Scenarios

## Scenario 1: Customer creation

Flow:

1. Client submits customer creation request.
2. Customer Service validates the request.
3. Customer Service persists the customer.
4. Customer status is initialized.
5. Customer creation completes.

The CustomerStatusChanged event is generated only when the implemented status-change logic requires it.

## Scenario 2: Customer activation

Initial status:

INACTIVE

New status:

ACTIVE

Flow:

1. Client invokes Customer Service status API.
2. Customer Service updates the customer record.
3. Customer Service creates the status-change outbox event.
4. Outbox publisher sends the event to Kafka.
5. Transaction Service consumes the event.
6. Customer projection is updated to ACTIVE.

Result:

The customer becomes eligible for new transactions after the projection update.

## Scenario 3: Customer deactivation

Initial status:

ACTIVE

New status:

INACTIVE

Flow:

1. Client invokes Customer Service status API.
2. Customer Service updates the customer record.
3. Customer Service creates the status-change outbox event.
4. Outbox publisher sends the event to Kafka.
5. Transaction Service consumes the event.
6. Customer projection is updated to INACTIVE.

Result:

New transactions from the inactive customer are rejected.

Existing transactions and rewards are not automatically reversed by this status change.

---

# 9. Transaction Processing Scenarios

## Scenario 1: Active customer transaction

Precondition:

Customer status = ACTIVE

Flow:

1. Client submits transaction.
2. Transaction Service checks transaction reference.
3. Transaction Service checks customer projection.
4. Customer is ACTIVE.
5. Transaction is persisted.
6. Transaction outbox event is created.
7. TransactionApproved event is published.
8. Reward Service consumes the event.

Expected result:

HTTP 201.

## Scenario 2: Inactive customer transaction

Precondition:

Customer status = INACTIVE

Flow:

1. Client submits transaction.
2. Transaction Service checks customer projection.
3. Customer status is INACTIVE.
4. Transaction Service rejects the request.

Expected result:

HTTP 422.

Error:

Customer is not eligible to perform transactions.

No transaction should be persisted.

## Scenario 3: Customer missing from projection

Precondition:

Customer ID is not present in Transaction Service customer projection.

Flow:

1. Client submits transaction.
2. Transaction Service searches customer projection.
3. Customer record is missing.
4. Transaction Service rejects the request.

Expected result:

HTTP 422.

## Scenario 4: Duplicate transaction reference

Precondition:

Transaction reference already exists.

Flow:

1. Client submits transaction.
2. Transaction Service detects duplicate reference.
3. Request is rejected.

Expected result:

HTTP 409 Conflict.

## Scenario 5: Declined transaction

A declined transaction must not trigger the approved-transaction reward flow.

The exact persistence and status behavior should follow the Transaction Service implementation.

---

# 10. Reward Processing Scenarios

## Scenario 1: Approved transaction

1. Reward Service consumes TransactionApproved.
2. Reward Service validates event data.
3. Reward Service calculates points.
4. Reward Service persists the reward record.
5. Reward Service creates RewardCalculated outbox event.
6. Outbox publisher publishes the event to Kafka.
7. Transaction Service consumes RewardCalculated.
8. Transaction Service updates reward status.

## Scenario 2: Reward calculation example

Transaction:

INR 5,000

Calculation rule:

floor(amount / 100)

Points:

50

Expected Reward Service status:

CALCULATED

Expected Transaction Service reward status after event processing:

APPROVED

## Scenario 3: Duplicate transaction event

Reward Service should prevent duplicate reward creation using the unique transaction_id constraint.

The database has a unique constraint on reward.transaction_id.

Duplicate-event handling should be verified against the actual consumer implementation.

## Scenario 4: Reward publication failure

If Kafka publication fails:

1. Reward outbox record remains eligible for retry according to implementation.
2. Publisher records the failure.
3. Retry processing attempts publication.
4. The event should not be considered published until successful.

---

# 11. Business Scenario Decision Flow

```mermaid
flowchart TD
    A["Incoming request"] --> B{"Request type"}

    B -->|"Customer update"| C["Customer Service"]
    C --> D{"Status changed?"}
    D -->|"No"| E["No status-change event"]
    D -->|"Yes"| F["Save customer and outbox"]
    F --> G["Publish CustomerStatusChanged"]
    G --> H["Update Transaction customer projection"]

    B -->|"Transaction"| I["Transaction Service"]
    I --> J{"Duplicate reference?"}
    J -->|"Yes"| K["HTTP 409"]
    J -->|"No"| L{"Customer projection exists?"}
    L -->|"No"| M["HTTP 422"]
    L -->|"Yes"| N{"Customer ACTIVE?"}
    N -->|"No"| O["HTTP 422"]
    N -->|"Yes"| P["Save transaction and outbox"]

    P --> Q{"Approved transaction?"}
    Q -->|"No"| R["No reward approval event"]
    Q -->|"Yes"| S["Publish TransactionApproved"]
    S --> T["Reward Service"]
    T --> U["Calculate and save reward"]
    U --> V["Publish RewardCalculated"]
    V --> W["Transaction Service updates reward status"]
```

---

# 12. Customer Deactivation and Reactivation End-to-End Flow

```mermaid
flowchart TD
    A["Customer ACTIVE"] --> B["Deactivate customer"]
    B --> C["Customer DB updated"]
    C --> D["Customer outbox"]
    D --> E["Kafka customer.status.changed.v1-local"]
    E --> F["Transaction projection INACTIVE"]
    F --> G["Submit transaction"]
    G --> H["HTTP 422 - Rejected"]
    H --> I["No transaction persisted"]

    I --> J["Reactivate customer"]
    J --> K["Customer outbox"]
    K --> L["Kafka customer.status.changed.v1-local"]
    L --> M["Transaction projection ACTIVE"]
    M --> N["Submit transaction"]
    N --> O["HTTP 201 - Accepted"]
    O --> P["TransactionApproved event"]
    P --> Q["Reward calculation"]
    Q --> R["RewardCalculated event"]
    R --> S["Transaction reward status APPROVED"]
```

---

# 13. Failure Handling and Reliability

## 13.1 Transactional outbox

Each service stores its business data and associated outbox event within
the same database transaction.

This avoids the dual-write problem between the database and Kafka.

## 13.2 Asynchronous event delivery

Kafka communication is asynchronous.

Consumers may process events after a delay.

API responses should not be assumed to indicate that every downstream
consumer has completed processing.

## 13.3 Event ordering

Customer status events contain occurredAt timestamps.

Transaction Service ignores older customer status events when the stored
projection has a newer timestamp.

## 13.4 Duplicate processing

Event consumers should be designed to handle duplicate delivery safely.

Database constraints provide additional protection for duplicate records.

## 13.5 Failure monitoring

Monitor:

- Outbox PENDING records.
- Outbox PUBLISHED records.
- Outbox FAILED records.
- Kafka consumer errors.
- Retry attempts.
- Last error details.
- Service health endpoints.

---

# 14. Local Service Endpoints

| Component | Endpoint |
|---|---|
| Kong API Gateway | http://localhost:8000 |
| Transaction Service | http://localhost:8080 |
| Customer Service | http://localhost:8081 |
| Reward Service | http://localhost:8082 |
| Customer Swagger | http://localhost:8081/swagger-ui/index.html |

Health endpoints:

```bash
curl -i http://localhost:8080/actuator/health
curl -i http://localhost:8081/actuator/health
curl -i http://localhost:8082/actuator/health
```

---

# 15. Verified End-to-End Execution Evidence

Execution date:

05 December 2026

Customer ID:

7772c4ee-c32a-416e-bc7e-268dfb47ad76

Customer status transition:

ACTIVE -> INACTIVE -> ACTIVE

## Inactive customer test

Transaction reference:

TXN-CUSTOMER-INACTIVE-001

Result:

HTTP 422

Database verification:

0 rows returned for the rejected transaction reference.

## Reactivated customer test

Transaction reference:

TXN-CUSTOMER-REACTIVATED-001

Transaction ID:

06335ed4-710b-439d-9878-2e2ac1afb776

Transaction amount:

INR 5,000.00

Transaction status:

APPROVED

Transaction Service reward status:

APPROVED

## Reward verification

Reward ID:

378e3bb6-3bd8-4dce-a34f-97dd83da2537

Reward reference:

RWD-F1DB324ACDCC

Points earned:

50

Reward Service status:

CALCULATED

## Reward outbox verification

Outbox ID:

6943d276-106b-4a2d-b121-2ec1e1813d0f

Event:

RewardCalculated

Topic:

reward.calculated.v1-local

Publication status:

PUBLISHED

Attempts:

0

## Verified results

| Test | Result |
|---|---|
| Customer status change | PASS |
| Customer status Kafka event | PASS |
| Customer projection update | PASS |
| Inactive customer rejection | PASS |
| Rejected transaction not persisted | PASS |
| Customer reactivation | PASS |
| Active customer transaction creation | PASS |
| Transaction approved event flow | Previously E2E verified |
| Reward calculation | PASS |
| 50 reward points | PASS |
| Reward outbox publication | PASS |
| Transaction reward status update | PASS |

Note: Independent inspection of the exact RewardCalculated Kafka message
for the latest transaction remains a separate verification step.

---

# 16. Future Architecture Extensions

The architecture can be extended with:

- AI-powered rewards assistant.
- RAG-based rewards knowledge retrieval.
- Customer rewards recommendation engine.
- Personalized campaign recommendations.
- Fraud detection and anomaly analysis.
- Natural language transaction analytics.
- Customer segmentation.
- AI-driven customer support.
- React-based rewards portal.
- AWS ECS Fargate deployment.
- Centralized monitoring and observability.

These are future extensions and should not be treated as currently
implemented capabilities.

---

# 17. Related Documentation

- docs/architecture/solution-overview.md
- docs/architecture/microservices-data-flow.md
- docs/diagrams/
- docs/adr/
- docs/execution/

---

# 18. Conclusion

The Intelligent Rewards AI core backend demonstrates an event-driven
microservices architecture using Spring Boot, PostgreSQL, Kafka and Kong.

Customer Service owns customer master data.

Transaction Service validates customer eligibility and manages transactions.

Reward Service calculates and persists rewards.

Kafka provides asynchronous communication between the services, while
the transactional outbox pattern supports reliable event publication.

The local E2E execution has verified customer deactivation, transaction
rejection, customer reactivation, successful transaction creation,
reward calculation and reward event publication.
