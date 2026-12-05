# 05 - Kong API Gateway Startup

## 1. Local Kong configuration

Container:

intelligent-rewards-kong-local

Version:

Kong 3.9

Gateway endpoint:

http://localhost:8000

## 2. Start Kong

If the container already exists:

```bash
docker start intelligent-rewards-kong-local
```

Verify:

```bash
docker ps --filter name=intelligent-rewards-kong-local
```

Inspect logs:

```bash
docker logs --tail 100 intelligent-rewards-kong-local
```

## 3. Verify gateway connectivity

```bash
curl -i http://localhost:8000
```

Use the configured Kong routes to access backend APIs.

Expected backend services:

| Service | Direct port |
|---|---:|
| Transaction Service | 8080 |
| Customer Service | 8081 |
| Reward Service | 8082 |

## 4. Gateway configuration

Kong is configured in DB-less mode.

Configuration is maintained in the repository under:

api-gateway/kong

Review the actual declarative configuration before changing routes.

## 5. Verify API routes

Check the route definitions in the Kong declarative configuration.

Previously tested routes:

- Transaction Service
- Customer Service
- Reward Service

Rate limiting was configured and tested locally.

## 6. Troubleshooting

Check container:

```bash
docker ps -a --filter name=intelligent-rewards-kong-local
```

Check logs:

```bash
docker logs intelligent-rewards-kong-local
```

Check backend health endpoints directly before debugging Kong.
