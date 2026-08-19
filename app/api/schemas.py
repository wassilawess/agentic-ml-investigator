from typing import Any
from pydantic import BaseModel, Field

class InvestigationRequest(BaseModel):
    incident: str = Field(min_length=10)
    reference_rows: int = Field(default=2000, ge=100)
    current_rows: int = Field(default=2000, ge=100)
    labels_available: bool = True

class ApprovalRequest(BaseModel):
    approved: bool
    reviewer: str = Field(min_length=2)
    reason: str = Field(min_length=3)

class InvestigationResponse(BaseModel):
    investigation_id: str
    status: str
    root_cause: str | None
    confidence: float
    evidence_count: int
    remediation_status: str
    report: dict[str, Any]
