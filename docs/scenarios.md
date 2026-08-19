# Scenarios

## 1. Performance incident with labels

Input: “Churn model recall/F1 dropped.”

Expected path: quality + feature drift + prediction drift (parallel) → performance → synthesis → targeted experiment → root cause → report → human remediation gate.

## 2. Monitoring-only incident without labels

When labels are unavailable, the planner omits supervised performance diagnostics and emphasizes data quality, feature drift, and prediction drift. Once labels arrive, a future run can replan to include performance.

## 3. Ambiguous incident

Input: “The model looks wrong in production.” The system should not invent a root cause. A production extension would classify the incident as under-specified, request missing context (metric, time window, segment, label availability), and resume once supplied.

## Why this is agentic

The system is not a static monitoring script. It uses a planner to choose work, runs independent tools concurrently, records evidence, conditionally adds an experiment, synthesizes findings, and stops before remediation until human approval.
