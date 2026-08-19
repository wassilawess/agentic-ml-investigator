# Architecture Decision Log

## ADR-001: Evidence before language-model reasoning

Monitoring tools produce deterministic numerical evidence first. This avoids making an LLM the source of truth for metrics such as PSI, recall, or F1. A future LLM reviewer can summarize evidence without inventing measurements.

## ADR-002: Parallelize independent diagnostics

Data quality, feature drift, and prediction drift have no dependency on one another, so the orchestrator executes them concurrently. This reduces end-to-end latency and demonstrates non-linear execution.

## ADR-003: Re-plan only when evidence justifies it

The targeted retraining experiment is not part of the initial mandatory path. It is dynamically added after drift evidence is observed. This prevents unnecessary compute and makes agentic behavior conditional on evidence.

## ADR-004: Human-owned remediation

The agent may diagnose and recommend. It may not deploy or replace a production model automatically. Remediation enters an explicit approval gate and is recorded with reviewer, reason, and timestamp.
