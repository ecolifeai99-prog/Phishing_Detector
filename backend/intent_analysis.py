"""
Intent Analysis Module.

Classifies phishing intent: Credential Harvesting, Financial Fraud,
Malware Delivery, Brand Impersonation.
"""
import re
from dataclasses import dataclass
from enum import Enum

from backend.preprocessing import PreprocessResult


class PhishingIntent(str, Enum):
    CREDENTIAL_HARVESTING = "Credential Harvesting"
    FINANCIAL_FRAUD = "Financial Fraud"
    MALWARE_DELIVERY = "Malware Delivery"
    BRAND_IMPERSONATION = "Brand Impersonation"
    UNKNOWN = "Unknown"


@dataclass
class IntentResult:
    """Detected intent with confidence and evidence."""

    intent: PhishingIntent
    confidence: float
    evidence: list[str]


# Intent-specific keyword/pattern sets
CREDENTIAL_KEYWORDS = {
    "password", "login", "sign in", "credentials", "username", "account access",
    "verify identity", "confirm identity", "reset password", "change password",
    "unlock account", "suspended account", "expired", "recover account",
    "two factor", "2fa", "otp", "verification code", "authenticate",
}
CREDENTIAL_PATTERNS = [
    r"click\s+(here|below)\s+to\s+(log\s+in|sign\s+in|verify)",
    r"(reset|change|update)\s+(your\s+)?password",
    r"verify\s+(your\s+)?(account|identity|email)",
]

FINANCIAL_KEYWORDS = {
    "wire", "transfer", "refund", "tax", "irs", "bank", "paypal", "payment",
    "invoice", "overdue", "bill", "credit card", "routing", "account number",
    "ssn", "social security", "cvv", "funds", "money", "prize", "claim",
    "winner", "lottery", "inheritance", "urgent payment",
}
FINANCIAL_PATTERNS = [
    r"wire\s+(transfer|money|funds)",
    r"(refund|payment)\s+(of|for)\s+\$",
    r"tax\s+(refund|authority|notice)",
    r"(claim|win)\s+(your\s+)?(prize|refund|money)",
]

MALWARE_KEYWORDS = {
    "attachment", "document", "invoice", "scan", "open file", "download",
    "install", "update", "patch", "security update", "click to open",
    "enclosed", "attached", "see attached", "document attached",
}
MALWARE_PATTERNS = [
    r"open\s+(the\s+)?(attachment|file|document)",
    r"(click|double-click)\s+to\s+(open|download|install)",
    r"(see|find)\s+(the\s+)?(attached|enclosed)\s+(file|document)",
]

BRAND_KEYWORDS = {
    "microsoft", "apple", "google", "amazon", "netflix", "fedex", "ups",
    "irs", "paypal", "chase", "bank of america", "support", "customer service",
    "security team", "account team", "billing department",
}
BRAND_PATTERNS = [
    r"(microsoft|apple|google|amazon|netflix)\s+(support|team|security)",
    r"(dear)\s+(customer|valued\s+customer|member)",
]


class IntentAnalyzer:
    """Classify attacker intent from email content."""

    def __init__(self):
        self._cred_kw = CREDENTIAL_KEYWORDS
        self._cred_pat = [re.compile(p, re.I) for p in CREDENTIAL_PATTERNS]
        self._fin_kw = FINANCIAL_KEYWORDS
        self._fin_pat = [re.compile(p, re.I) for p in FINANCIAL_PATTERNS]
        self._mal_kw = MALWARE_KEYWORDS
        self._mal_pat = [re.compile(p, re.I) for p in MALWARE_PATTERNS]
        self._brand_kw = BRAND_KEYWORDS
        self._brand_pat = [re.compile(p, re.I) for p in BRAND_PATTERNS]

    def _score_keywords(self, text: str, keywords: set[str]) -> tuple[float, list[str]]:
        text_lower = text.lower()
        words = set(re.findall(r"\b\w+\b", text_lower))
        found = words & keywords
        score = min(1.0, len(found) * 0.2)
        return score, list(found)

    def _score_patterns(self, text: str, patterns: list) -> tuple[float, list[str]]:
        evidence = []
        for pat in patterns:
            for m in pat.finditer(text):
                evidence.append(m.group(0))
        score = min(1.0, len(evidence) * 0.3)
        return score, evidence

    def analyze(self, preprocess_result: PreprocessResult) -> IntentResult:
        """Determine primary intent from original + normalized text."""
        if not preprocess_result.valid:
            return IntentResult(PhishingIntent.UNKNOWN, 0.0, [])
        orig = preprocess_result.original
        norm = preprocess_result.normalized
        text = orig if len(orig) > len(norm) else norm

        scores: list[tuple[PhishingIntent, float, list[str]]] = []

        s1, e1 = self._score_keywords(text, self._cred_kw)
        s2, e2 = self._score_patterns(text, self._cred_pat)
        scores.append((PhishingIntent.CREDENTIAL_HARVESTING, s1 + s2, e1 + e2))

        s1, e1 = self._score_keywords(text, self._fin_kw)
        s2, e2 = self._score_patterns(text, self._fin_pat)
        scores.append((PhishingIntent.FINANCIAL_FRAUD, s1 + s2, e1 + e2))

        s1, e1 = self._score_keywords(text, self._mal_kw)
        s2, e2 = self._score_patterns(text, self._mal_pat)
        scores.append((PhishingIntent.MALWARE_DELIVERY, s1 + s2, e1 + e2))

        s1, e1 = self._score_keywords(text, self._brand_kw)
        s2, e2 = self._score_patterns(text, self._brand_pat)
        scores.append((PhishingIntent.BRAND_IMPERSONATION, s1 + s2, e1 + e2))

        scores.sort(key=lambda x: -x[1])
        intent, conf, evidence = scores[0]
        if conf < 0.15:
            intent = PhishingIntent.UNKNOWN
            evidence = []
        return IntentResult(
            intent=intent,
            confidence=round(min(1.0, conf), 4),
            evidence=evidence[:10],
        )
