#!/usr/bin/env bash
# Intelligent Rewards AI — safe local bootstrap and startup.
# Creates missing databases/roles only; never drops databases or Docker volumes.

set -Eeuo pipefail

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="$ROOT/logs"
KAFKA_CONTAINER="intelligent-rewards-kafka-local"
KONG_CONTAINER="intelligent-rewards-kong-local"
KAFKA_COMPOSE="$ROOT/messaging/kafka/docker-compose.yml"
KONG_COMPOSE="$ROOT/api-gateway/kong/docker-compose.yml"

JAVA_DB_PASSWORD="${JAVA_DB_PASSWORD:-vadivel}"
RAG_DB_PASSWORD=""
PG_ADMIN_USER="${PG_ADMIN_USER:-postgres}"
PG_ADMIN_DB="${PG_ADMIN_DB:-postgres}"

mkdir -p "$LOG_DIR"
cd "$ROOT"

log() { printf '\n[%s] %s\n' "$(date '+%H:%M:%S')" "$*"; }
die() { echo "ERROR: $*" >&2; exit 1; }

port_is_open() {
  ss -lntH 2>/dev/null | awk '{print $4}' | grep -Eq "[:.]${1}$"
}

wait_for_url() {
  local name="$1" url="$2" attempts="${3:-40}"
  for ((i=1; i<=attempts; i++)); do
    if curl -fsS --max-time 3 "$url" >/dev/null 2>&1; then
      echo "$name is ready."
      return 0
    fi
    sleep 2
  done
  echo "WARNING: $name did not become ready: $url" >&2
  return 1
}

require_cmd() {
  command -v "$1" >/dev/null 2>&1 || die "Required command '$1' is missing."
}

start_compose() {
  local name="$1" file="$2"
  [[ -f "$file" ]] || die "$name compose file not found: $file"
  log "Starting $name"
  docker compose -f "$file" up -d
}

create_database_if_missing() {
  local db="$1" role="$2" password="$3"
  local exists
  exists="$(PGPASSWORD="$PG_ADMIN_PASSWORD" psql -h "$PG_HOST" -p "$PG_PORT" -U "$PG_ADMIN_USER" -d "$PG_ADMIN_DB" -tAc \
    "SELECT 1 FROM pg_database WHERE datname = '$db'")"
  if [[ "$exists" != "1" ]]; then
    PGPASSWORD="$PG_ADMIN_PASSWORD" psql -h "$PG_HOST" -p "$PG_PORT" -U "$PG_ADMIN_USER" -d "$PG_ADMIN_DB" \
      -v ON_ERROR_STOP=1 -c "CREATE DATABASE \"$db\" OWNER \"$role\";"
    echo "Created database $db."
  else
    echo "Database $db already exists; preserving it."
  fi
}

create_role_if_missing() {
  local role="$1" password="$2" exists
  exists="$(PGPASSWORD="$PG_ADMIN_PASSWORD" psql -h "$PG_HOST" -p "$PG_PORT" -U "$PG_ADMIN_USER" -d "$PG_ADMIN_DB" -tAc \
    "SELECT 1 FROM pg_roles WHERE rolname = '$role'")"
  if [[ "$exists" != "1" ]]; then
    PGPASSWORD="$PG_ADMIN_PASSWORD" psql -h "$PG_HOST" -p "$PG_PORT" -U "$PG_ADMIN_USER" -d "$PG_ADMIN_DB" \
      -v ON_ERROR_STOP=1 -v role="$role" -v password="$password" \
      -c "SELECT format('CREATE ROLE %I LOGIN PASSWORD %L', :'role', :'password') \\gexec"
    echo "Created role $role."
  else
    echo "Role $role already exists; preserving its password and attributes."
  fi
}

ensure_db_pair() {
  local db="$1" role="$2" password="$3"
  create_role_if_missing "$role" "$password"
  create_database_if_missing "$db" "$role" "$password"
  # Ensure the application role can use its own database without changing existing ownership.
  PGPASSWORD="$PG_ADMIN_PASSWORD" psql -h "$PG_HOST" -p "$PG_PORT" -U "$PG_ADMIN_USER" -d "$db" \
    -v ON_ERROR_STOP=1 -c "GRANT CONNECT, TEMPORARY ON DATABASE \"$db\" TO \"$role\"; GRANT USAGE, CREATE ON SCHEMA public TO \"$role\";" >/dev/null
}

start_java_service() {
  local name="$1" port="$2" service_dir="$3" jar="$4"
  if port_is_open "$port"; then
    echo "$name: port $port already listening; leaving existing process untouched."
    return 0
  fi
  [[ -f "$ROOT/$service_dir/$jar" ]] || die "JAR missing: $service_dir/$jar (Maven build failed or not run)"
  log "Starting $name"
  nohup bash -c 'cd "$1"; exec java -jar "$2" --spring.profiles.active=local' _ \
    "$ROOT/$service_dir" "$jar" >"$LOG_DIR/$name-local.log" 2>&1 </dev/null &
  echo "$name started (PID $!)."
}

start_python_service() {
  local name="$1" port="$2" service_dir="$3" app="$4"
  local dir="$ROOT/$service_dir"
  if port_is_open "$port"; then
    echo "$name: port $port already listening; leaving existing process untouched."
    return 0
  fi
  [[ -x "$dir/.venv/bin/uvicorn" ]] || die "$name Uvicorn not found in $dir/.venv. Create the virtual environment and install project dependencies first."
  [[ -f "$dir/.env" ]] || die "$name .env missing. Copy .env.example to .env and configure secrets."
  log "Starting $name"
  nohup bash -c 'cd "$1"; exec .venv/bin/uvicorn "$2" --host 0.0.0.0 --port "$3" --env-file .env' _ \
    "$dir" "$app" "$port" >"$LOG_DIR/$name-local.log" 2>&1 </dev/null &
  echo "$name started (PID $!)."
}

log "INTELLIGENT REWARDS AI — LOCAL STARTUP"
require_cmd docker
require_cmd docker
require_cmd psql
require_cmd pg_isready
require_cmd curl
require_cmd ss
require_cmd mvn
require_cmd java

[[ -f "$KAFKA_COMPOSE" ]] || die "Missing Kafka compose file: $KAFKA_COMPOSE"
[[ -f "$KONG_COMPOSE" ]] || die "Missing Kong compose file: $KONG_COMPOSE"
docker info >/dev/null 2>&1 || die "Docker daemon is not available. Start Docker and retry."

# Java 21 check. Respect a valid caller-provided JAVA_HOME; otherwise use PATH.
if [[ -n "${JAVA_HOME:-}" && -x "$JAVA_HOME/bin/java" ]]; then
  export PATH="$JAVA_HOME/bin:$PATH"
fi
java_major="$(java -version 2>&1 | awk -F '"' '/version/ {split($2,v,"."); if (v[1]=="1") print v[2]; else print v[1]; exit}')"
[[ "$java_major" == "21" ]] || die "Java 21 is required; detected Java major version: ${java_major:-unknown}"

# PostgreSQL must be installed and running locally; this script does not install/restart it.
PG_HOST="${PG_HOST:-localhost}"
PG_PORT="${PG_PORT:-5432}"
require_cmd pg_isready
pg_isready -h "$PG_HOST" -p "$PG_PORT" >/dev/null 2>&1 || die "PostgreSQL is not ready at $PG_HOST:$PG_PORT. Start your local PostgreSQL service first."

read -r -p "PostgreSQL admin role [$PG_ADMIN_USER]: " entered_user
PG_ADMIN_USER="${entered_user:-$PG_ADMIN_USER}"
read -r -s -p "Password for PostgreSQL admin role '$PG_ADMIN_USER': " PG_ADMIN_PASSWORD
echo
[[ -n "$PG_ADMIN_PASSWORD" ]] || die "PostgreSQL admin password cannot be empty."
export PGPASSWORD="$PG_ADMIN_PASSWORD"
psql -h "$PG_HOST" -p "$PG_PORT" -U "$PG_ADMIN_USER" -d "$PG_ADMIN_DB" -v ON_ERROR_STOP=1 -Atc "SELECT 1" >/dev/null \
  || die "Cannot authenticate to PostgreSQL using $PG_ADMIN_USER@$PG_HOST:$PG_PORT/$PG_ADMIN_DB."

# RAG credentials are read from the RAG .env URL; no secret is embedded in this script.
RAG_ENV="$ROOT/ai-services/rag-service/.env"
[[ -f "$RAG_ENV" ]] || die "Missing $RAG_ENV. Copy .env.example to .env and set RAG_DATABASE_URL."
RAG_URL="$(grep -E '^RAG_DATABASE_URL=' "$RAG_ENV" | tail -n1 | cut -d= -f2- | tr -d '"')"
[[ -n "$RAG_URL" ]] || die "RAG_DATABASE_URL is not set in $RAG_ENV."
RAG_DB_PASSWORD="$(python3 - "$RAG_URL" <<'PY'
import sys
from urllib.parse import urlparse, unquote
u = urlparse(sys.argv[1])
print(unquote(u.password or ""))
PY
)"
[[ -n "$RAG_DB_PASSWORD" ]] || die "Could not read password from RAG_DATABASE_URL."

log "Creating missing PostgreSQL roles and databases (existing resources are preserved)"
ensure_db_pair "intelligent_rewards" "rewards_app" "$JAVA_DB_PASSWORD"
ensure_db_pair "intelligent_rewards_customer" "rewards_customer_app" "$JAVA_DB_PASSWORD"
ensure_db_pair "intelligent_rewards_reward" "rewards_reward_app" "$JAVA_DB_PASSWORD"
ensure_db_pair "intelligent_rewards_rag_local" "rewards_rag_app" "$RAG_DB_PASSWORD"
unset PGPASSWORD PG_ADMIN_PASSWORD RAG_DB_PASSWORD

log "Starting Kafka and Kong"
start_compose "Kafka" "$KAFKA_COMPOSE"
start_compose "Kong" "$KONG_COMPOSE"

log "Waiting for Kafka"
kafka_ready=false
for ((i=1; i<=45; i++)); do
  if docker exec "$KAFKA_CONTAINER" /opt/kafka/bin/kafka-broker-api-versions.sh --bootstrap-server localhost:9092 >/dev/null 2>&1; then
    kafka_ready=true
    break
  fi
  sleep 2
done
[[ "$kafka_ready" == true ]] || die "Kafka did not become ready. Check: docker logs $KAFKA_CONTAINER"
wait_for_url "Kong Admin API" "http://localhost:8001/status" 30 || die "Kong did not become ready."

log "Building Java services"
for service in transaction-service customer-service reward-service; do
  (cd "$ROOT/backend/$service" && mvn -B -DskipTests package)
done

log "Starting Java services (Liquibase runs automatically on service startup)"
start_java_service "transaction-service" 8080 "backend/transaction-service" "target/transaction-service-0.0.1-SNAPSHOT.jar"
start_java_service "customer-service" 8081 "backend/customer-service" "target/customer-service-0.0.1-SNAPSHOT.jar"
start_java_service "reward-service" 8082 "backend/reward-service" "target/reward-service-0.0.1-SNAPSHOT.jar"

log "Starting Python services"
start_python_service "rag-service" 8003 "ai-services/rag-service" "rag_service.main:app"
start_python_service "agentic-ai" 8004 "ai-services/agentic-ai" "agentic_ai.main:app"

log "Application health checks"
health_failed=0
for item in \
  "Transaction Service|http://localhost:8080/actuator/health" \
  "Customer Service|http://localhost:8081/actuator/health" \
  "Reward Service|http://localhost:8082/actuator/health" \
  "RAG Service|http://localhost:8003/health" \
  "Agentic AI|http://localhost:8004/health"; do
  name="${item%%|*}"
  url="${item#*|}"
  if wait_for_url "$name" "$url" 45; then
    :
  else
    health_failed=1
    echo "Check log: $LOG_DIR/${name,,}-local.log"
  fi
done

echo
echo "Final status:"
for item in \
  "Transaction|http://localhost:8080/actuator/health" \
  "Customer|http://localhost:8081/actuator/health" \
  "Reward|http://localhost:8082/actuator/health" \
  "Kong Admin|http://localhost:8001/status" \
  "RAG|http://localhost:8003/health" \
  "Agentic AI|http://localhost:8004/health"; do
  name="${item%%|*}"
  url="${item#*|}"
  if curl -fsS --max-time 5 "$url" >/dev/null 2>&1; then
    printf '  %-18s UP\n' "$name"
  else
    printf '  %-18s NOT READY\n' "$name"
  fi
done
echo "Kafka container: $(docker inspect -f '{{.State.Status}}' "$KAFKA_CONTAINER" 2>/dev/null || echo missing)"
echo "Kong container:  $(docker inspect -f '{{.State.Status}}' "$KONG_CONTAINER" 2>/dev/null || echo missing)"
echo "Logs: $LOG_DIR"
if [[ "$health_failed" -ne 0 ]]; then
  echo "One or more application health checks failed; inspect logs before using the platform." >&2
  exit 1
fi
echo "Local startup completed successfully."