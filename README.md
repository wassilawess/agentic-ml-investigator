# Agentic ML Investigator & Monitoring System

**Author: Wassila Benhenia**

A production-minded agentic system that investigates ML model degradation using data-quality checks, feature drift, prediction drift, performance diagnostics, targeted experiments, evidence tracking, and governed remediation.

## Why this project

Most ML monitoring systems tell you **that** a metric moved. This project is designed to investigate **why** it moved. The agent decomposes an incident into diagnostic tasks, chooses the next tool based on evidence, records decision lineage, runs independent analyses in parallel when possible, and stops before consequential remediation until a human approves it.

## Demo scenario

The built-in synthetic churn dataset contains a controlled production shift: the current population has higher monthly spend and a changed support-call pattern, while the deployed model is an older model. The investigation agent must determine whether the incident looks like data-quality failure, feature drift, prediction drift, performance degradation, or some combination.

## Architecture

```text
                    ┌──────────────────────────┐
                    │ FastAPI / CLI             │
                    │ Investigation intake      │
                    └────────────┬─────────────┘
                                 │
                         ┌───────▼────────┐
                         │ Agent Planner   │
                         │ incident → DAG  │
                         └───────┬────────┘
                                 │
                ┌────────────────┼────────────────┐
                │                │                │
        ┌───────▼──────┐ ┌──────▼───────┐ ┌──────▼────────┐
        │ Data Quality │ │ Feature Drift │ │ Prediction   │
        │ Tool         │ │ Tool          │ │ Drift Tool   │
        └───────┬──────┘ └──────┬────────┘ └──────┬────────┘
                │                │                │
                └────────────────┼────────────────┘
                                 ▼
                         ┌───────────────┐
                         │ Evidence      │
                         │ Synthesizer   │
                         └───────┬───────┘
                                 ▼
                         ┌───────────────┐
                         │ Targeted      │
                         │ Experiment    │
                         └───────┬───────┘
                                 ▼
                         ┌───────────────┐
                         │ Root-cause    │
                         │ Report        │
                         └───────┬───────┘
                                 ▼
                       ┌───────────────────┐
                       │ Human Approval    │
                       │ before remediation│
                       └───────────────────┘
```

## Agentic behaviors

- **Explicit task graph:** diagnostics run with dependencies rather than a fixed linear chain.
- **Stateful execution:** every stage writes structured state, observations, evidence, and decisions.
- **Dynamic replanning:** if drift is detected, the planner adds a targeted experiment; if labels are unavailable, performance analysis is skipped and prediction drift becomes the next best path.
- **Parallel diagnostics:** quality, feature drift, and prediction drift can execute independently.
- **Bounded retries:** tool failures are retried with a small budget.
- **Human-in-the-loop:** remediation requires approval; diagnosis can complete without it.
- **Safe-stop:** destructive actions are never executed by the agent in this prototype.
- **Auditability:** every agent action has timestamps, inputs, outputs, and evidence references.

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .[dev]

python -m app.cli demo

# or start the API
uvicorn app.main:app --reload
```

Open `http://localhost:8000/docs`.

## CLI demo

```bash
python -m app.cli demo
```

The demo creates reproducible reference/current data, trains a baseline churn model, runs the investigation agent, and writes an evidence-backed report under `artifacts/`.

## API

- `GET /health`
- `POST /api/v1/investigations`
- `GET /api/v1/investigations/{investigation_id}`
- `GET /api/v1/investigations/{investigation_id}/report`
- `POST /api/v1/investigations/{investigation_id}/approve-remediation`

Example request:

```json
{
  "incident": "Churn model recall dropped in the current production population.",
  "reference_rows": 2000,
  "current_rows": 2000,
  "labels_available": true
}
```

## Testing

```bash
pytest -q
```

## Project structure

```text
app/
  api/                FastAPI routes and schemas
  agentic/            state machine, planner, orchestrator, policy
  monitoring/         quality, drift, performance, evidence tools
  ml/                 model and synthetic dataset utilities
  reporting/          report generation
  cli.py              reproducible demo
  main.py             API entrypoint
tests/                 unit + integration tests
docs/                  architecture, decisions, scenarios
artifacts/             generated runtime evidence (gitignored)
```

## Production considerations

This is a portfolio prototype. Production deployment would add a durable workflow engine, a real model registry/feature store integration, distributed task execution, authentication/authorization, secrets management, streaming monitoring, persistent event storage, and stronger model governance controls.
