"""
Phishing Email Detection — Flask application.

Web dashboard for real-time phishing detection with explainable results.
"""
import sys
from pathlib import Path

# Ensure project root is on path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from flask import Flask, render_template, request, jsonify
from backend.pipeline import DetectionPipeline
from backend.detection_engine import PhishingDetectionEngine
from backend.explainability import ExplainableOutput
import config

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = config.MAX_EMAIL_LENGTH

# Load ML model if available (trained with scripts/train_model.py)
_ml_predict_fn = None
try:
    from backend.ml_model import create_predict_fn
    _ml_predict_fn = create_predict_fn()
except Exception:
    pass
detector = PhishingDetectionEngine(ml_predict_fn=_ml_predict_fn)
pipeline = DetectionPipeline(detector=detector)


def _result_to_dict(r: ExplainableOutput) -> dict:
    """Convert ExplainableOutput to JSON-serializable dict."""
    out = {
        "classification": r.classification,
        "confidence": r.confidence,
        "intent": r.intent,
        "intent_confidence": r.intent_confidence,
        "intent_evidence": r.intent_evidence,
        "trigger_indicators": r.trigger_indicators,
        "rule_highlights": r.rule_highlights,
        "reason_summary": r.reason_summary,
        "valid_input": r.valid_input,
        "error_message": r.error_message,
    }
    if r.ml_score is not None:
        out["ml_score"] = r.ml_score
    return out


@app.route("/")
def index():
    """Dashboard home with email input form."""
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    """
    Accept raw email text (form or JSON), run pipeline, return explainable result.
    """
    text = None
    if request.is_json:
        data = request.get_json(silent=True) or {}
        text = data.get("email_text") or data.get("text")
    else:
        text = request.form.get("email_text") or request.form.get("text")
    if not text or not isinstance(text, str):
        return jsonify({
            "valid_input": False,
            "error_message": "No email text provided.",
            "classification": "Unknown",
            "confidence": 0.0,
            "intent": "Unknown",
            "intent_confidence": 0.0,
            "intent_evidence": [],
            "trigger_indicators": [],
            "rule_highlights": [],
            "reason_summary": "No input provided.",
        }), 400
    result = pipeline.run(text)
    return jsonify(_result_to_dict(result))


@app.route("/health")
def health():
    """Health check for deployment."""
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
