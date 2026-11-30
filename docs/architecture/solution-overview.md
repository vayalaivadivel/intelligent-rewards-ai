# Intelligent Rewards AI – Solution Overview

## 1. Project Vision

Intelligent Rewards AI is an enterprise-grade, AI-powered rewards and
loyalty platform for investigating card transaction reward issues.

The platform supports Visa, Mastercard and American Express transaction
scenarios using synthetic data.

It combines Java microservices, Python AI services, RAG, API integration,
event-driven messaging and cloud-native infrastructure.

## 2. Business Problem

Cardholders sometimes do not receive expected reward points after a
transaction.

Common reasons include:

- Merchant not eligible for a campaign.
- Merchant identifier not mapped correctly.
- Campaign expired or inactive.
- Transaction category excluded from rewards.
- Reward calculation or processing failure.
- Duplicate or delayed transaction events.

Operations teams need to investigate these issues across transaction
records, merchant mappings and campaign policies.

## 3. Proposed Solution

Intelligent Rewards AI provides an AI-powered investigation assistant.

An operations user can search for a transaction and ask:

"Why were rewards not credited for this transaction?"

The platform retrieves transaction evidence, evaluates reward rules,
searches relevant policies and generates an evidence-based explanation.

The AI agent can recommend corrective actions. Actual reward calculations
and financial operations remain under deterministic Java service control.

## 4. High-Level Architecture

### Frontend
- React
- TypeScript
- Vite
- Tailwind CSS
- shadcn/ui

### API Gateway
- Kong Gateway
- Authentication and authorization
- Rate limiting
- Routing
- CORS
- Request logging

### Backend Microservices
- Transaction Service – Java 21 and Spring Boot
- Reward Service – Java 21 and Spring Boot
- Customer Service – Java 21 and Spring Boot

### AI Services
- Rewards Investigation Agent – Python and FastAPI
- RAG Service – Python and FastAPI
- OpenAI API for language model and embeddings

### Data and Messaging
- PostgreSQL
- pgvector
- Apache Kafka
- Redis (introduced when required)

### Infrastructure and Delivery
- Docker and Docker Compose
- AWS ECS Fargate
- Amazon ECR
- Amazon RDS PostgreSQL
- Amazon S3
- Application Load Balancer
- Route 53 and ACM
- Terraform
- GitHub Actions
- CloudWatch
- Prometheus and Grafana

## 5. Microservice Responsibilities

### Transaction Service
- Receive and retrieve card transaction records.
- Maintain transaction lifecycle and status.
- Expose transaction APIs.
- Publish transaction events.

### Reward Service
- Maintain reward and campaign eligibility rules.
- Evaluate transactions against deterministic business rules.
- Record reward calculations and processing outcomes.
- Expose reward investigation APIs.

### Customer Service
- Maintain synthetic customer profiles.
- Expose customer information through authorized APIs.
- Enforce access controls for customer data.

### Rewards Investigation Agent
- Understand investigation requests.
- Call authorized backend APIs through defined tools.
- Correlate transaction and reward evidence.
- Generate explanations and recommendations.
- Request human approval before sensitive actions.

### RAG Service
- Ingest reward policies and campaign documents.
- Generate document embeddings.
- Store and retrieve embeddings using PostgreSQL and pgvector.
- Return relevant policy passages with source references.

## 6. Missing Reward Investigation Workflow

1. Operations user searches for a transaction in the React portal.
2. React sends the request through Kong Gateway.
3. Kong routes the request to the appropriate backend service.
4. Transaction Service retrieves transaction details.
5. Reward Service retrieves the reward processing result.
6. Investigation Agent calls authorized APIs to collect evidence.
7. RAG Service retrieves relevant campaign and reward policies.
8. OpenAI synthesizes the evidence into an investigation explanation.
9. The response includes the likely root cause, supporting evidence,
   relevant policy references and recommended next action.
10. Operations user reviews the result and decides what action to take.

## 7. AI Governance and Business Rules

- Java services remain authoritative for reward calculations.
- AI must not independently award or modify reward points.
- AI responses must be grounded in retrieved evidence.
- Policy references and supporting evidence should be displayed.
- Sensitive operations require human approval.
- Investigation requests and actions must be auditable.
- Only synthetic or appropriately tokenized data will be used.
- No real card PAN, CVV or confidential company data will be used.

## 8. Deployment Strategy

### Local Development
Use Docker Compose to run the initial application dependencies locally.

### AWS Development
Deploy containerized services using ECS Fargate in ap-south-2,
subject to regional service availability.

### Future Evolution
Introduce Amazon EKS when Kubernetes deployment is justified by
operational or scaling requirements.

### Environments
- dev
- stage
- prod

Terraform state, configuration and secrets must be isolated by environment.
Production deployment and infrastructure destruction require approval.

## 9. Repository Strategy

All Intelligent Rewards AI application code, infrastructure definitions,
deployment configurations, tests and documentation are maintained in
one GitHub repository.

The existing BPAY ETL project remains an independent repository.

## 10. Delivery Principles

- Build and test locally before deploying to AWS.
- Develop one service at a time.
- Use API contracts between services.
- Use database migrations for schema changes.
- Automate build and test workflows through GitHub Actions.
- Use infrastructure as code through Terraform.
- Keep AWS infrastructure deployable on demand.
- Document significant architecture decisions using ADRs.
