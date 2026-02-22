# Module Descriptions

## Backend

| Module | File | Responsibility |
|--------|------|----------------|
| **Text Preprocessing** | `backend/preprocessing.py` | Validate input; lowercase; remove URLs and special characters; normalize whitespace. Produces `PreprocessResult`. |
| **Phishing Detection Engine** | `backend/detection_engine.py` | Rule-based detection (keywords + patterns); optional ML via `ml_predict_fn`. Produces `DetectionResult`. |
| **ML model** | `backend/ml_model.py` | TF-IDF + LogisticRegression; `fit()`/`predict_proba()`/`save()`/`load()`. Used by detection engine when model is trained. |
| **Intent Analysis** | `backend/intent_analysis.py` | Classify intent: Credential Harvesting, Financial Fraud, Malware Delivery, Brand Impersonation. Produces `IntentResult`. |
| **Vulnerability Detection** | `backend/vulnerability_detection.py` | Detect psychological triggers: Urgency, Authority, Fear, Greed. Produces `VulnerabilityResult`. |
| **Explainability Engine** | `backend/explainability.py` | Build single explainable output: classification, intent, triggers, rule highlights, reason summary. Produces `ExplainableOutput`. |
| **Pipeline** | `backend/pipeline.py` | Orchestrates all steps; single entry point `run(raw_email_text)`. |

## Frontend

| Component | Path | Responsibility |
|-----------|------|----------------|
| **Flask app** | `app.py` | Routes `/`, `/analyze`, `/health`; instantiates pipeline; returns HTML or JSON. |
| **Dashboard** | `templates/index.html`, `base.html` | Email input form, sample buttons, result area. |
| **Styles** | `static/css/style.css` | Dashboard layout, cards, indicators, colors. |
| **Scripts** | `static/js/app.js` | Form submit, fetch `/analyze`, render classification, intent, triggers, rules, summary. |

## Config & Data

| Item | Path | Purpose |
|------|------|--------|
| **Config** | `config.py` | `MAX_EMAIL_LENGTH`, `MIN_EMAIL_LENGTH`, paths. |
| **Sample dataset** | `data/sample_emails.json` | Demo and Phase 2 train/test samples (label, subject, body). |
