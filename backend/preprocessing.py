"""
Text Preprocessing Module.

Handles: lowercasing, URL removal, special character removal,
whitespace normalization, and input validation.
"""
import re
from dataclasses import dataclass
from typing import Optional


@dataclass
class PreprocessResult:
    """Result of preprocessing with original and normalized text."""

    original: str
    normalized: str
    removed_urls: list[str]
    valid: bool
    error: Optional[str] = None


class TextPreprocessor:
    """Normalize and validate raw email text for analysis."""

    # URL pattern (http/https and common variants)
    URL_PATTERN = re.compile(
        r"https?://[^\s<>\"']+|www\.[^\s<>\"']+|"
        r"[a-zA-Z0-9][-a-zA-Z0-9]*\.[a-zA-Z]{2,}(?:/[^\s<>\"']*)?",
        re.IGNORECASE,
    )
    # Keep only letters, digits, and single spaces
    SPECIAL_CHARS = re.compile(r"[^a-z0-9\s]")
    WHITESPACE = re.compile(r"\s+")

    def __init__(
        self,
        max_length: int = 100_000,
        min_length: int = 1,
    ):
        self.max_length = max_length
        self.min_length = min_length

    def validate_input(self, text: str) -> tuple[bool, Optional[str]]:
        """
        Validate raw input.
        Returns (is_valid, error_message).
        """
        if not isinstance(text, str):
            return False, "Input must be a string"
        if not text.strip():
            return False, "Input cannot be empty"
        if len(text) > self.max_length:
            return False, f"Input exceeds maximum length ({self.max_length} characters)"
        if len(text.strip()) < self.min_length:
            return False, f"Input too short (minimum {self.min_length} character)"
        return True, None

    def remove_urls(self, text: str) -> tuple[str, list[str]]:
        """Remove URLs and return (text_without_urls, list_of_removed_urls)."""
        urls = self.URL_PATTERN.findall(text)
        cleaned = self.URL_PATTERN.sub(" ", text)
        return cleaned, urls

    def normalize(self, text: str) -> str:
        """
        Full normalization: lowercase, remove URLs, remove special chars,
        collapse whitespace, strip.
        """
        t = text.lower().strip()
        t, _ = self.remove_urls(t)
        t = self.SPECIAL_CHARS.sub(" ", t)
        t = self.WHITESPACE.sub(" ", t)
        return t.strip()

    def preprocess(self, text: str) -> PreprocessResult:
        """
        Validate, then preprocess. Returns PreprocessResult with
        original, normalized, removed_urls, valid, and optional error.
        """
        valid, err = self.validate_input(text)
        if not valid:
            return PreprocessResult(
                original=text[:500] + ("..." if len(text) > 500 else ""),
                normalized="",
                removed_urls=[],
                valid=False,
                error=err,
            )
        no_urls, removed_urls = self.remove_urls(text)
        normalized = no_urls.lower()
        normalized = self.SPECIAL_CHARS.sub(" ", normalized)
        normalized = self.WHITESPACE.sub(" ", normalized)
        normalized = normalized.strip()
        return PreprocessResult(
            original=text,
            normalized=normalized,
            removed_urls=removed_urls,
            valid=True,
        )
