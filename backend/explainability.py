"""
Explainability Engine.

Generates human-readable explanation: classification result,
detected intent, trigger indicators, reason summary.
"""
from dataclasses import dataclass, field

from backend.detection_engine import DetectionResult, RuleMatch
from backend.intent_analysis import IntentResult, PhishingIntent
from backend.vulnerability_detection import VulnerabilityResult, TriggerMatch


@dataclass
class ExplainableOutput:
    """Full explainable detection output for API/UI."""

    classification: str  # "Phishing" | "Legitimate"
    confidence: float
    intent: str
    intent_confidence: float
    intent_evidence: list[str] = field(default_factory=list)
    trigger_indicators: list[dict] = field(default_factory=list)  # [{trigger, confidence, phrases}]
    rule_highlights: list[dict] = field(default_factory=list)  # [{rule_id, description, matched_text}]
    reason_summary: str = ""
    valid_input: bool = True
    error_message: str | None = None
    ml_score: float | None = None  # P(phishing) from ML model when available


class ExplainabilityEngine:
    """Turn detection, intent, and vulnerability results into one explainable output."""

    def generate(
        self,
        detection: DetectionResult,
        intent: IntentResult,
        vulnerability: VulnerabilityResult,
        valid_input: bool = True,
        error_message: str | None = None,
    ) -> ExplainableOutput:
        """
        Build a single explainable result for display.
        """
        if not valid_input and error_message:
            return ExplainableOutput(
                classification="Unknown",
                confidence=0.0,
                intent=PhishingIntent.UNKNOWN.value,
                intent_confidence=0.0,
                reason_summary="Input could not be processed.",
                valid_input=False,
                error_message=error_message,
            )

        classification = "Phishing" if detection.is_phishing else "Legitimate"
        trigger_indicators = [
            {
                "trigger": t.trigger.value,
                "confidence": t.confidence,
                "phrases": t.phrases,
            }
            for t in vulnerability.triggers
        ]
        rule_highlights = [
            {
                "rule_id": m.rule_id,
                "description": m.description,
                "matched_text": m.matched_text,
            }
            for m in detection.rule_matches
        ]
        reason_summary = self._build_summary(
            detection, intent, vulnerability, classification
        )
        return ExplainableOutput(
            classification=classification,
            confidence=detection.confidence,
            intent=intent.intent.value,
            intent_confidence=intent.confidence,
            intent_evidence=intent.evidence,
            trigger_indicators=trigger_indicators,
            rule_highlights=rule_highlights,
            reason_summary=reason_summary,
            valid_input=True,
            ml_score=detection.ml_score,
        )

    def _build_summary(
        self,
        detection: DetectionResult,
        intent: IntentResult,
        vulnerability: VulnerabilityResult,
        classification: str,
    ) -> str:
        """Human-readable one-paragraph reason summary."""
        parts = []
        if classification == "Phishing":
            parts.append(
                f"The email was classified as phishing with {detection.confidence:.0%} confidence."
            )
            if detection.rule_matches:
                parts.append(
                    f" {len(detection.rule_matches)} rule(s) matched (keywords or suspicious patterns)."
                )
            if intent.intent != PhishingIntent.UNKNOWN:
                parts.append(
                    f" Detected intent: {intent.intent.value} (confidence {intent.confidence:.0%})."
                )
            if vulnerability.triggers:
                trigger_names = [t.trigger.value for t in vulnerability.triggers]
                parts.append(f" Psychological triggers: {', '.join(trigger_names)}.")
        else:
            parts.append(
                "The email was classified as legitimate. Few or no phishing indicators were found."
            )
        return "".join(parts).strip()
