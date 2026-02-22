# Phishing Detector — Architecture Overview

## Purpose

The system detects phishing emails in real time, identifies attacker intent and psychological manipulation indicators, and provides explainable output. It prioritizes **interpretability**, **modularity**, and **extensibility**.

## High-Level Flow

```
Raw email text
    → Text Preprocessing (validate, normalize, remove URLs)
    → Phishing Detection Engine (rule-based + optional ML)
    → Intent Analysis (credential, financial, malware, brand)
    → Vulnerability Detection (urgency, authority, fear, greed)
    → Explainability Engine (single human-readable result)
    → API / Dashboard
```

## Backend Modules

### 1. Text Preprocessing (`backend/preprocessing.py`)

- **Input validation**: type, non-empty, min/max length.
- **Normalization**: lowercasing, URL removal, special character removal, whitespace collapse.
- **Output**: `PreprocessResult` with `original`, `normalized`, `removed_urls`, `valid`, and optional `error`.

All downstream modules consume `PreprocessResult` so preprocessing is consistent and centralized.

### 2. Phishing Detection Engine (`backend/detection_engine.py`)

- **Rule-based baseline**: keyword set + regex patterns; each match contributes to a score.
- **Aggregation**: total rule score (capped at 1.0); optional ML score can be blended via `ml_predict_fn`.
- **Expandable**: inject a callable `ml_predict_fn(text) -> float` for future ML models; engine combines rule + ML confidence.
- **Output**: `DetectionResult` — `is_phishing`, `confidence`, `rule_matches`, optional `ml_score`.

### 3. Intent Analysis (`backend/intent_analysis.py`)

- **Classes**: Credential Harvesting, Financial Fraud, Malware Delivery, Brand Impersonation, Unknown.
- **Method**: keyword + pattern scoring per intent; primary intent = highest score above threshold.
- **Output**: `IntentResult` — `intent`, `confidence`, `evidence` (matched phrases).

### 4. Human Vulnerability Detection (`backend/vulnerability_detection.py`)

- **Triggers**: Urgency, Authority, Fear, Greed.
- **Method**: phrase sets per trigger; count matches and compute confidence.
- **Output**: `VulnerabilityResult` — list of `TriggerMatch` (trigger, confidence, phrases).

### 5. Explainability Engine (`backend/explainability.py`)

- **Input**: `DetectionResult`, `IntentResult`, `VulnerabilityResult` (and validation/error state).
- **Output**: Single `ExplainableOutput` with classification, confidence, intent, intent_evidence, trigger_indicators, rule_highlights, and a short **reason_summary** in plain language.

### 6. Pipeline (`backend/pipeline.py`)

- **Single entry point**: `DetectionPipeline.run(raw_email_text) -> ExplainableOutput`.
- Composes preprocessor, detector, intent analyzer, vulnerability detector, and explainer.
- Handles invalid input and passes through error state to explainability.

## Frontend

- **Flask** serves a single-page dashboard (`/`) and an **API** (`POST /analyze`).
- **Dashboard**: email textarea, “Analyze” button, sample buttons (phishing / legitimate), and real-time result display with classification, intent, triggers, rule highlights, and summary.
- **API**: accepts JSON `{ "email_text": "..." }` or form body; returns JSON matching `ExplainableOutput` fields.

## Data & Evaluation (Phase 2)

- **Sample data**: `data/sample_emails.json` for demo and future train/test use.
- **Future**: integration of public phishing datasets, train/test split, and metrics (accuracy, precision, recall, F1) as per project scope.

## Non-Functional Notes

- **Modular**: each backend component is a separate module with clear inputs/outputs.
- **Extensible**: ML can be added via `PhishingDetectionEngine(ml_predict_fn=...)` without changing the rest of the pipeline.
- **Lightweight**: no heavy ML by default; rule-based only for fast, low-overhead deployment.
- **Interpretable**: every decision is explained via rule_highlights, trigger_indicators, and reason_summary.
