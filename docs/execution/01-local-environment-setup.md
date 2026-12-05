# 01 - Local Environment Setup

## 1. Prerequisites

Required local tools:

- Ubuntu Linux
- Java 21
- Maven
- Docker
- PostgreSQL client
- Git
- curl

## 2. Repository location

```bash
cd ~/DevOps/github-repos/intelligent-rewards-ai
```

## 3. Configure Java 21

```bash
export JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64
export PATH=$JAVA_HOME/bin:$PATH
```

Verify:

```bash
java -version
mvn -version
```

Expected Java version: 21.

## 4. Verify Docker

```bash
docker --version
docker ps
```

## 5. Verify PostgreSQL

```bash
psql --version
pg_isready -h localhost -p 5432
```

Expected PostgreSQL port: 5432.

## 6. Maven configuration

Use the project-specific Maven settings file:

```bash
~/.m2/settings-intelligent-rewards.xml
```

Do not overwrite the company-wide Maven settings file:

```bash
~/.m2/settings.xml
```

## 7. Environment variables

Customer Service uses environment variables for database credentials.

Example:

```bash
export CUSTOMER_DB_PASSWORD='YOUR_ACTUAL_DATABASE_PASSWORD'
export KAFKA_BOOTSTRAP_SERVERS=localhost:9092
```

Set the actual password locally. Never put it in Git.

## 8. Repository structure

Main components:

- backend/transaction-service
- backend/customer-service
- backend/reward-service
- api-gateway/kong
- database
- messaging
- infrastructure
- frontend
- ai-services
- knowledge-base
- docs

## 9. Local environment verification

```bash
java -version
mvn -version
docker ps
pg_isready -h localhost -p 5432
```

Proceed only after the prerequisites are available.
