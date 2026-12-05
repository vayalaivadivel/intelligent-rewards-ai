# 04 - Backend Services Startup

## 1. Startup prerequisites

- Java 21
- PostgreSQL running on port 5432
- Kafka running on port 9092
- Required databases available
- Maven settings configured

Open a separate terminal for each Spring Boot service.

## 2. Transaction Service

Repository directory:

backend/transaction-service

Start:

```bash
cd ~/DevOps/github-repos/intelligent-rewards-ai/backend/transaction-service

export JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64
export PATH=$JAVA_HOME/bin:$PATH

mvn -s ~/.m2/settings-intelligent-rewards.xml \
  spring-boot:run \
  -Dspring-boot.run.profiles=local
```

Health check:

```bash
curl -s http://localhost:8080/actuator/health
```

## 3. Reward Service

Repository directory:

backend/reward-service

Start in a separate terminal:

```bash
cd ~/DevOps/github-repos/intelligent-rewards-ai/backend/reward-service

export JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64
export PATH=$JAVA_HOME/bin:$PATH

mvn -s ~/.m2/settings-intelligent-rewards.xml \
  spring-boot:run \
  -Dspring-boot.run.profiles=local
```

Health check:

```bash
curl -s http://localhost:8082/actuator/health
```

Reward Service database:

- Database: intelligent_rewards_reward
- Username: rewards_reward_app

## 4. Customer Service

Repository directory:

backend/customer-service

Set local environment variables:

```bash
export JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64
export PATH=$JAVA_HOME/bin:$PATH

export CUSTOMER_DB_PASSWORD='YOUR_ACTUAL_DATABASE_PASSWORD'
export KAFKA_BOOTSTRAP_SERVERS=localhost:9092
```

Start in a separate terminal:

```bash
cd ~/DevOps/github-repos/intelligent-rewards-ai/backend/customer-service

mvn -s ~/.m2/settings-intelligent-rewards.xml \
  spring-boot:run \
  -Dspring-boot.run.profiles=local
```

Health check:

```bash
curl -s http://localhost:8081/actuator/health
```

Swagger UI:

http://localhost:8081/swagger-ui/index.html

## 5. Verify all backend services

```bash
curl -i http://localhost:8080/actuator/health
curl -i http://localhost:8081/actuator/health
curl -i http://localhost:8082/actuator/health
```

Expected health status:

UP

## 6. Important

Use separate terminals for the services so that logs can be monitored
independently.

Do not close a service terminal until testing is complete.
