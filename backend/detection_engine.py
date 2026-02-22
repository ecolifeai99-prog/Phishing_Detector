"""
Phishing Detection Engine.

Rule-based baseline: keyword and pattern analysis.
Expandable interface for ML model integration.
"""
import re
from dataclasses import dataclass, field
from typing import Callable, Optional

from backend.preprocessing import PreprocessResult


@dataclass
class RuleMatch:
    """Single rule or pattern match."""

    rule_id: str
    description: str
    matched_text: str
    score: float


@dataclass
class DetectionResult:
    """Output of the detection engine."""

    is_phishing: bool
    confidence: float  # 0.0–1.0
    rule_matches: list[RuleMatch] = field(default_factory=list)
    ml_score: Optional[float] = None  # For future ML integration


# Baseline keyword sets (lowercase)
PHISHING_KEYWORDS = {
    "verify", "account", "suspend", "confirm", "password", "login", "click here",
    "urgent", "immediately", "action required", "verify your identity", "suspended",
    "win", "winner", "prize", "congratulations", "claim", "free", "click below",
    "bank", "paypal", "irs", "tax", "refund", "wire", "transfer", "secure",
    "update", "expire", "limited time", "act now", "dear customer", "dear user",
    "unusual activity", "suspicious", "locked", "unlock", "restore", "recover",
    "credentials", "ssn", "social security", "credit card", "cvv", "routing",
    "attachment", "invoice", "document", "shipping", "tracking", "delivery",
    "microsoft", "apple", "amazon", "netflix", "fedex", "ups", "irs", "support",
}

# Suspicious patterns (regex, applied to normalized text)
SUSPICIOUS_PATTERNS = [
    (r"\b(verify|confirm|update)\s+(your|the)\s+(account|password|info)\b", "account_verify"),
    (r"\b(click|press)\s+(here|below|link)\b", "click_here"),
    (r"\b(urgent|immediate|asap|right away)\b", "urgency"),
    (r"\b(wire|transfer)\s+(money|funds)\b", "wire_transfer"),
    (r"\b(won|winner|prize|claim)\s+(your|the)\b", "prize_claim"),
    (r"\b(dear)\s+(customer|user|member|valued)\b", "generic_greeting"),
    (r"\b(account|profile)\s+(suspended|locked|disabled)\b", "account_threat"),
    (r"\b(click|open)\s+(the)\s+(attachment|file|document)\b", "attachment_urging"),
]


class PhishingDetectionEngine:
    """
    Rule-based phishing detector with expandable interface for ML.
    """

    def __init__(
        self,
        keyword_weight: float = 0.15,
        pattern_weight: float = 0.25,
        threshold: float = 0.35,
        ml_predict_fn: Optional[Callable[[str], float]] = None,
    ):
        self.keyword_weight = keyword_weight
        self.pattern_weight = pattern_weight
        self.threshold = threshold
        self.ml_predict_fn = ml_predict_fn
        self._keywords = PHISHING_KEYWORDS
        self._patterns = SUSPICIOUS_PATTERNS

    def add_keywords(self, keywords: set[str]) -> None:
        """Extend keyword set for custom rules."""
        self._keywords = self._keywords | {k.lower() for k in keywords}

    def analyze_keywords(self, normalized_text: str) -> list[RuleMatch]:
        """Find matching phishing keywords."""
        words = set(re.findall(r"\b\w+\b", normalized_text.lower()))
        matches = []
        for w in words:
            if w in self._keywords:
                matches.append(
                    RuleMatch(
                        rule_id="keyword",
                        description=f"Phishing-related keyword: '{w}'",
                        matched_text=w,
                        score=self.keyword_weight,
                    )
                )
        return matches

    def analyze_patterns(self, normalized_text: str) -> list[RuleMatch]:
        """Find suspicious phrase patterns."""
        matches = []
        for pattern, rule_id in self._patterns:
            for m in re.finditer(pattern, normalized_text, re.IGNORECASE):
                matches.append(
                    RuleMatch(
                        rule_id=rule_id,
                        description=f"Pattern match: '{m.group(0)}'",
                        matched_text=m.group(0),
                        score=self.pattern_weight,
                    )
                )
        return matches

    def detect(self, preprocess_result: PreprocessResult) -> DetectionResult:
        """
        Run rule-based (and optional ML) detection on preprocessed text.
        """
        if not preprocess_result.valid:
            return DetectionResult(
                is_phishing=False,
                confidence=0.0,
                rule_matches=[],
            )
        text = preprocess_result.normalized
        if not text:
            return DetectionResult(is_phishing=False, confidence=0.0, rule_matches=[])

        keyword_matches = self.analyze_keywords(text)
        pattern_matches = self.analyze_patterns(text)
        all_matches = keyword_matches + pattern_matches

        # Aggregate score (cap at 1.0)
        rule_score = min(1.0, sum(m.score for m in all_matches))
        ml_score = None
        if self.ml_predict_fn:
            try:
                ml_score = self.ml_predict_fn(preprocess_result.original)
                ml_score = max(0.0, min(1.0, float(ml_score)))
            except Exception:
                pass
        if ml_score is not None:
            confidence = 0.6 * rule_score + 0.4 * ml_score
        else:
            confidence = rule_score

        is_phishing = confidence >= self.threshold
        return DetectionResult(
            is_phishing=is_phishing,
            confidence=round(confidence, 4),
            rule_matches=all_matches,
            ml_score=ml_score,
        )
