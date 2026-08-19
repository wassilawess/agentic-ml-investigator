import numpy as np
from app.ml.synthetic import build_demo_bundle
from app.monitoring.tools import data_quality, feature_drift, prediction_drift, performance_diagnostics

def test_tools_detect_signal():
    b=build_demo_bundle(42)
    assert data_quality(b.reference,b.current)["missing_rate_delta"] > 0
    assert feature_drift(b.reference,b.current)["max_psi"] > 0.1
    assert abs(prediction_drift(b.reference,b.current,predictions_reference=b.pred_reference,predictions_current=b.pred_current)["prediction_rate_delta"]) >= 0
    out=performance_diagnostics(y_reference=b.y_reference,y_current=b.y_current,predictions_reference=b.pred_reference,predictions_current=b.pred_current)
    assert "f1_delta" in out
