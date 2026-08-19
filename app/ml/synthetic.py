from __future__ import annotations
from dataclasses import dataclass
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer

@dataclass
class DemoBundle:
    reference: pd.DataFrame
    current: pd.DataFrame
    y_reference: np.ndarray
    y_current: np.ndarray
    pred_reference: np.ndarray
    pred_current: np.ndarray

def _make_frame(n, rng, shifted=False):
    age = rng.normal(43, 11, n)
    tenure = np.clip(rng.normal(30, 14, n), 1, 72)
    spend = rng.normal(68 if not shifted else 82, 18, n)
    support = rng.poisson(2.0 if not shifted else 4.0, n).astype(float)
    contract = rng.binomial(1, 0.58 if not shifted else 0.45, n)
    df = pd.DataFrame({"age": age, "tenure_months": tenure, "monthly_spend": spend, "support_calls": support, "annual_contract": contract})
    return df

def _label(df, rng):
    z = (
        -2.4 + 0.035*(df["monthly_spend"]-65) + 0.42*df["support_calls"]
        - 0.018*df["tenure_months"] - 0.7*df["annual_contract"] + 0.01*(df["age"]-40)
    )
    p = 1/(1+np.exp(-z))
    return rng.binomial(1, p)

def build_demo_bundle(seed=42, reference_rows=2000, current_rows=2000):
    rng = np.random.default_rng(seed)
    ref = _make_frame(reference_rows, rng, False); cur = _make_frame(current_rows, rng, True)
    yr = _label(ref, rng); yc = _label(cur, rng)
    model = make_pipeline(SimpleImputer(), StandardScaler(), LogisticRegression(max_iter=300, random_state=42))
    model.fit(ref, yr)
    pr = model.predict(ref); pc = model.predict(cur)
    # add deterministic missingness to current data to make quality monitoring meaningful
    cur.loc[cur.index[:40], "support_calls"] = np.nan
    pc = model.predict(cur)
    return DemoBundle(ref, cur, yr, yc, pr, pc)
