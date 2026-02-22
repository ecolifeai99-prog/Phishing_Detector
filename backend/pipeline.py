"""
Detection Pipeline.

Orchestrates preprocessing, detection, intent, vulnerability, and explainability
into a single call for the web app.
"""
from backend.preprocessing import TextPreprocessor, PreprocessResult
from backend.detection_engine import PhishingDetectionEngine, DetectionResult
from backend.intent_analysis import IntentAnalyzer, IntentResult, PhishingIntent
from backend.vulnerability_detection import VulnerabilityDetector, VulnerabilityResult
from backend.explainability import ExplainabilityEngine, ExplainableOutput


class DetectionPipeline:
    """Single entry point for full phishing analysis."""

    def __init__(
        self,
        preprocessor: TextPreprocessor | None = None,
        detector: PhishingDetectionEngine | None = None,
        intent_analyzer: IntentAnalyzer | None = None,
        vulnerability_detector: VulnerabilityDetector | None = None,
        explainer: ExplainabilityEngine | None = None,
    ):
        self.preprocessor = preprocessor or TextPreprocessor()
        self.detector = detector or PhishingDetectionEngine()
        self.intent_analyzer = intent_analyzer or IntentAnalyzer()
        self.vulnerability_detector = vulnerability_detector or VulnerabilityDetector()
        self.explainer = explainer or ExplainabilityEngine()

    def run(self, raw_email_text: str) -> ExplainableOutput:
        """
        Process raw email and return explainable detection result.
        """
        preprocessed = self.preprocessor.preprocess(raw_email_text)
        if not preprocessed.valid:
            return self.explainer.generate(
                DetectionResult(is_phishing=False, confidence=0.0, rule_matches=[]),
                IntentResult(intent=PhishingIntent.UNKNOWN, confidence=0.0, evidence=[]),
                VulnerabilityResult(triggers=[]),
                valid_input=False,
                error_message=preprocessed.error,
            )
        detection = self.detector.detect(preprocessed)
        intent = self.intent_analyzer.analyze(preprocessed)
        vulnerability = self.vulnerability_detector.analyze(preprocessed)
        return self.explainer.generate(
            detection, intent, vulnerability, valid_input=True
        )
