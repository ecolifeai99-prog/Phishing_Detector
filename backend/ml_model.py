"""
ML model for phishing detection.

TF-IDF + Logistic Regression. Train with scripts/train_model.py,
then load in app for ml_predict_fn integration.
"""
from pathlib import Path
from typing import Optional

# Optional imports so the app runs without sklearn until model is trained
try:
    import joblib
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    HAS_SKLEARN = True
except ImportError:
    HAS_SKLEARN = False
    joblib = None
    TfidfVectorizer = None
    LogisticRegression = None
    Pipeline = None

from backend.preprocessing import TextPreprocessor


# Default paths relative to project root
DEFAULT_MODEL_DIR = Path(__file__).resolve().parent.parent / "data" / "models"
DEFAULT_MODEL_FILE = "phishing_model.joblib"


class PhishingMLModel:
    """
    Wraps a TF-IDF + LogisticRegression pipeline.
    Expects raw email text; preprocesses with TextPreprocessor.normalize then predicts.
    predict_proba(text) returns P(phishing) in [0, 1].
    """

    def __init__(
        self,
        vectorizer: Optional["TfidfVectorizer"] = None,
        classifier: Optional["LogisticRegression"] = None,
        preprocessor: Optional[TextPreprocessor] = None,
    ):
        if not HAS_SKLEARN:
            raise RuntimeError("scikit-learn is required. Install with: pip install scikit-learn")
        self.preprocessor = preprocessor or TextPreprocessor()
        self._pipeline: Optional[Pipeline] = None
        self._vectorizer = vectorizer
        self._classifier = classifier
        if vectorizer is not None and classifier is not None:
            self._pipeline = Pipeline([
                ("tfidf", vectorizer),
                ("clf", classifier),
            ])

    def fit(self, texts: list[str], labels: list[int]) -> "PhishingMLModel":
        """Train on preprocessed text. labels: 1 = phishing, 0 = legitimate."""
        if not HAS_SKLEARN:
            raise RuntimeError("scikit-learn is required")
        normalized = [self.preprocessor.normalize(t) for t in texts]
        self._vectorizer = TfidfVectorizer(
            max_features=12_000,
            ngram_range=(1, 2),
            min_df=2,
            max_df=0.95,
            sublinear_tf=True,
        )
        self._classifier = LogisticRegression(
            max_iter=500,
            class_weight="balanced",
            random_state=42,
            C=0.5,
        )
        self._pipeline = Pipeline([
            ("tfidf", self._vectorizer),
            ("clf", self._classifier),
        ])
        self._pipeline.fit(normalized, labels)
        return self

    def predict_proba(self, raw_text: str) -> float:
        """
        Return P(phishing) in [0, 1]. Uses normalized text internally.
        """
        if self._pipeline is None:
            return 0.0
        normalized = self.preprocessor.normalize(raw_text)
        if not normalized.strip():
            return 0.0
        # pipeline.predict_proba returns (n_samples, n_classes); class 1 = phishing
        probs = self._pipeline.predict_proba([normalized])[0]
        # index 1 = positive class (phishing) if pipeline was fit with 0/1
        if probs.shape[0] == 2:
            return float(probs[1])
        return float(probs[0])

    def predict(self, raw_text: str) -> int:
        """Return 1 (phishing) or 0 (legitimate)."""
        return 1 if self.predict_proba(raw_text) >= 0.5 else 0

    def save(self, path: Optional[Path] = None) -> Path:
        """Save pipeline and preprocessor config to a single joblib file."""
        path = path or (DEFAULT_MODEL_DIR / DEFAULT_MODEL_FILE)
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "pipeline": self._pipeline,
            "preprocessor_max_length": self.preprocessor.max_length,
            "preprocessor_min_length": self.preprocessor.min_length,
        }
        joblib.dump(payload, path)
        return path

    @classmethod
    def load(cls, path: Optional[Path] = None) -> "PhishingMLModel":
        """Load from joblib file. Returns model that can be used as ml_predict_fn source."""
        path = path or (DEFAULT_MODEL_DIR / DEFAULT_MODEL_FILE)
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"Model file not found: {path}")
        payload = joblib.load(path)
        pipeline = payload.get("pipeline")
        if pipeline is None:
            raise ValueError("Invalid model file: missing pipeline")
        preprocessor = TextPreprocessor(
            max_length=payload.get("preprocessor_max_length", 100_000),
            min_length=payload.get("preprocessor_min_length", 1),
        )
        obj = cls(preprocessor=preprocessor)
        obj._pipeline = pipeline
        obj._vectorizer = pipeline.named_steps.get("tfidf")
        obj._classifier = pipeline.named_steps.get("clf")
        return obj


def create_predict_fn(model_path: Optional[Path] = None):
    """
    Load the trained model and return a callable(raw_text) -> float
    suitable for PhishingDetectionEngine(ml_predict_fn=...).
    Returns None if model file is missing or load fails.
    """
    path = model_path or (DEFAULT_MODEL_DIR / DEFAULT_MODEL_FILE)
    path = Path(path)
    if not path.exists() or not HAS_SKLEARN:
        return None
    try:
        model = PhishingMLModel.load(path)
        return model.predict_proba
    except Exception:
        return None
