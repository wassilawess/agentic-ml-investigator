from __future__ import annotations
from dataclasses import dataclass

@dataclass(frozen=True)
class PolicyDecision:
    allowed: bool
    requires_human: bool
    reason: str

class GovernancePolicy:
    def inspect(self, action: str) -> PolicyDecision:
        text = action.lower()
        destructive = any(token in text for token in ["delete", "drop", "overwrite production", "deploy", "disable monitoring"])
        remediation = any(token in text for token in ["retrain", "change threshold", "replace model", "deploy model"])
        if destructive:
            return PolicyDecision(False, True, "Destructive production action blocked by policy.")
        if remediation:
            return PolicyDecision(True, True, "Model remediation requires human approval.")
        return PolicyDecision(True, False, "Action allowed under investigation policy.")
