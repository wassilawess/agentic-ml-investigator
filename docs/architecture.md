# Architecture

## Control plane

The control plane consists of a state object, planner, policy engine, and orchestrator. The planner returns a dependency graph. The orchestrator executes independent diagnostic nodes in parallel, waits for synchronization dependencies, and then chooses follow-up work based on observed evidence.

## Data plane

Monitoring tools operate on reference/current datasets and model predictions. The prototype includes data quality, feature drift via PSI, prediction-rate drift, supervised performance diagnostics, and a targeted retraining experiment.

## Governance

Diagnosis is autonomous within bounded tool permissions. Remediation is a separate policy-governed action. The agent never directly deploys a model. Approval is recorded with reviewer, decision, reason, and timestamp.

## Recovery

Every stage has a retry budget. If retries are exhausted, the workflow raises a controlled failure. Destructive actions are blocked by policy. A production implementation would persist workflow state in a durable store and support transactional compensation/rollback.
