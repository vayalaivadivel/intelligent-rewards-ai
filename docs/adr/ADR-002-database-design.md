# ADR-002: Database Design and Migration Strategy

- Status: Accepted
- Date: 2026-11-30

## Decision

Use PostgreSQL as the primary relational database and pgvector
for embedding storage.

Use Liquibase for all database schema migrations.

## Logical Data Ownership

- Transaction Service: transaction records and lifecycle.
- Reward Service: reward evaluations and processing.
- Customer Service: synthetic customer profiles.
- RAG Service: document chunks and embeddings.
- Audit: investigation and operational audit records.

Initially, services may share a PostgreSQL instance, but each service
must own its data and must not directly modify another service's tables.

## Liquibase Strategy

- Use XML changelogs initially.
- Maintain version-controlled changesets.
- Use a master changelog for each service.
- Use Liquibase DATABASECHANGELOG for migration tracking.
- Use Liquibase validate before update.
- Execute migrations through controlled CI/CD workflows.
- Never modify an already-applied changeset; create a new changeset.

## Hibernate Strategy

Set Hibernate schema management to:

spring.jpa.hibernate.ddl-auto=validate

Liquibase owns schema creation and evolution. Hibernate validates
the application mapping against the database schema.

## Deployment

- Local: PostgreSQL using Docker Compose.
- AWS: Amazon RDS for PostgreSQL.
- Migration credentials must be stored securely.
- Production migrations require controlled approval.

## Consequences

Database changes are auditable, repeatable and version-controlled.
Service-level data ownership supports future independent scaling.
