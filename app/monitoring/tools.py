from __future__ import annotations
import uuid
import numpy as np
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score

def _evidence(kind, source, finding, metric=None, value=None, severity="info", supports=None):
    return {"evidence_id": f"{kind}-{uuid.uuid4().hex[:8]}", "kind": kind, "source": source, "finding": finding, "metric": metric, "value": value, "severity": severity, "supports": supports or []}

def _psi(ref, cur, bins=10):
    ref = np.asarray(ref, dtype=float); cur = np.asarray(cur, dtype=float)
    edges = np.unique(np.quantile(ref, np.linspace(0, 1, bins + 1)))
    if len(edges) < 3: return 0.0
    r = np.histogram(ref, bins=edges)[0] / max(len(ref),1)
    c = np.histogram(cur, bins=edges)[0] / max(len(cur),1)
    r = np.clip(r, 1e-6, None); c = np.clip(c, 1e-6, None)
    return float(np.sum((c-r)*np.log(c/r)))

def data_quality(reference, current, **_) -> dict:
    ref_missing = float(reference.isna().mean().mean())
    cur_missing = float(current.isna().mean().mean())
    delta = cur_missing - ref_missing
    sev = "high" if delta > 0.02 else "info"
    return {"missing_rate_reference": ref_missing, "missing_rate_current": cur_missing, "missing_rate_delta": delta, "evidence": [_evidence("data_quality", "data_quality_tool", f"Current missingness changed by {delta:.3%} versus reference.", "missing_rate_delta", delta, sev)]}

def feature_drift(reference, current, **_) -> dict:
    features = [c for c in reference.columns if np.issubdtype(reference[c].dtype, np.number)]
    psi = {c: _psi(reference[c].dropna(), current[c].dropna()) for c in features}
    max_psi = max(psi.values()) if psi else 0.0
    worst = max(psi, key=psi.get) if psi else None
    sev = "high" if max_psi >= 0.2 else ("medium" if max_psi >= 0.1 else "info")
    return {"psi_by_feature": psi, "max_psi": max_psi, "worst_feature": worst, "evidence": [_evidence("feature_drift", "feature_drift_tool", f"Maximum PSI is {max_psi:.3f} on {worst}.", "max_psi", max_psi, sev)]}

def prediction_drift(reference, current, predictions_reference=None, predictions_current=None, **_) -> dict:
    pr = np.asarray(predictions_reference); pc = np.asarray(predictions_current)
    delta = float(pc.mean() - pr.mean())
    sev = "high" if abs(delta) >= 0.05 else "info"
    return {"prediction_rate_reference": float(pr.mean()), "prediction_rate_current": float(pc.mean()), "prediction_rate_delta": delta, "evidence": [_evidence("prediction_drift", "prediction_drift_tool", f"Positive prediction-rate shift is {delta:.3%}.", "prediction_rate_delta", delta, sev)]}

def performance_diagnostics(y_reference=None, y_current=None, predictions_reference=None, predictions_current=None, **_) -> dict:
    yr, yc = np.asarray(y_reference), np.asarray(y_current)
    pr, pc = np.asarray(predictions_reference), np.asarray(predictions_current)
    f1r, f1c = f1_score(yr, pr, zero_division=0), f1_score(yc, pc, zero_division=0)
    rr, rc = recall_score(yr, pr, zero_division=0), recall_score(yc, pc, zero_division=0)
    ar, ac = accuracy_score(yr, pr), accuracy_score(yc, pc)
    delta = float(f1c-f1r)
    sev = "high" if delta <= -0.05 else "info"
    return {"reference": {"accuracy": ar, "recall": rr, "f1": f1r}, "current": {"accuracy": ac, "recall": rc, "f1": f1c}, "f1_delta": delta, "evidence": [_evidence("performance", "performance_tool", f"Current F1 changed by {delta:.3f}.", "f1_delta", delta, sev)]}

def targeted_experiment(reference, current, y_reference=None, y_current=None, **_) -> dict:
    # A targeted, deterministic experiment: retrain on current data and estimate whether drift-aligned features recover F1.
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.impute import SimpleImputer
    from sklearn.metrics import f1_score
    model = make_pipeline(SimpleImputer(), StandardScaler(), LogisticRegression(max_iter=300, random_state=42))
    model.fit(current, y_current)
    candidate = model.predict(current)
    f1 = float(f1_score(y_current, candidate, zero_division=0))
    return {"candidate_current_f1": f1, "evidence": [_evidence("experiment", "targeted_experiment", f"A current-data retraining candidate achieved F1={f1:.3f}; this tests whether population shift is contributing to degradation.", "candidate_current_f1", f1, "medium", ["feature_drift", "performance"])]}
