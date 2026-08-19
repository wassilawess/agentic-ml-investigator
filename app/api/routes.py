from __future__ import annotations
from fastapi import APIRouter, HTTPException
from app.api.schemas import InvestigationRequest, ApprovalRequest
from app.agentic.orchestrator import InvestigationOrchestrator, InvestigationStore
from app.ml.synthetic import build_demo_bundle

router = APIRouter(prefix="/api/v1")
store = InvestigationStore()

@router.post("/investigations")
def create_investigation(req: InvestigationRequest):
    bundle = build_demo_bundle(seed=42, reference_rows=req.reference_rows, current_rows=req.current_rows)
    orch = InvestigationOrchestrator(store=store)
    state = orch.run(
        incident=req.incident, reference=bundle.reference, current=bundle.current,
        labels_available=req.labels_available, y_reference=bundle.y_reference, y_current=bundle.y_current,
        predictions_reference=bundle.pred_reference, predictions_current=bundle.pred_current
    )
    return {
        "investigation_id": state.investigation_id,
        "status": state.status,
        "root_cause": state.root_cause,
        "confidence": state.confidence,
        "evidence_count": len(state.evidence),
        "remediation_status": state.remediation_status,
        "report": state.report,
    }

@router.get("/investigations/{investigation_id}")
def get_investigation(investigation_id: str):
    state = store.get(investigation_id)
    if not state:
        raise HTTPException(status_code=404, detail="Investigation not found")
    return state.model_dump(mode="json")

@router.get("/investigations/{investigation_id}/report")
def get_report(investigation_id: str):
    state = store.get(investigation_id)
    if not state:
        raise HTTPException(status_code=404, detail="Investigation not found")
    return state.report

@router.post("/investigations/{investigation_id}/approve-remediation")
def approve_remediation(investigation_id: str, req: ApprovalRequest):
    orch = InvestigationOrchestrator(store=store)
    state = store.get(investigation_id)
    if not state:
        raise HTTPException(status_code=404, detail="Investigation not found")
    updated = orch.approve_remediation(state, req.approved, req.reviewer, req.reason)
    return updated.model_dump(mode="json")
