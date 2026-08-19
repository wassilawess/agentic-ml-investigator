from __future__ import annotations

def build_report(state):
    root_stage = state.stage_states.get("root_cause")
    root = root_stage.result if root_stage else {}
    severities = {e.severity for e in state.evidence}
    risk = "high" if "high" in severities else ("medium" if "medium" in severities else "low")
    return {
        "title": "ML Investigation Report",
        "incident": state.incident,
        "root_cause": root.get("root_cause"),
        "confidence": root.get("confidence", 0.0),
        "risk_level": risk,
        "key_findings": [e.finding for e in state.evidence],
        "recommendation": "Treat the current-data retraining result as a candidate remediation; do not replace the deployed model automatically.",
        "validation": ["Review feature drift drivers", "Validate candidate model on a holdout window", "Check segment-level performance", "Require human approval before deployment"],
        "limitations": ["Synthetic dataset", "Batch analysis rather than streaming monitoring", "No production model registry or feature store integration"],
    }
