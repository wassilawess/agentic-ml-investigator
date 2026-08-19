# Demo Runbook

## 1. Install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
```

## 2. Run the deterministic demo

```bash
python -m app.cli demo
```

Look for:
- a material PSI signal
- prediction-rate shift
- an investigation report
- `status: awaiting_approval`
- `targeted_experiment` added to the executed stages

## 3. Start the API

```bash
uvicorn app.main:app --reload
```

Open `http://localhost:8000/docs`.

## 4. Create an investigation

Use `POST /api/v1/investigations` with:

```json
{
  "incident": "Churn model recall dropped in the current production population.",
  "labels_available": true
}
```

## 5. Approve remediation

Use `POST /api/v1/investigations/{id}/approve-remediation`:

```json
{
  "approved": true,
  "reviewer": "Wassila Benhenia",
  "reason": "Approve candidate retraining for validation; deployment remains manual."
}
```

The resulting status is `completed` with `approved_and_scheduled` remediation. The system does not deploy a model.
