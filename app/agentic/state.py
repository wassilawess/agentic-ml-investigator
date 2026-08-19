from __future__ import annotations
from datetime import datetime, timezone
from typing import Any
from pydantic import BaseModel, Field
import json

class AuditEvent(BaseModel):
    timestamp: str
    event: str
    stage: str
    details: dict[str, Any] = Field(default_factory=dict)

class Evidence(BaseModel):
    evidence_id: str
    kind: str
    source: str
    finding: str
    metric: str | None = None
    value: float | None = None
    severity: str = "info"
    supports: list[str] = Field(default_factory=list)

class StageState(BaseModel):
    name: str
    status: str = "pending"
    attempts: int = 0
    result: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None

class InvestigationState(BaseModel):
    investigation_id: str
    incident: str
    status: str = "running"
    stage_states: dict[str, StageState] = Field(default_factory=dict)
    evidence: list[Evidence] = Field(default_factory=list)
    decisions: list[str] = Field(default_factory=list)
    audit: list[AuditEvent] = Field(default_factory=list)
    metrics: dict[str, float] = Field(default_factory=dict)
    root_cause: str | None = None
    confidence: float = 0.0
    remediation_status: str = "not_requested"
    report: dict[str, Any] = Field(default_factory=dict)

    def log(self, event: str, stage: str, **details: Any) -> None:
        self.audit.append(AuditEvent(timestamp=datetime.now(timezone.utc).isoformat(), event=event, stage=stage, details=details))

    def to_pretty_json(self) -> str:
        return json.dumps(self.model_dump(mode="json"), indent=2, default=str)
