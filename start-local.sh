#!/usr/bin/env bash

set -Eeuo pipefail

ROOT="$HOME/DevOps/github-repos/intelligent-rewards-ai"
LOG_DIR="$ROOT/logs"

KAFKA_CONTAINER="intelligent-rewards-kafka-local"
KONG_CONTAINER="intelligent-rewards-kong-local"

KAFKA_COMPOSE="$ROOT/messaging/kafka/docker-compose.yml"
KONG_COMPOSE="$ROOT/api-gateway/kong/docker-compose.yml"

export JAVA_HOME="/usr/lib/jvm/java-21-openjdk-amd64"
export PATH="$JAVA_HOME/bin:$PATH"

mkdir -p "$LOG_DIR"

echo "=================================================="
echo " INTELLIGENT REWARDS AI - LOCAL STARTUP"
echo "=================================================="

if [[ ! -d "$ROOT" ]]; then
    echo "ERROR: Project directory not found: $ROOT"
    exit 1
fi

cd "$ROOT"

# --------------------------------------------------
# Helper: Check whether a TCP port is listening
# --------------------------------------------------
port_is_open() {
    local port="$1"
    ss -lntH 2>/dev/null | awk '{print $4}' |
        grep -Eq "[:.]${port}$"
}

# --------------------------------------------------
# Helper: Start or skip Docker container
# --------------------------------------------------
start_container() {
    local name="$1"
    local compose_file="$2"

    echo ""
    echo "========== $name =========="

    if docker inspect "$name" >/dev/null 2>&1; then
        local running
        running=$(docker inspect -f '{{.State.Running}}' "$name")

        if [[ "$running" == "true" ]]; then
            echo "Already running. Skipping."
        else
            echo "Container exists but is stopped. Starting it..."
            docker start "$name"
        fi
    else
        echo "Container not found. Starting with Docker Compose..."

        if [[ ! -f "$compose_file" ]]; then
            echo "ERROR: Compose file not found: $compose_file"
            return 1
        fi

        docker compose -f "$compose_file" up -d
    fi
}

# --------------------------------------------------
# Helper: Wait for an HTTP endpoint
# --------------------------------------------------
wait_for_url() {
    local name="$1"
    local url="$2"
    local attempts="${3:-30}"

    echo "Waiting for $name..."

    for ((i=1; i<=attempts; i++)); do
        if curl -fsS --max-time 3 "$url" >/dev/null 2>&1; then
            echo "$name is responding."
            return 0
        fi
        sleep 2
    done

    echo "WARNING: $name did not respond at $url"
    return 1
}

# --------------------------------------------------
# Helper: Start Java application if port is free
# --------------------------------------------------
start_java_service() {
    local name="$1"
    local port="$2"
    local service_dir="$3"
    local jar="$4"

    echo ""
    echo "========== $name =========="

    if port_is_open "$port"; then
        echo "Port $port is already listening. Skipping restart."
        return 0
    fi

    if [[ ! -f "$ROOT/$service_dir/$jar" ]]; then
        echo "ERROR: JAR not found: $ROOT/$service_dir/$jar"
        return 1
    fi

    echo "Starting $name..."

    nohup bash -c '
        cd "$1"
        exec java -jar "$2" --spring.profiles.active=local
    ' _ "$ROOT/$service_dir" "$jar" \
        > "$LOG_DIR/$name-local.log" 2>&1 < /dev/null &

    echo "Started with PID $!"
}

# --------------------------------------------------
# Helper: Start Python application if port is free
# --------------------------------------------------
start_python_service() {
    local name="$1"
    local port="$2"
    local service_dir="$3"
    local app="$4"

    echo ""
    echo "========== $name =========="

    if port_is_open "$port"; then
        echo "Port $port is already listening. Skipping restart."
        return 0
    fi

    local dir="$ROOT/$service_dir"

    if [[ ! -x "$dir/.venv/bin/uvicorn" ]]; then
        echo "ERROR: Uvicorn not found or not executable in $dir/.venv"
        return 1
    fi

    if [[ ! -f "$dir/.env" ]]; then
        echo "ERROR: .env file not found in $dir"
        return 1
    fi

    echo "Starting $name..."

    nohup bash -c '
        cd "$1"
        exec .venv/bin/uvicorn "$2" \
            --host 0.0.0.0 \
            --port "$3" \
            --env-file .env
    ' _ "$dir" "$app" "$port" \
        > "$LOG_DIR/$name-local.log" 2>&1 < /dev/null &

    echo "Started with PID $!"
}

# --------------------------------------------------
# 1. Verify Docker
# --------------------------------------------------
echo ""
echo "========== DOCKER =========="

if ! docker info >/dev/null 2>&1; then
    echo "ERROR: Docker daemon is not running."
    echo "Start Docker Desktop, then execute this script again."
    exit 1
fi

echo "Docker daemon is ready."

# --------------------------------------------------
# 2. Start Kafka and Kong first
# --------------------------------------------------
start_container "$KAFKA_CONTAINER" "$KAFKA_COMPOSE"
start_container "$KONG_CONTAINER" "$KONG_COMPOSE"

# --------------------------------------------------
# 3. Verify Kafka and Kong
# --------------------------------------------------
echo ""
echo "========== INFRASTRUCTURE CHECKS =========="

echo "Waiting for Kafka..."
for ((i=1; i<=30; i++)); do
    if docker exec "$KAFKA_CONTAINER" /opt/kafka/bin/kafka-broker-api-versions.sh \
        --bootstrap-server localhost:9092 >/dev/null 2>&1; then
        echo "Kafka is ready."
        break
    fi

    if [[ "$i" -eq 30 ]]; then
        echo "WARNING: Kafka readiness check timed out."
    fi
    sleep 2
done

wait_for_url "Kong Admin API" "http://localhost:8001/status" 30 || true

# --------------------------------------------------
# 4. Verify existing PostgreSQL - do not start it
# --------------------------------------------------
echo ""
echo "========== POSTGRESQL =========="

if command -v pg_isready >/dev/null 2>&1 &&
   pg_isready -h localhost -p 5432 >/dev/null 2>&1; then
    echo "Existing local PostgreSQL is ready on port 5432."
else
    echo "ERROR: PostgreSQL is not ready on localhost:5432."
    echo "This script will not start or restart PostgreSQL."
    exit 1
fi

# --------------------------------------------------
# 5. Start the three Spring Boot services
# --------------------------------------------------
echo ""
echo "========== JAVA SERVICES =========="

start_java_service \
    "transaction-service" 8080 \
    "backend/transaction-service" \
    "target/transaction-service-0.0.1-SNAPSHOT.jar"

start_java_service \
    "customer-service" 8081 \
    "backend/customer-service" \
    "target/customer-service-0.0.1-SNAPSHOT.jar"

start_java_service \
    "reward-service" 8082 \
    "backend/reward-service" \
    "target/reward-service-0.0.1-SNAPSHOT.jar"

# --------------------------------------------------
# 6. Start RAG Service
# --------------------------------------------------
start_python_service \
    "rag-service" 8003 \
    "ai-services/rag-service" \
    "rag_service.main:app"

# --------------------------------------------------
# 7. Start Agentic AI Service
# --------------------------------------------------
start_python_service \
    "agentic-ai" 8004 \
    "ai-services/agentic-ai" \
    "agentic_ai.main:app"

# --------------------------------------------------
# 8. Wait for application health endpoints
# --------------------------------------------------
echo ""
echo "=================================================="
echo " APPLICATION HEALTH CHECKS"
echo "=================================================="

wait_for_url "Transaction Service" \
    "http://localhost:8080/actuator/health" 40 || true

wait_for_url "Customer Service" \
    "http://localhost:8081/actuator/health" 40 || true

wait_for_url "Reward Service" \
    "http://localhost:8082/actuator/health" 40 || true

wait_for_url "RAG Service" \
    "http://localhost:8003/health" 30 || true

wait_for_url "Agentic AI Service" \
    "http://localhost:8004/health" 30 || true

# --------------------------------------------------
# 9. Final summary
# --------------------------------------------------
echo ""
echo "=================================================="
echo " FINAL SERVICE STATUS"
echo "=================================================="

check_status() {
    local name="$1"
    local url="$2"

    if curl -fsS --max-time 5 "$url" >/dev/null 2>&1; then
        printf "%-25s %s\n" "$name" "UP"
    else
        printf "%-25s %s\n" "$name" "NOT READY"
    fi
}

check_status "Transaction Service" "http://localhost:8080/actuator/health"
check_status "Customer Service" "http://localhost:8081/actuator/health"
check_status "Reward Service" "http://localhost:8082/actuator/health"
check_status "Kong Admin" "http://localhost:8001/status"
check_status "RAG Service" "http://localhost:8003/health"
check_status "Agentic AI Service" "http://localhost:8004/health"

echo ""
echo "Kafka container:"
docker ps --filter "name=$KAFKA_CONTAINER" --format '  {{.Names}} - {{.Status}}'

echo ""
echo "Kong container:"
docker ps --filter "name=$KONG_CONTAINER" --format '  {{.Names}} - {{.Status}}'

echo ""
echo "PostgreSQL:"
pg_isready -h localhost -p 5432 || true

echo ""
echo "Application logs: $LOG_DIR/"
echo "Startup script completed."
echo "=================================================="
