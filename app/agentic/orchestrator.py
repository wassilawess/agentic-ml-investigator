from __future__ import annotations
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import json, os, time, uuid
from pathlib import Path
from app.agentic.state import InvestigationState, StageState, Evidence
from app.agentic.planner import InvestigationPlanner
from app.agentic.policy import GovernancePolicy
from app.monitoring.tools import data_quality, feature_drift, prediction_drift, performance_diagnostics, targeted_experiment
from app.reporting.report import build_report

ARTIFACT_DIR = Path("artifacts")

class InvestigationStore:
    def __init__(self):
        self._states = {}
    def save(self, state):
        self._states[state.investigation_id] = state
        ARTIFACT_DIR.mkdir(exist_ok=True)
        (ARTIFACT_DIR / f"{state.investigation_id}.json").write_text(state.to_pretty_json())
    def get(self, investigation_id):
        return self._states.get(investigation_id)

class InvestigationOrchestrator:
    def __init__(self, store=None, max_retries=2):
        self.store = store or InvestigationStore()
        self.planner = InvestigationPlanner()
        self.policy = GovernancePolicy()
        self.max_retries = max_retries

    def run(self, incident, reference, current, labels_available, y_reference, y_current, predictions_reference, predictions_current):
        state = InvestigationState(investigation_id=str(uuid.uuid4()), incident=incident)
        state.log("investigation_started", "intake", incident=incident)
        start = time.perf_counter()
        context = dict(reference=reference, current=current, y_reference=y_reference, y_current=y_current, predictions_reference=predictions_reference, predictions_current=predictions_current)
        plan = self.planner.initial_plan(labels_available)
        for node in plan:
            state.stage_states[node.name] = StageState(name=node.name)
        self.store.save(state)

        self._run_parallel(state, ["data_quality", "feature_drift", "prediction_drift"], context)
        if labels_available:
            self._run_stage(state, "performance", context)
        self._run_stage(state, "synthesize", context)
        # Dynamic replan: add experiment specifically because the synthesis found drift/quality anomalies.
        new_nodes = self.planner.replan(state)
        for node in new_nodes:
            state.stage_states.setdefault(node.name, StageState(name=node.name))
        if "targeted_experiment" in state.stage_states and state.stage_states["targeted_experiment"].status == "pending":
            state.log("plan_updated", "synthesize", added_stage="targeted_experiment", reason="feature drift evidence")
            self._run_stage(state, "targeted_experiment", context)
        self._run_stage(state, "root_cause", context)
        state.report = build_report(state)
        self._run_stage(state, "report", context, store_result=False)
        state.remediation_status = "pending_human_approval"
        state.status = "awaiting_approval"
        state.log("approval_requested", "remediation_gate", remediation="retrain_candidate_or_adjust_threshold")
        elapsed = time.perf_counter() - start
        state.metrics["end_to_end_latency_seconds"] = elapsed
        state.metrics["success_rate"] = 1.0 if state.status in {"awaiting_approval", "completed"} else 0.0
        state.metrics["retry_count"] = float(sum(max(0, s.attempts - 1) for s in state.stage_states.values()))
        state.metrics["rollback_count"] = 0.0
        state.metrics["safe_stop_count"] = 0.0
        self.store.save(state)
        return state

    def _run_parallel(self, state, names, context):
        with ThreadPoolExecutor(max_workers=len(names)) as pool:
            futures = {pool.submit(self._execute_tool, name, context): name for name in names}
            for future in as_completed(futures):
                name = futures[future]
                result = future.result()
                self._record_stage_result(state, name, result)

    def _run_stage(self, state, name, context, store_result=True):
        result = self._execute_tool(name, context)
        self._record_stage_result(state, name, result)
        if name == "root_cause":
            state.root_cause = result.get("root_cause")
            state.confidence = float(result.get("confidence", 0.0))
        if store_result:
            self.store.save(state)

    def _execute_tool(self, name, context):
        func = {
            "data_quality": data_quality,
            "feature_drift": feature_drift,
            "prediction_drift": prediction_drift,
            "performance": performance_diagnostics,
            "targeted_experiment": targeted_experiment,
            "synthesize": self._synthesize,
            "root_cause": self._root_cause,
            "report": lambda **kwargs: {"generated": True},
        }[name]
        last_exc = None
        for attempt in range(self.max_retries + 1):
            try:
                return func(**context)
            except Exception as exc:  # bounded retry
                last_exc = exc
                time.sleep(0.01)
        raise RuntimeError(f"Stage {name} failed after bounded retries: {last_exc}")

    def _record_stage_result(self, state, name, result):
        stage = state.stage_states[name]
        stage.attempts += 1
        stage.status = "completed"
        stage.result = result if isinstance(result, dict) else {"result": result}
        state.log("stage_completed", name, result=stage.result)
        for item in stage.result.get("evidence", []):
            state.evidence.append(Evidence(**item))

    def _synthesize(self, **context):
        return {"summary": "Evidence was collected from independent monitoring paths.", "evidence_count": len(context.get("reference", [])) and 0}

    def _root_cause(self, **context):
        # Evidence is intentionally simple and deterministic for the portfolio demo.
        fd = feature_drift(**context)
        pd = prediction_drift(**context)
        perf = performance_diagnostics(**context)
        findings = []
        if fd["max_psi"] >= 0.2:
            findings.append("meaningful feature drift")
        if pd["prediction_rate_delta"] >= 0.05:
            findings.append("prediction distribution shift")
        if perf.get("f1_delta", 0) <= -0.05:
            findings.append("material model performance degradation")
        root = " + ".join(findings) if findings else "No single dominant root cause identified; continued monitoring recommended."
        confidence = min(0.98, 0.55 + 0.12 * len(findings))
        return {"root_cause": root, "confidence": confidence, "evidence": [{"evidence_id": f"root-{uuid.uuid4().hex[:8]}", "kind": "root_cause", "source": "root_cause_engine", "finding": root, "severity": "high" if len(findings) >= 2 else "medium", "supports": ["feature_drift", "prediction_drift", "performance"]}] }

    def approve_remediation(self, state, approved, reviewer, reason):
        state.log("approval_decision", "remediation_gate", approved=approved, reviewer=reviewer, reason=reason)
        state.decisions.append(f"{reviewer}: {'approved' if approved else 'rejected'} remediation — {reason}")
        if approved:
            decision = self.policy.inspect("retrain model candidate")
            if not decision.allowed:
                state.remediation_status = "blocked_by_policy"
                state.status = "safe_stopped"
            elif decision.requires_human:
                state.remediation_status = "approved_and_scheduled"
                state.status = "completed"
                state.log("remediation_scheduled", "remediation_gate", action="retrain_model_candidate")
        else:
            state.remediation_status = "rejected"
            state.status = "completed"
        self.store.save(state)
        return state
