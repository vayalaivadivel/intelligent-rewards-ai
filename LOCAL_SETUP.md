# Intelligent Rewards AI — Local Setup

This guide prepares a fresh Ubuntu development machine to run the project locally. It covers Java/Spring Boot services, PostgreSQL, Kafka, Kong, RAG and Agentic AI.

> **Important:** This setup creates the three Java-service databases and the RAG database if they do not already exist. It does not drop databases, reset schemas, delete Docker volumes, or overwrite existing data. Liquibase applies each service's own changelog when that service starts.

## 1. Prerequisites

Recommended baseline:

- Ubuntu 22.04/24.04
- Git
- OpenJDK 21
- Maven 3.9+
- Docker Engine and Docker Compose plugin
- PostgreSQL 16 (local service, listening on `localhost:5432`)
- Python 3.12
- `curl`, `jq`, `ss`, `pg_isready`, `psql`

Check versions:

```bash
java -version
mvn -version
docker --version
docker compose version
psql --version
python3.12 --version
```

### Install Java 21 and common utilities

```bash
sudo apt update
sudo apt install -y openjdk-21-jdk maven git curl jq iproute2 postgresql-client python3.12 python3.12-venv python3-pip
```

Set Java 21 (adjust the path if your distribution uses another location):

```bash
sudo update-alternatives --config java
sudo update-alternatives --config javac
java -version
```

### Install Docker Engine

If Docker is not already installed, follow Docker's official Ubuntu installation instructions:
https://docs.docker.com/engine/install/ubuntu/

Then enable and start Docker:

```bash
sudo systemctl enable --now docker
sudo usermod -aG docker "$USER"
```

Log out and log back in so the group change takes effect. Verify:

```bash
docker run --rm hello-world
docker compose version
```

## 2. Clone the repository

```bash
git clone <YOUR_REPOSITORY_URL> intelligent-rewards-ai
cd intelligent-rewards-ai
```

All commands below assume the current directory is the repository root.

## 3. Configure environment files and secrets

The real `.env` files must not be committed. Copy the checked-in templates and fill in your own credentials:

```bash
cp ai-services/rag-service/.env.example ai-services/rag-service/.env
cp ai-services/agentic-ai/.env.example ai-services/agentic-ai/.env
```

Edit both `.env` files and set your own OpenAI API key. The RAG database URL must use the same password configured for the RAG PostgreSQL role:

```dotenv
RAG_DATABASE_URL=postgresql+psycopg://rewards_rag_app:YOUR_LOCAL_PASSWORD@localhost:5432/intelligent_rewards_rag_local
RAG_OPENAI_API_KEY=YOUR_OPENAI_API_KEY
```

Agentic AI:

```dotenv
REWARDS_AGENT_OPENAI_API_KEY=YOUR_OPENAI_API_KEY
REWARDS_AGENT_RAG_SERVICE_URL=http://localhost:8003
REWARDS_AGENT_LLM_MODEL=gpt-4.1-mini
```

Do not paste real API keys into Git, documentation, or shared chat messages.

### Java database credentials

The supplied Java `application-local.yml` files currently contain the local password `vadivel`. Transaction and Customer have username/URL environment-variable support; Reward's local YAML currently has fixed URL and username. For a new developer, use the same local password for the Java roles unless you first update those YAML settings to use environment variables.

The setup script defaults the Java local password to `vadivel` to match the supplied local configuration. You can override it before running the script:

```bash
export JAVA_DB_PASSWORD='choose-a-local-password'
```

If you change this value, update the `password` entries in all three Java `application-local.yml` files to match. Prefer replacing hardcoded passwords with environment placeholders before sharing the repository.

The setup script asks for the PostgreSQL administrative role and password. It uses that account only to create roles/databases and does not change the PostgreSQL server configuration.

## 4. PostgreSQL setup and Liquibase migrations

The local application configuration identifies four separate databases:

| Service | Database | Role |
|---|---|---|
| Transaction | `intelligent_rewards` | `rewards_app` |
| Customer | `intelligent_rewards_customer` | `rewards_customer_app` |
| Reward | `intelligent_rewards_reward` | `rewards_reward_app` |
| RAG | `intelligent_rewards_rag_local` | `rewards_rag_app` |

Start PostgreSQL if it is not already running:

```bash
sudo systemctl enable --now postgresql
pg_isready -h localhost -p 5432
```

Run the startup script:

```bash
chmod +x start-local.sh
./start-local.sh
```

The script:
1. Checks PostgreSQL and Docker availability.
2. Creates the four databases and their application roles only when missing.
3. Does not drop, recreate, or clean existing databases.
4. Starts Kafka and Kong.
5. Builds the Java services with Maven.
6. Starts the Spring Boot services with the `local` profile. Spring Boot Liquibase applies each service's `db.changelog-master.xml`.
7. Starts the RAG and Agentic AI FastAPI services.
8. Checks application health endpoints.

**Liquibase owns schema creation.** Do not manually create the service tables. Hibernate is configured with `ddl-auto: validate`, so the service will validate the Liquibase-managed schema at startup.

The Customer, Transaction and Reward services have separate changelog directories and separate databases. In particular, the two `customer` tables in the supplied changelogs are not intended to share a database.

## 5. Services and local endpoints

| Component | URL / address |
|---|---|
| Transaction Service | http://localhost:8080 |
| Customer Service | http://localhost:8081 |
| Reward Service | http://localhost:8082 |
| Kong Proxy | http://localhost:8000 |
| Kong Admin API | http://localhost:8001 |
| RAG Service | http://localhost:8003 |
| Agentic AI | http://localhost:8004 |
| Kafka (host) | `localhost:9092` |
| PostgreSQL | `localhost:5432` |

Kong routes:

- `/api/v1/transactions` → Transaction Service
- `/api/v1/customers` → Customer Service
- `/api/v1/rewards` → Reward Service

Kafka uses `localhost:9092` for host-run Java services and `kafka:29092` for clients inside the Kafka Docker network.

## 6. Verify startup

```bash
curl -fsS http://localhost:8080/actuator/health
curl -fsS http://localhost:8081/actuator/health
curl -fsS http://localhost:8082/actuator/health
curl -fsS http://localhost:8001/status
curl -fsS http://localhost:8003/health
curl -fsS http://localhost:8004/health
```

Check containers:

```bash
docker ps
```

Check logs:

```bash
tail -f logs/transaction-service-local.log
tail -f logs/customer-service-local.log
tail -f logs/reward-service-local.log
tail -f logs/rag-service-local.log
tail -f logs/agentic-ai-local.log
```


## 7. Local testing — unit, integration and end-to-end scenarios

Run these checks after all services are healthy. Use test data only; do not use real cardholder or customer information.

### 7.1 Run automated test suites

Run the Java service tests:

```bash
for service in transaction-service customer-service reward-service; do
  echo "===== $service ====="
  (cd "backend/$service" && mvn test)
done
```

Run the RAG and Agentic AI Python tests using each project's virtual environment:

```bash
(
  cd ai-services/rag-service
  .venv/bin/pytest -v
)

(
  cd ai-services/agentic-ai
  .venv/bin/pytest tests/ src/agentic_ai/tests/ -v
)
```

A passing unit-test suite verifies isolated components. It does not, by itself, prove that PostgreSQL, Kafka, Kong and all services work together.

### 7.2 Check the API contracts before sending test data

Open the service API documentation (if enabled) and use its request schemas to create test records:

- Transaction Service: `http://localhost:8080/swagger-ui/index.html`
- Customer Service: `http://localhost:8081/swagger-ui/index.html`
- Reward Service: `http://localhost:8082/swagger-ui/index.html`
- RAG Service: `http://localhost:8003/docs`
- Agentic AI: `http://localhost:8004/docs`

The request examples below intentionally use only API fields whose contracts are known from the project configuration and client code. For create-customer and create-transaction requests, use Swagger's displayed request schema rather than guessing mandatory fields.

### 7.3 Scenario A — customer creation and retrieval

**Purpose:** Verify the Customer Service, PostgreSQL persistence and customer lookup.

1. In Customer Service Swagger, create a test customer using the documented `CreateCustomerRequest` schema.
2. Copy the returned customer UUID.
3. Retrieve the customer using the corresponding GET-by-ID operation in Swagger.
4. Confirm that the returned UUID and customer details match the created record.
5. Confirm that the customer row exists in `intelligent_rewards_customer`.

Expected result:
- Customer creation succeeds.
- The customer can be retrieved after creation.
- The record persists after restarting the Customer Service.

### 7.4 Scenario B — transaction creation and retrieval

**Purpose:** Verify the Transaction Service and its database migration.

1. In Transaction Service Swagger, create a test transaction using the documented `CreateTransactionRequest` schema.
2. Use a unique transaction reference, a valid test customer ID where required, and test merchant/card data.
3. Copy the returned transaction UUID and transaction reference.
4. Retrieve the transaction by ID using the Swagger GET operation.
5. Retrieve it by reference using:

```bash
REFERENCE='REPLACE_WITH_THE_CREATED_TRANSACTION_REFERENCE'
curl -i "http://localhost:8080/api/v1/transactions/reference/$REFERENCE"
```

Expected result:
- The created transaction is returned.
- Transaction status and reward status are distinct fields.
- The record persists in `intelligent_rewards`.

### 7.5 Scenario C — approved transaction to reward (Kafka end-to-end)

**Purpose:** Verify the event-driven flow from Transaction Service through Kafka to Reward Service.

1. Create a valid test customer if the transaction workflow requires one.
2. Create a transaction that the service accepts as `APPROVED`, following the Swagger request schema and business validations.
3. Record the transaction UUID.
4. Check the transaction's status and reward status.
5. Allow the Kafka consumer/outbox polling cycle to run. The local configurations use an outbox polling interval of 5 seconds.
6. Query Reward Service by transaction UUID:

```bash
TRANSACTION_ID='REPLACE_WITH_TRANSACTION_UUID'
curl -i "http://localhost:8082/api/v1/rewards/transaction/$TRANSACTION_ID"
```

7. Check the transaction again and verify whether its reward status has been updated by the event flow.

Expected result:
- An approved transaction event is published and consumed.
- Reward Service processes the event and creates or returns the corresponding reward record.
- Transaction and reward statuses reflect the actual service responses.

Do not assume that an approved transaction means points have already been credited. Verify the reward record and its status in Reward Service.

If the reward does not appear, inspect the outbox rows and service logs before retrying:

```bash
tail -n 150 logs/transaction-service-local.log
tail -n 150 logs/reward-service-local.log
docker logs --tail 150 intelligent-rewards-kafka-local
```

### 7.6 Scenario D — duplicate transaction / idempotency

**Purpose:** Check that duplicate transaction references are handled safely.

1. Submit a transaction with a unique reference.
2. Submit another create request using the same transaction reference.
3. Check the HTTP response and database state.

Expected result:
- The second request is rejected according to the service's duplicate-transaction handling.
- Only one transaction record exists for that unique reference.
- No duplicate reward should be created for the same transaction.

Use a new reference for each independent test run.

### 7.7 Scenario E — reward lookup by customer

**Purpose:** Verify reward retrieval for a customer.

```bash
CUSTOMER_ID='REPLACE_WITH_CUSTOMER_UUID'
curl -i "http://localhost:8082/api/v1/rewards/customer/$CUSTOMER_ID"
```

Expected result:
- The endpoint returns the reward records associated with that customer.
- An empty list is valid when no reward records exist for the customer.
- Do not interpret an empty result as proof that the customer is ineligible.

### 7.8 Scenario F — missing reward record

**Purpose:** Verify that the platform and Agentic AI report missing reward data without inventing a reason.

1. Choose a real transaction UUID that exists in Transaction Service but has no corresponding reward row.
2. Query Reward Service:

```bash
TRANSACTION_ID='REPLACE_WITH_TRANSACTION_UUID'
curl -i "http://localhost:8082/api/v1/rewards/transaction/$TRANSACTION_ID"
```

3. Ask Agentic AI about the same transaction, as shown in Scenario I.

Expected result:
- Reward Service reports that no matching reward record exists (the exact HTTP response depends on the service contract).
- Agentic AI distinguishes transaction status from reward status.
- It must not invent an eligibility decision, a processing reason, or a future credit date when the available data does not establish those facts.

### 7.9 Scenario G — RAG retrieval

**Purpose:** Verify that the RAG service can retrieve indexed policy content.

First, ensure that the relevant policy document has been ingested using the ingestion endpoint and schema shown in RAG Swagger (`http://localhost:8003/docs`). The exact ingestion route and payload should be taken from the running API documentation.

Then ask a question using the known RAG ask contract:

```bash
curl -sS -X POST "http://localhost:8003/api/v1/rag/ask" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What are the reward points expiry rules?",
    "top_k": 5
  }' | jq
```

Expected result:
- A JSON response containing an answer and source information.
- When relevant indexed content exists, the returned sources should support the answer.
- If no relevant evidence exists, do not treat a generated answer as verified policy.

### 7.10 Scenario H — Agentic AI rewards-policy question

**Purpose:** Verify Supervisor routing to the rewards-policy specialist and RAG integration.

```bash
curl -sS -X POST "http://localhost:8004/api/v1/agents/orchestrate" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What are the reward points expiry rules?"
  }' | jq
```

Expected result:
- The response includes `question`, `intent`, `answer` and `data`.
- The expected intent is `rewards_policy`.
- When policy evidence is found, the response includes source information.
- When no sources are returned, the agent should use its no-evidence response rather than assert an unsupported policy rule.

### 7.11 Scenario I — Agentic AI transaction and reward questions

**Purpose:** Verify LangGraph routing and specialist-agent integration with the Java services.

**Transaction question** — use a transaction reference that exists:

```bash
curl -sS -X POST "http://localhost:8004/api/v1/agents/orchestrate" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Explain transaction REPLACE_WITH_TRANSACTION_REFERENCE"
  }' | jq
```

Expected result:
- The expected intent is `transaction`.
- The answer uses the transaction data returned by Transaction Service.
- Transaction status and reward status are described separately.

**Reward question by transaction UUID** — provide exactly one identifier:

```bash
TRANSACTION_ID='REPLACE_WITH_TRANSACTION_UUID'

curl -sS -X POST "http://localhost:8004/api/v1/agents/orchestrate" \
  -H "Content-Type: application/json" \
  -d "{
    \"question\": \"How many reward points were earned for this transaction?\",
    \"transaction_id\": \"$TRANSACTION_ID\"
  }" | jq
```

Expected result:
- The expected intent is `rewards`.
- The Agentic AI retrieves the reward record from Reward Service.
- If the record is missing, it reports the missing data and does not fabricate points or a reason.

**Reward question without an identifier** — this checks the clarification path:

```bash
curl -sS -X POST "http://localhost:8004/api/v1/agents/orchestrate" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "How many reward points did I earn?"
  }' | jq
```

Expected result:
- The expected intent is `rewards`.
- The response asks for exactly one customer ID or transaction ID.
- No reward lookup should be attempted without the required identifier.

**Reward question with both identifiers** — this should also request clarification:

```bash
CUSTOMER_ID='REPLACE_WITH_CUSTOMER_UUID'
TRANSACTION_ID='REPLACE_WITH_TRANSACTION_UUID'

curl -sS -X POST "http://localhost:8004/api/v1/agents/orchestrate" \
  -H "Content-Type: application/json" \
  -d "{
    \"question\": \"How many reward points did I earn?\",
    \"customer_id\": \"$CUSTOMER_ID\",
    \"transaction_id\": \"$TRANSACTION_ID\"
  }" | jq
```

Expected result:
- The response asks for exactly one identifier.
- The supervisor does not proceed to the reward lookup.

### 7.12 Scenario J — Kong gateway routing and rate limiting

**Purpose:** Verify that requests can pass through Kong to each Spring Boot service.

Use the same GET routes that were verified directly against each service:

```bash
curl -i "http://localhost:8000/api/v1/transactions/REPLACE_WITH_TRANSACTION_UUID"
curl -i "http://localhost:8000/api/v1/customers/REPLACE_WITH_CUSTOMER_UUID"
curl -i "http://localhost:8000/api/v1/rewards/transaction/REPLACE_WITH_TRANSACTION_UUID"
```

Expected result:
- Kong forwards each request to the configured backend service.
- The response should match the direct backend response for the same resource.
- The configured rate-limiting plugin is set to 100 requests per minute per IP for each service. If testing rate limits, use a controlled test and avoid impacting other developers.

If direct service calls work but Kong calls fail, inspect Kong's logs and confirm its `host.docker.internal` mapping on Linux.

### 7.13 Scenario K — restart and persistence

**Purpose:** Verify database and Kafka persistence across application restarts.

1. Create a customer and transaction and confirm the records can be retrieved.
2. Stop the Java and Python application processes and stop Kafka/Kong containers without removing volumes.
3. Start the platform again.
4. Retrieve the same customer, transaction and reward records.

Expected result:
- PostgreSQL records remain available.
- Kafka's configured Docker volume remains present.
- Liquibase does not reapply already executed changesets.
- Services become healthy after restart.

Do not use `docker compose down -v` for this test.

### 7.14 End-to-end test execution checklist

Use this checklist to record the result on each developer machine:

- [ ] PostgreSQL is accepting connections.
- [ ] Kafka container is healthy and reachable.
- [ ] Kong Admin API is responding.
- [ ] All three Java service test suites pass.
- [ ] RAG Python test suite passes.
- [ ] Agentic AI Python test suite passes.
- [ ] Customer create and retrieve scenario passes.
- [ ] Transaction create and retrieve scenario passes.
- [ ] Approved transaction event reaches Reward Service.
- [ ] Duplicate transaction is handled safely.
- [ ] Reward lookup by customer works.
- [ ] Missing reward scenario returns a grounded response.
- [ ] RAG answer includes sources when relevant content is indexed.
- [ ] Agentic AI routes transaction, reward and policy questions correctly.
- [ ] Missing/both reward identifiers trigger clarification.
- [ ] Kong routes requests to the three Java services.
- [ ] Records remain available after restart.

Record failures with the scenario name, request, response status/body (with personal data and secrets removed), relevant service log excerpt and timestamp.

## 8. Stop local application processes

The startup script runs application processes in the background and writes logs under `logs/`. Stop the Java and Python processes using their listening ports:

```bash
for port in 8080 8081 8082 8003 8004; do
  pid="$(lsof -tiTCP:"$port" -sTCP:LISTEN 2>/dev/null || true)"
  if [ -n "$pid" ]; then
    kill $pid
  fi
done
```

Stop Kafka and Kong without deleting their volumes:

```bash
docker compose -f messaging/kafka/docker-compose.yml stop
docker compose -f api-gateway/kong/docker-compose.yml stop
```

Do not use `docker compose down -v` unless you intentionally want to remove persistent Docker volumes.

## 8. Stop local application processes

### PostgreSQL connection failure

```bash
sudo systemctl status postgresql
pg_isready -h localhost -p 5432
```

Check that PostgreSQL listens on port 5432 and that the supplied admin account can connect locally.

### Liquibase or Hibernate validation failure

Inspect the relevant Java service log. Confirm its JDBC URL, role, password and changelog path. Do not work around a mismatch by setting `ddl-auto: update`; Liquibase is the schema owner.

### Kafka not ready

```bash
docker logs intelligent-rewards-kafka-local
docker exec intelligent-rewards-kafka-local /opt/kafka/bin/kafka-broker-api-versions.sh --bootstrap-server localhost:9092
```

### Kong cannot reach a backend

The supplied Kong declarative configuration uses `host.docker.internal` to reach host-run Spring Boot services. On Linux, if Kong cannot resolve/reach that host, add the following to the Kong service in `api-gateway/kong/docker-compose.yml`:

```yaml
extra_hosts:
  - "host.docker.internal:host-gateway"
```

Then recreate only the Kong container:

```bash
docker compose -f api-gateway/kong/docker-compose.yml up -d
```

### Python service does not start

Confirm the relevant `.venv` exists and dependencies are installed. Use each service's own `pyproject.toml` and its documented dependency manager to create the environment. The startup script deliberately stops with an actionable error if Uvicorn or `.env` is missing.

## 9. Safety notes

- Never commit `.env` files, API keys, database passwords, or local logs.
- Do not run destructive database reset commands against a developer's existing PostgreSQL instance.
- Do not delete Kafka volumes as part of normal startup or shutdown.
- The startup script creates missing databases and roles but does not reset existing schemas.
- Liquibase changesets are applied by each Spring Boot service on startup.
