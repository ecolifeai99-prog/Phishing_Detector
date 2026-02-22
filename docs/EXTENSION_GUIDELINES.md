# Extension Guidelines

## Adding Custom Keywords or Patterns

- **Detection engine**: Use `engine.add_keywords({"custom", "words"})` or extend `PHISHING_KEYWORDS` / `SUSPICIOUS_PATTERNS` in `backend/detection_engine.py`.
- **Intent**: Add keyword sets and regex lists in `backend/intent_analysis.py` for new or existing intent categories.
- **Vulnerability**: Add phrases to the trigger sets in `backend/vulnerability_detection.py` (`URGENCY_PHRASES`, `FEAR_PHRASES`, etc.).

## Integrating an ML Model

1. **Train or load** your model elsewhere (e.g. sklearn, TensorFlow) and expose a function:
   - Input: raw email string.
   - Output: float in [0, 1] (phishing probability).

2. **Inject** into the detection engine when building the pipeline:

   ```python
   def my_ml_predict(text: str) -> float:
       # vectorize text, run model, return probability
       return 0.0  # placeholder

   detector = PhishingDetectionEngine(ml_predict_fn=my_ml_predict)
   pipeline = DetectionPipeline(detector=detector)
   ```

3. **Blending**: The engine combines rule score and ML score (e.g. 60% rule, 40% ML). Adjust weights in `PhishingDetectionEngine.detect()` if needed.

## Adding a New Intent or Trigger

- **New intent**: In `backend/intent_analysis.py`, add an enum value to `PhishingIntent`, define keyword set and patterns, and add corresponding scoring in `analyze()`.
- **New psychological trigger**: In `backend/vulnerability_detection.py`, add a `PsychologicalTrigger` value and a phrase set, then include it in the loop in `analyze()`.

## Dataset Integration (Phase 2)

- **Loading**: Read from CSV/JSON (e.g. `data/sample_emails.json`) and map fields to `label` and text (e.g. `subject + " " + body`).
- **Train/test**: Split by label; use preprocessor to normalize text before feeding to an ML trainer or evaluator.
- **Metrics**: Compute accuracy, precision, recall, F1 on the detection engine (and optional ML) output vs. ground truth.

## API Extensions

- New routes can be added in `app.py`.
- Keep the same `ExplainableOutput` shape for consistency; optional fields (e.g. `ml_score`) are already supported in the JSON response and dashboard.
