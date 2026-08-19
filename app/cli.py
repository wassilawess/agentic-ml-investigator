from __future__ import annotations
import argparse
from app.agentic.orchestrator import InvestigationOrchestrator
from app.ml.synthetic import build_demo_bundle


def run_demo() -> None:
    bundle = build_demo_bundle(seed=42)
    orchestrator = InvestigationOrchestrator()
    result = orchestrator.run(
        incident="Churn model recall dropped in the current production population.",
        reference=bundle.reference,
        current=bundle.current,
        labels_available=True,
        y_reference=bundle.y_reference,
        y_current=bundle.y_current,
        predictions_reference=bundle.pred_reference,
        predictions_current=bundle.pred_current,
    )
    print(result.to_pretty_json())


def main() -> None:
    parser = argparse.ArgumentParser(description="Agentic ML Investigator")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("demo")
    args = parser.parse_args()
    if args.command == "demo":
        run_demo()

if __name__ == "__main__":
    main()
