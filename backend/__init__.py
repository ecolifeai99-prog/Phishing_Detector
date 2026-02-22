"""Phishing detection backend — modular, interpretable, extensible."""

from backend.preprocessing import TextPreprocessor
from backend.detection_engine import PhishingDetectionEngine
from backend.intent_analysis import IntentAnalyzer
from backend.vulnerability_detection import VulnerabilityDetector
from backend.explainability import ExplainabilityEngine
from backend.pipeline import DetectionPipeline

__all__ = [
    "TextPreprocessor",
    "PhishingDetectionEngine",
    "IntentAnalyzer",
    "VulnerabilityDetector",
    "ExplainabilityEngine",
    "DetectionPipeline",
]
