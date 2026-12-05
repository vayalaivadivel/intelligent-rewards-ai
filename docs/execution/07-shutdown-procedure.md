# 07 - Local Environment Shutdown

## 1. Objective

Stop local Intelligent Rewards AI services safely without disturbing
unrelated Docker containers or the PostgreSQL installation.

## 2. Stop Spring Boot services

In each terminal running a Spring Boot application, press:

Ctrl + C

Stop in this order:

1. Customer Service - port 8081
2. Reward Service - port 8082
3. Transaction Service - port 8080

## 3. Stop Kong

```bash
docker stop intelligent-rewards-kong-local
```

## 4. Stop Kafka

```bash
docker stop intelligent-rewards-kafka-local
```

## 5. Verify stopped containers

```bash
docker ps
```

The Intelligent Rewards AI Kong and Kafka containers should no longer
appear as running containers.

## 6. Verify service ports

```bash
ss -lntp | grep -E ':8000|:8080|:8081|:8082|:9092'
```

No Intelligent Rewards AI service should be listening on these ports.

## 7. PostgreSQL

PostgreSQL is running as a separate local system service.

Do not stop PostgreSQL as part of the normal application shutdown.

Databases remain available for the next execution.

## 8. Protect unrelated containers

Do not stop or remove unrelated containers such as:

- sl_mysql_master
- sl_mysql_slave
- rabbitmq0
- rabbitmq1
- rabbitmq2

## 9. Next startup

To resume local execution:

```bash
docker start intelligent-rewards-kafka-local
docker start intelligent-rewards-kong-local
```

Then start the three Spring Boot services using:

04-backend-services-startup.md

Verify service health before executing APIs.
