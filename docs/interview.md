# Interview Talking Points

## 30-second pitch

“I built an agentic ML investigation system that goes beyond threshold-based monitoring. It turns an incident into a dependency graph of diagnostic tasks, runs independent checks in parallel, replans based on evidence, runs a targeted experiment, and produces an evidence-backed root-cause report. Remediation is policy-gated and requires human approval.”

## Why not just use an LLM?

The LLM is not the source of truth. Deterministic monitoring tools generate measurable evidence. The agentic layer chooses which tools to run and how to sequence them. This keeps the system auditable and reduces hallucination risk.

## Why a human gate?

Diagnosis and recommendation can be automated. Production model replacement or threshold changes are high-impact actions and remain human-owned.

## Main trade-off

A real production system would use a durable workflow engine and persistent observability rather than an in-process dictionary. The prototype keeps those interfaces explicit so they can be replaced without changing the agent/tool contract.
