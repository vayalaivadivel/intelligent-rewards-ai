# 03 - Kafka Setup

## 1. Local Kafka configuration

Kafka container:

intelligent-rewards-kafka-local

Image:

apache/kafka:4.1.1

External bootstrap address:

localhost:9092

Internal container listener:

localhost:29092 (as configured in the container)

## 2. Start Kafka

If the container already exists:

```bash
docker start intelligent-rewards-kafka-local
```

Verify:

```bash
docker ps --filter name=intelligent-rewards-kafka-local
```

Check logs:

```bash
docker logs --tail 100 intelligent-rewards-kafka-local
```

## 3. Verify Kafka topics

```bash
docker exec intelligent-rewards-kafka-local \
  /opt/kafka/bin/kafka-topics.sh \
  --bootstrap-server localhost:9092 \
  --list
```

Topics used by the platform:

| Topic | Producer | Consumer |
|---|---|---|
| customer.status.changed.v1-local | Customer Service | Transaction Service |
| transaction.approved.v1-local | Transaction Service | Reward Service |
| reward.calculated.v1-local | Reward Service | Transaction Service |

Verify each topic:

```bash
docker exec intelligent-rewards-kafka-local \
  /opt/kafka/bin/kafka-topics.sh \
  --bootstrap-server localhost:9092 \
  --describe \
  --topic customer.status.changed.v1-local
```

```bash
docker exec intelligent-rewards-kafka-local \
  /opt/kafka/bin/kafka-topics.sh \
  --bootstrap-server localhost:9092 \
  --describe \
  --topic transaction.approved.v1-local
```

```bash
docker exec intelligent-rewards-kafka-local \
  /opt/kafka/bin/kafka-topics.sh \
  --bootstrap-server localhost:9092 \
  --describe \
  --topic reward.calculated.v1-local
```

If a topic is missing, create it using the project's configured
partition and replication settings.

## 4. Consume customer status events

```bash
docker exec -it intelligent-rewards-kafka-local \
  /opt/kafka/bin/kafka-console-consumer.sh \
  --bootstrap-server localhost:9092 \
  --topic customer.status.changed.v1-local \
  --from-beginning \
  --timeout-ms 10000
```

## 5. Consume transaction approved events

```bash
docker exec -it intelligent-rewards-kafka-local \
  /opt/kafka/bin/kafka-console-consumer.sh \
  --bootstrap-server localhost:9092 \
  --topic transaction.approved.v1-local \
  --from-beginning \
  --timeout-ms 10000
```

## 6. Consume reward calculated events

```bash
docker exec -it intelligent-rewards-kafka-local \
  /opt/kafka/bin/kafka-console-consumer.sh \
  --bootstrap-server localhost:9092 \
  --topic reward.calculated.v1-local \
  --from-beginning \
  --timeout-ms 10000
```

The console consumer timeout can occur after the requested timeout period.
It does not by itself indicate a Kafka publishing failure.

## 7. Event flow

Customer Service:
CustomerStatusChanged
    |
    v
customer.status.changed.v1-local
    |
    v
Transaction Service

Transaction Service:
TransactionApproved
    |
    v
transaction.approved.v1-local
    |
    v
Reward Service

Reward Service:
RewardCalculated
    |
    v
reward.calculated.v1-local
    |
    v
Transaction Service

## 8. Outbox pattern

Each service persists its business operation and outbox event in its
database transaction.

The publisher subsequently sends pending events to Kafka.

Verify publication using the respective outbox tables.
