from __future__ import annotations
from dataclasses import dataclass, field
from typing import Callable

@dataclass
class PlanNode:
    name: str
    depends_on: list[str] = field(default_factory=list)

class InvestigationPlanner:
    def initial_plan(self, labels_available: bool) -> list[PlanNode]:
        nodes = [
            PlanNode("data_quality"),
            PlanNode("feature_drift"),
            PlanNode("prediction_drift"),
        ]
        if labels_available:
            nodes.append(PlanNode("performance", ["feature_drift", "prediction_drift"]))
        nodes.append(PlanNode("synthesize", [n.name for n in nodes]))
        # The targeted experiment is intentionally omitted until evidence justifies it.
        nodes.append(PlanNode("root_cause", ["synthesize"]))
        nodes.append(PlanNode("report", ["root_cause"]))
        nodes.append(PlanNode("remediation_gate", ["report"]))
        return nodes

    def replan(self, state) -> list[PlanNode]:
        names = list(state.stage_states.keys())
        if any(e.kind == "feature_drift" for e in state.evidence):
            if "targeted_experiment" not in names:
                return [PlanNode("targeted_experiment", ["synthesize"]), PlanNode("root_cause", ["synthesize", "targeted_experiment"]), PlanNode("report", ["root_cause"]), PlanNode("remediation_gate", ["report"])]
        return []
