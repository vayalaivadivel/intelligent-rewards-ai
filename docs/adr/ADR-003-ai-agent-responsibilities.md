# ADR-003: AI Agent Responsibilities and Governance

- Status: Accepted
- Date: 2026-11-30

## Decision

The AI agent is an investigation and recommendation layer.
It is not the authoritative transaction processor or reward calculator.

## Java Service Responsibilities

- Transaction validation and lifecycle.
- Merchant and campaign eligibility.
- Reward calculations.
- Reward processing outcomes.
- Authoritative business rules.

## AI Service Responsibilities

- Understand investigation questions.
- Call authorized backend APIs.
- Retrieve reward policies using RAG.
- Correlate transaction and reward evidence.
- Explain likely root causes.
- Recommend corrective actions.

## Investigation Response

Every investigation should provide:

1. Transaction reference.
2. Investigation summary.
3. Likely root cause.
4. Supporting evidence.
5. Relevant policy references.
6. Recommended next action.
7. Confidence and uncertainty information.

## Security and Governance

- Authenticate all service-to-service API calls.
- Do not allow AI services direct access to application tables.
- Restrict agents to explicitly authorized tools.
- Require human approval for sensitive actions.
- Maintain investigation audit records.
- Never send real card PAN or CVV to the LLM.
- Use synthetic or appropriately tokenized data.
- Treat retrieved documents and user inputs as untrusted.
- Distinguish verified facts from hypotheses.

## Consequences

Business calculations remain deterministic and testable.
AI provides investigation and explanation capabilities with
human oversight and auditable recommendations.
