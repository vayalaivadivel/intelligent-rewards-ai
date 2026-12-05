# Intelligent Rewards AI - Local Execution Guide

## Purpose
This directory documents how to start, execute, verify and stop the
Intelligent Rewards AI platform in a local Ubuntu development environment.

## Execution documents

| Document | Description |
|---|---|
| 01-local-environment-setup.md | Prerequisites and Java 21 |
| 02-database-setup.md | PostgreSQL databases and verification |
| 03-kafka-setup.md | Kafka startup, topics and consumers |
| 04-backend-services-startup.md | Transaction, Customer and Reward services |
| 05-api-gateway-startup.md | Kong API Gateway |
| 06-customer-transaction-reward-e2e.md | Complete integration test |
| 07-shutdown-procedure.md | Safe shutdown |

## Local environment

- Java: 21
- Spring Boot: 4.2.0
- PostgreSQL: 16
- Kafka: 4.1.1
- Kong: 3.9
- Operating system: Ubuntu
- AWS region planned: ap-south-2

## Local service endpoints

| Component | Port |
|---|---:|
| Kong API Gateway | 8000 |
| Transaction Service | 8080 |
| Customer Service | 8081 |
| Reward Service | 8082 |
| PostgreSQL | 5432 |
| Kafka external listener | 9092 |

## Local naming convention

All environment-specific containers and AWS resources must use one of
the following suffixes:

- -local
- -dev
- -stage
- -prod

Local development uses -local.

## Execution order

1. Verify Java and PostgreSQL.
2. Start Kafka.
3. Start Transaction Service.
4. Start Reward Service.
5. Start Customer Service.
6. Start Kong.
7. Execute the end-to-end integration test.
8. Verify database records and Kafka outbox events.
9. Stop services safely.

See the individual documents for commands and verification queries.

## Important

Never commit database passwords, API keys or other secrets.
Use environment variables for local credentials.
