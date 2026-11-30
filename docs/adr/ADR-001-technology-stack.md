# ADR-001: Technology Stack

- Status: Accepted
- Date: 2026-11-30

## Decision

| Layer | Technology |
|---|---|
| Frontend | React, TypeScript, Vite |
| UI | Tailwind CSS, shadcn/ui |
| Backend | Java 21, Spring Boot |
| AI | Python 3, FastAPI |
| LLM | OpenAI API |
| RAG | PostgreSQL, pgvector |
| API Gateway | Kong Gateway OSS |
| Messaging | Apache Kafka |
| Cache | Redis |
| Database | PostgreSQL |
| Database Migrations | Liquibase |
| Containers | Docker |
| Local Development | Docker Compose |
| Cloud | AWS |
| Initial Compute | ECS Fargate |
| Future Compute | Amazon EKS |
| IaC | Terraform |
| CI/CD | GitHub Actions |
| Monitoring | CloudWatch, Prometheus, Grafana |

## Rationale

- Java provides enterprise-grade transaction processing.
- Python provides flexibility for AI engineering.
- Kong centralizes API security and routing.
- Kafka supports event-driven integration.
- PostgreSQL with pgvector supports relational and vector data.
- Liquibase provides controlled database schema versioning.
- ECS Fargate reduces initial Kubernetes operational complexity.
- Terraform enables repeatable infrastructure provisioning.

## Consequences

Services will be independently deployable and communicate through
versioned APIs and events. Infrastructure will initially run locally
before deployment to AWS.
