from app.agentic.orchestrator import InvestigationOrchestrator
from app.ml.synthetic import build_demo_bundle

def test_orchestrator_reaches_human_gate():
    b=build_demo_bundle(42)
    state=InvestigationOrchestrator().run("Investigate churn degradation in production",b.reference,b.current,True,b.y_reference,b.y_current,b.pred_reference,b.pred_current)
    assert state.status == "awaiting_approval"
    assert state.remediation_status == "pending_human_approval"
    assert "targeted_experiment" in state.stage_states
    assert len(state.evidence) >= 4
    assert state.confidence > 0

def test_approval_completes_without_deploying():
    b=build_demo_bundle(42)
    orch=InvestigationOrchestrator()
    state=orch.run("Investigate churn degradation in production",b.reference,b.current,True,b.y_reference,b.y_current,b.pred_reference,b.pred_current)
    updated=orch.approve_remediation(state,True,"reviewer","Approve candidate retraining for validation; no automatic deployment.")
    assert updated.status == "completed"
    assert updated.remediation_status == "approved_and_scheduled"
