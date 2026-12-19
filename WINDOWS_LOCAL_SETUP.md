# Intelligent Rewards AI — Windows Local Setup Guide

This guide explains how to prepare a Windows 10/11 development machine and run the Intelligent Rewards AI project locally using **PowerShell**, Java/Spring Boot, PostgreSQL, Docker Desktop, Kafka, Kong, Python, RAG and Agentic AI.

> **Important:** The existing `start-local.sh` is a Bash script for Linux/macOS-style environments. Do not run it directly in PowerShell. This guide uses Windows commands and starts each component separately. It does not drop databases, delete Docker volumes, or reset existing data.

## 1. Windows prerequisites

Recommended baseline:

- Windows 10/11 64-bit
- Git for Windows
- OpenJDK 21
- Maven 3.9+
- Docker Desktop with the WSL 2 backend
- PostgreSQL 16
- Python 3.12
- PowerShell 7 (recommended; Windows PowerShell 5.1 can also work for most commands)

Open **PowerShell** and check:

```powershell
java -version
mvn -version
git --version
docker --version
docker compose version
psql --version
py -3.12 --version
```

If a command is not found, install the corresponding prerequisite and reopen PowerShell.

### 1.1 Install Java 21

Install a Windows x64 JDK 21 distribution (for example, Eclipse Temurin 21 or Microsoft Build of OpenJDK 21).

Set `JAVA_HOME` to the JDK installation directory. Example (adjust to the actual installation path):

```powershell
[Environment]::SetEnvironmentVariable(
  "JAVA_HOME",
  "C:\Program Files\Eclipse Adoptium\jdk-21.0.x",
  "User"
)
```

Add the JDK `bin` directory to your user PATH if the installer did not do so:

```powershell
$javaBin = "$env:JAVA_HOME\bin"
$userPath = [Environment]::GetEnvironmentVariable("Path", "User")
if ($userPath -notlike "*$javaBin*") {
  [Environment]::SetEnvironmentVariable("Path", "$userPath;$javaBin", "User")
}
```

Close and reopen PowerShell, then verify:

```powershell
java -version
javac -version
```

### 1.2 Install Maven

Install Apache Maven 3.9 or later and configure `MAVEN_HOME` / PATH according to the installation instructions. Verify:

```powershell
mvn -version
```

### 1.3 Install Docker Desktop

1. Install Docker Desktop for Windows.
2. Enable the **Use the WSL 2 based engine** option.
3. Start Docker Desktop and wait until it reports that the engine is running.
4. In Docker Desktop settings, ensure WSL 2 integration is enabled if you also use a WSL distribution.

Verify:

```powershell
docker version
docker compose version
docker run --rm hello-world
```

Docker Desktop must remain running while Kafka and Kong are in use.

### 1.4 Install PostgreSQL 16

Install PostgreSQL 16 for Windows and remember the password assigned to the PostgreSQL administrative account (normally `postgres`).

Make sure the PostgreSQL service is running. You can check Windows Services (`services.msc`) or use:

```powershell
Get-Service *postgres*
```

If the service is stopped, start the matching PostgreSQL service from an elevated PowerShell window. The service name varies by installation, so inspect the result of `Get-Service *postgres*` first.

Add PostgreSQL's `bin` directory to PATH if necessary. A common location is:

```text
C:\Program Files\PostgreSQL\16\bin
```

Verify:

```powershell
psql --version
pg_isready -h localhost -p 5432
```

### 1.5 Install Python 3.12

Install Python 3.12 x64 from python.org and select **Add Python to PATH** during installation.

Verify:

```powershell
py -3.12 --version
py -3.12 -m pip --version
```

## 2. Clone the repository

Open PowerShell and move to the directory where you keep development projects:

```powershell
Set-Location "$HOME\source"
git clone <YOUR_REPOSITORY_URL> intelligent-rewards-ai
Set-Location .\intelligent-rewards-ai
```

Replace `<YOUR_REPOSITORY_URL>` with the actual repository URL. All commands below assume the current directory is the repository root.

## 3. Configure environment files and secrets

Create the local environment files from the templates:

```powershell
Copy-Item .\ai-services\rag-service\.env.example .\ai-services\rag-service\.env
Copy-Item .\ai-services\agentic-ai\.env.example .\ai-services\agentic-ai\.env
```

Edit the files with VS Code or Notepad:

```powershell
code .\ai-services\rag-service\.env
code .\ai-services\agentic-ai\.env
```

If `code` is not available, use:

```powershell
notepad .\ai-services\rag-service\.env
notepad .\ai-services\agentic-ai\.env
```

Set the RAG values, including your own OpenAI API key and the password configured for the RAG PostgreSQL role:

```dotenv
RAG_DATABASE_URL=postgresql+psycopg://rewards_rag_app:YOUR_LOCAL_PASSWORD@localhost:5432/intelligent_rewards_rag_local
RAG_OPENAI_API_KEY=YOUR_OPENAI_API_KEY
RAG_EMBEDDING_MODEL=text-embedding-3-small
RAG_EMBEDDING_DIMENSIONS=1536
```

Set the Agentic AI values:

```dotenv
REWARDS_AGENT_OPENAI_API_KEY=YOUR_OPENAI_API_KEY
REWARDS_AGENT_RAG_SERVICE_URL=http://localhost:8003
REWARDS_AGENT_LLM_MODEL=gpt-4.1-mini
```

Keep the other values from the supplied `.env.example` templates unless your project configuration requires a change.

**Security:** Do not commit `.env` files or real API keys. Commit `.env.example` templates only. Check that `.env` is covered by `.gitignore`.

## 4. PostgreSQL databases and application roles

The local application configuration identifies these databases and roles:

| Component | Database | Application role |
|---|---|---|
| Transaction Service | `intelligent_rewards` | `rewards_app` |
| Customer Service | `intelligent_rewards_customer` | `rewards_customer_app` |
| Reward Service | `intelligent_rewards_reward` | `rewards_reward_app` |
| RAG Service | `intelligent_rewards_rag_local` | `rewards_rag_app` |

### 4.1 Connect as PostgreSQL administrator

Use the `psql` executable installed with PostgreSQL. It may prompt for the `postgres` account password:

```powershell
psql -h localhost -p 5432 -U postgres
```

At the `postgres=#` prompt, create only roles and databases that do not already exist. PostgreSQL does not support `CREATE ROLE IF NOT EXISTS` or `CREATE DATABASE IF NOT EXISTS`, so first inspect the existing objects:

```sql
\du
\l
```

For each missing role, run (replace the placeholder with a strong local development password):

```sql
CREATE ROLE rewards_app LOGIN PASSWORD 'YOUR_LOCAL_PASSWORD';
CREATE ROLE rewards_customer_app LOGIN PASSWORD 'YOUR_LOCAL_PASSWORD';
CREATE ROLE rewards_reward_app LOGIN PASSWORD 'YOUR_LOCAL_PASSWORD';
CREATE ROLE rewards_rag_app LOGIN PASSWORD 'YOUR_LOCAL_PASSWORD';
```

Only execute the statements for roles that are not already listed by `\du`.

For each missing database, run:

```sql
CREATE DATABASE intelligent_rewards OWNER rewards_app;
CREATE DATABASE intelligent_rewards_customer OWNER rewards_customer_app;
CREATE DATABASE intelligent_rewards_reward OWNER rewards_reward_app;
CREATE DATABASE intelligent_rewards_rag_local OWNER rewards_rag_app;
```

Only execute the statements for databases that are not already listed by `\l`. Do not drop or recreate existing databases.

Exit `psql`:

```sql
\q
```

> If the Java `application-local.yml` files still contain the local password `vadivel`, either use that password for the three Java roles or update the password entries in all three YAML files to match the passwords you created. The Reward service's local YAML was previously noted to have a fixed URL/username, so verify its current configuration before changing credentials. Configure the RAG URL in `.env` with the exact RAG role password.

### 4.2 Verify database connectivity

```powershell
pg_isready -h localhost -p 5432
psql -h localhost -p 5432 -U postgres -d postgres -c "\l"
```

Liquibase owns Java service schema creation. Do not manually create the service tables. When each Spring Boot service starts, Liquibase applies its own changelog. Hibernate is configured to validate the schema.

## 5. Start Kafka and Kong with Docker Compose

The project has Compose files at:

- `messaging/kafka/docker-compose.yml`
- `api-gateway/kong/docker-compose.yml`

From the repository root, start Kafka:

```powershell
docker compose -f .\messaging\kafka\docker-compose.yml up -d
docker compose -f .\messaging\kafka\docker-compose.yml ps
```

Start Kong:

```powershell
docker compose -f .\api-gateway\kong\docker-compose.yml up -d
docker compose -f .\api-gateway\kong\docker-compose.yml ps
```

Check running containers:

```powershell
docker ps
```

Expected host endpoints:

- Kafka: `localhost:9092`
- Kong Proxy: `http://localhost:8000`
- Kong Admin API: `http://localhost:8001`

Host-run Java services should use `localhost:9092`. Clients running inside the Kafka Docker network should use `kafka:29092`, as configured by the project.

## 6. Prepare Python virtual environments

Run the following from the repository root. These commands create project-local virtual environments and install the dependencies declared by each project's `pyproject.toml`.

### 6.1 RAG service

```powershell
Set-Location .\ai-services\rag-service
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e .
Set-Location ..\..
```

### 6.2 Agentic AI service

```powershell
Set-Location .\ai-services\agentic-ai
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e .
Set-Location ..\..
```

If a project does not support editable installation, use the dependency-install command documented in that project's `pyproject.toml` or README rather than changing dependency versions arbitrarily.

## 7. Build and start the Java services

Open a separate PowerShell terminal for each service, or start them one at a time in separate terminals. Run Maven from each service directory.

### 7.1 Build and test

From the repository root:

```powershell
Push-Location .\backend\transaction-service
mvn clean verify
Pop-Location

Push-Location .\backend\customer-service
mvn clean verify
Pop-Location

Push-Location .\backend\reward-service
mvn clean verify
Pop-Location
```

If you only want to run tests without packaging verification, use `mvn test` in each service directory.

### 7.2 Start Transaction Service

```powershell
Set-Location .\backend\transaction-service
mvn spring-boot:run "-Dspring-boot.run.profiles=local"
```

### 7.3 Start Customer Service

In a new PowerShell terminal from the repository root:

```powershell
Set-Location .\backend\customer-service
mvn spring-boot:run "-Dspring-boot.run.profiles=local"
```

### 7.4 Start Reward Service

In another PowerShell terminal from the repository root:

```powershell
Set-Location .\backend\reward-service
mvn spring-boot:run "-Dspring-boot.run.profiles=local"
```

Keep each terminal open while its service is running. If the project uses a different Maven profile name, confirm the profile in the service's configuration and use that exact name.

## 8. Start the Python services

Start each Python service in its own PowerShell terminal from the repository root.

### 8.1 RAG service

```powershell
Set-Location .\ai-services\rag-service
.\.venv\Scripts\python.exe -m uvicorn rag_service.main:app --host 0.0.0.0 --port 8003
```

### 8.2 Agentic AI service

```powershell
Set-Location .\ai-services\agentic-ai
.\.venv\Scripts\python.exe -m uvicorn agentic_ai.main:app --host 0.0.0.0 --port 8004
```

> Confirm the actual ASGI import paths in each project's README or source entry point before running these commands. If the module path differs in the current checkout, use the import path defined by that project. The `.env` files must be loaded by the application configuration; if the application does not load them automatically, follow the project's documented environment-loading method.

## 9. Local service endpoints

| Component | URL / address |
|---|---|
| Transaction Service | `http://localhost:8080` |
| Customer Service | `http://localhost:8081` |
| Reward Service | `http://localhost:8082` |
| Kong Proxy | `http://localhost:8000` |
| Kong Admin API | `http://localhost:8001` |
| RAG Service | `http://localhost:8003` |
| Agentic AI | `http://localhost:8004` |
| Kafka (host) | `localhost:9092` |
| PostgreSQL | `localhost:5432` |

Kong routes:

- `/api/v1/transactions` → Transaction Service
- `/api/v1/customers` → Customer Service
- `/api/v1/rewards` → Reward Service

## 10. Verify startup

Run these in PowerShell:

```powershell
Invoke-RestMethod http://localhost:8080/actuator/health
Invoke-RestMethod http://localhost:8081/actuator/health
Invoke-RestMethod http://localhost:8082/actuator/health
Invoke-RestMethod http://localhost:8001/status
Invoke-RestMethod http://localhost:8003/health
Invoke-RestMethod http://localhost:8004/health
```

If a service uses a different health path, check its Spring Boot Actuator or FastAPI configuration and use the configured path.

Check listening ports:

```powershell
Get-NetTCPConnection -State Listen |
  Where-Object { $_.LocalPort -in 5432, 8000, 8001, 8003, 8004, 8080, 8081, 8082, 9092 } |
  Sort-Object LocalPort |
  Format-Table LocalAddress, LocalPort, OwningProcess
```

Check Docker containers:

```powershell
docker ps
```

## 11. Local testing — unit, integration and end-to-end scenarios

Use test data only. Do not use real cardholder or customer information.

### 11.1 Java tests

```powershell
Push-Location .\backend\transaction-service
mvn test
Pop-Location

Push-Location .\backend\customer-service
mvn test
Pop-Location

Push-Location .\backend\reward-service
mvn test
Pop-Location
```

### 11.2 Python tests

```powershell
Push-Location .\ai-services\rag-service
.\.venv\Scripts\python.exe -m pytest -v
Pop-Location

Push-Location .\ai-services\agentic-ai
.\.venv\Scripts\python.exe -m pytest tests\ src\agentic_ai\tests\ -v
Pop-Location
```

### 11.3 API documentation

Open the API documentation in a browser, if enabled:

- Transaction: `http://localhost:8080/swagger-ui/index.html`
- Customer: `http://localhost:8081/swagger-ui/index.html`
- Reward: `http://localhost:8082/swagger-ui/index.html`
- RAG: `http://localhost:8003/docs`
- Agentic AI: `http://localhost:8004/docs`

Use the request schemas shown by Swagger/OpenAPI for create-customer, create-transaction and document-ingestion operations. Do not assume request fields that are not shown by the running API.

### 11.4 Suggested end-to-end scenarios

| Scenario | Action | Expected validation |
|---|---|---|
| Customer create/retrieve | Create a test customer, then retrieve it by ID | Returned customer matches persisted record |
| Transaction create/retrieve | Create a test transaction, then retrieve it by reference | Transaction is persisted and retrievable |
| Approved transaction event | Submit an approved transaction and allow the outbox poller to run | Kafka event is consumed and reward processing is triggered |
| Reward lookup by transaction | Call `GET /api/v1/rewards/transaction/{transaction_id}` | Reward result is returned when one exists |
| Reward lookup by customer | Call `GET /api/v1/rewards/customer/{customer_id}` | Customer reward records are returned |
| Duplicate transaction | Submit the same idempotency/reference input according to the API contract | Duplicate handling follows the service's idempotency rules |
| RAG Q&A | Call `POST http://localhost:8003/api/v1/rag/ask` with `{"question":"...","top_k":5}` | Answer includes retrieved evidence when matching documents exist |
| Rewards policy question | Call `POST http://localhost:8004/api/v1/agents/orchestrate` | Agent routes to policy/RAG and does not invent unsupported policy facts |
| Missing reward record | Ask the agent about a transaction with no reward record | Agent reports missing data rather than inventing a reason or credit date |
| Kong routing | Call the same service endpoints through `http://localhost:8000` | Kong forwards requests to the correct upstream service |

Known Agentic AI orchestration request fields:

```json
{
  "question": "What is the reward status for this transaction?",
  "transaction_id": "00000000-0000-0000-0000-000000000000"
}
```

Use a real UUID returned by your local API instead of the placeholder. The endpoint is:

```text
POST http://localhost:8004/api/v1/agents/orchestrate
```

The RAG ask endpoint is:

```text
POST http://localhost:8003/api/v1/rag/ask
```

Example request:

```json
{
  "question": "What are the reward eligibility rules?",
  "top_k": 5
}
```

Document ingestion route and payload should be taken from the running RAG OpenAPI page (`http://localhost:8003/docs`), because they may vary with the current implementation.

## 12. Stop local services safely

Stop each Spring Boot and Python service with **Ctrl+C** in its own terminal.

Stop Kafka and Kong containers from the repository root:

```powershell
docker compose -f .\messaging\kafka\docker-compose.yml stop
docker compose -f .\api-gateway\kong\docker-compose.yml stop
```

`stop` does not remove containers or volumes. To start them again:

```powershell
docker compose -f .\messaging\kafka\docker-compose.yml start
docker compose -f .\api-gateway\kong\docker-compose.yml start
```

Do not use `docker compose down -v` unless you intentionally want to remove volumes and understand the data-loss consequences.

## 13. Common Windows troubleshooting

### Port is already in use

Find the process listening on a port:

```powershell
Get-NetTCPConnection -LocalPort 8080 -State Listen |
  Select-Object LocalAddress, LocalPort, OwningProcess

Get-Process -Id <PROCESS_ID>
```

Replace `<PROCESS_ID>` with the returned process ID. Stop only a process you have positively identified and intend to stop.

### Docker daemon is unavailable

- Start Docker Desktop.
- Wait until the engine is running.
- Verify with `docker info`.
- Retry the Compose command.

### PostgreSQL connection refused

```powershell
Get-Service *postgres*
pg_isready -h localhost -p 5432
```

Confirm the PostgreSQL Windows service is running and listening on port 5432. Check `application-local.yml` and `.env` database URLs and credentials.

### Maven cannot resolve dependencies

```powershell
mvn -version
mvn -U test
```

If the project uses a private Maven repository or AWS CodeArtifact, configure the required credentials and `settings.xml` as documented by your organization. Do not publish repository tokens in the project.

### Python package installation fails

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip check
```

Check that Python 3.12 is being used and review the package error before changing dependency versions.

### Windows path or script issues

- Run commands from the repository root unless a section explicitly changes directory.
- Use PowerShell syntax, not Bash commands such as `source`, `export`, `chmod`, or `./script.sh`.
- Use `.\.venv\Scripts\python.exe` to invoke the project's virtual environment directly.
- If a project script is Bash-only, run it inside WSL 2 instead of PowerShell.

## 14. Important notes for sharing the project

1. Commit `.env.example` files, not `.env`.
2. Remove hardcoded local passwords from configuration before publishing the repository.
3. Document any private Maven repository requirements without including credentials.
4. Keep database names, service ports, Kafka topic names and environment suffixes consistent with the project configuration.
5. Validate this guide on a clean Windows machine or Windows VM before describing it as fully tested.
6. The Linux `start-local.sh` is not a Windows startup script. A dedicated PowerShell startup script can be added after the Windows environment and exact project commands are validated.
