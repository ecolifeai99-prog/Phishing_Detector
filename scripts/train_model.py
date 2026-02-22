"""
Train the phishing ML model on one or more CSV datasets.

Supports:
  - Phishing emails: https://www.kaggle.com/datasets/subhajournal/phishingemails
  - SMS Spam:       https://www.kaggle.com/datasets/uciml/sms-spam-collection-dataset

Usage:
  # Train on all CSVs in data/raw/ (phishing + SMS combined)
  python scripts/train_model.py

  # Train on specific files (combined)
  python scripts/train_model.py --data data/raw/phishing_emails.csv data/raw/spam.csv

  # Single file with explicit columns
  python scripts/train_model.py --data data/raw/file.csv --text-col "v2" --label-col "v1"
"""
import argparse
import sys
from pathlib import Path

# Project root on path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report

from backend.ml_model import PhishingMLModel, DEFAULT_MODEL_DIR, DEFAULT_MODEL_FILE


# Possible column names for text and label (order = priority)
# v2/v1 = SMS Spam Collection (UCI/Kaggle)
TEXT_COL_CANDIDATES = [
    "Email Text", "email", "Email", "Message", "message", "Text", "text", "v2",
    "body", "Body", "content", "Content", "email_body", "mail",
]
LABEL_COL_CANDIDATES = [
    "Label", "label", "Class", "class", "Category", "category", "v1",
    "Phishing", "phishing", "type", "Type", "target", "y",
]

# Values that mean "phishing/spam" (1); anything else = legitimate (0)
PHISHING_LABEL_VALUES = {
    1, "1", "phishing", "Phishing", "phish", "malicious", "spam", "Spam",
    "yes", "Yes", True, "true", "positive", 1.0,
}


def infer_columns(df: pd.DataFrame) -> tuple[str, str]:
    """Infer text and label column names from DataFrame."""
    cols = [c for c in df.columns]
    text_col = None
    for c in TEXT_COL_CANDIDATES:
        if c in cols:
            text_col = c
            break
    if not text_col:
        # Fallback: first column that looks like text (object and long)
        for c in cols:
            if df[c].dtype == object and df[c].astype(str).str.len().median() > 20:
                text_col = c
                break
    if not text_col:
        raise ValueError(f"Could not find text column. Tried: {TEXT_COL_CANDIDATES}. Columns: {cols}")

    label_col = None
    for c in LABEL_COL_CANDIDATES:
        if c in cols:
            label_col = c
            break
    if not label_col:
        # Fallback: last column or column named with 'label' in it
        for c in cols:
            if c != text_col and "label" in c.lower():
                label_col = c
                break
        if not label_col and len(cols) >= 2:
            label_col = [c for c in cols if c != text_col][-1]
    if not label_col:
        raise ValueError(f"Could not find label column. Columns: {cols}")

    return text_col, label_col


def normalize_labels(series: pd.Series) -> pd.Series:
    """Map label column to 0 (legitimate) and 1 (phishing)."""
    def to_binary(v):
        if pd.isna(v):
            return 0
        if v in PHISHING_LABEL_VALUES:
            return 1
        s = str(v).strip().lower()
        if s in ("1", "phishing", "phish", "malicious", "spam", "yes", "true", "positive"):
            return 1
        return 0

    return series.map(to_binary)


def load_one_csv(
    data_path: Path,
    text_col: str | None,
    label_col: str | None,
) -> tuple[list[str], list[int]]:
    """Load a single CSV and return (texts, labels) with binary labels (1=phishing/spam)."""
    for encoding in ("utf-8", "utf-8-sig", "latin-1"):
        try:
            df = pd.read_csv(data_path, nrows=None, encoding=encoding)
            break
        except UnicodeDecodeError:
            continue
    else:
        df = pd.read_csv(data_path, nrows=None, encoding="latin-1")
    df = df.dropna(how="all")
    if text_col and label_col:
        if text_col not in df.columns or label_col not in df.columns:
            raise ValueError(f"Columns not found. Available: {list(df.columns)}")
    else:
        text_col, label_col = infer_columns(df)
    df[text_col] = df[text_col].astype(str).fillna("")
    df["_label_binary"] = normalize_labels(df[label_col])
    df = df[df[text_col].str.strip() != ""].copy()
    return df[text_col].tolist(), df["_label_binary"].tolist()


def main():
    parser = argparse.ArgumentParser(description="Train phishing/spam detection model on CSV dataset(s)")
    parser.add_argument(
        "--data",
        type=Path,
        nargs="*",
        default=None,
        help="Path(s) to CSV file(s). If omitted, use all *.csv in data/raw/",
    )
    parser.add_argument("--text-col", type=str, default=None, help="Text column (auto-detect per file if not set)")
    parser.add_argument("--label-col", type=str, default=None, help="Label column (auto-detect per file if not set)")
    parser.add_argument("--output", type=Path, default=None, help="Output model path (default: data/models/phishing_model.joblib)")
    parser.add_argument("--test-size", type=float, default=0.2, help="Fraction for test set (default: 0.2)")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for split")
    args = parser.parse_args()

    raw_dir = PROJECT_ROOT / "data" / "raw"
    if args.data:
        data_paths = [Path(p) for p in args.data]
        data_paths = [PROJECT_ROOT / p if not p.is_absolute() else p for p in data_paths]
        data_paths = [p for p in data_paths if p.exists()]
        if not data_paths:
            print("Error: None of the given --data paths exist.")
            sys.exit(1)
    else:
        if not raw_dir.exists():
            print("Error: data/raw/ not found. Create it and add CSV(s), or use --data path(s).")
            sys.exit(1)
        data_paths = sorted(raw_dir.glob("*.csv"))
        if not data_paths:
            print("Error: No CSV files in data/raw/. Run download_kaggle_dataset.py or add CSV(s).")
            sys.exit(1)
        print(f"Using all CSVs in data/raw/: {[p.name for p in data_paths]}")

    all_texts: list[str] = []
    all_labels: list[int] = []
    for data_path in data_paths:
        print(f"Loading: {data_path.name}")
        try:
            texts, labels = load_one_csv(data_path, args.text_col, args.label_col)
            all_texts.extend(texts)
            all_labels.extend(labels)
            n1, n0 = sum(labels), len(labels) - sum(labels)
            print(f"  -> {len(texts)} samples (phishing/spam: {n1}, legitimate: {n0})")
        except Exception as e:
            print(f"  -> Skip: {e}")
            continue

    if not all_texts:
        print("Error: No samples loaded from any file.")
        sys.exit(1)

    texts = all_texts
    labels = all_labels
    n_phish = sum(labels)
    n_legit = len(labels) - n_phish
    print(f"Combined: {len(texts)} samples (phishing/spam: {n_phish}, legitimate: {n_legit})")

    if n_phish == 0 or n_legit == 0:
        print("Error: Need both phishing and legitimate samples.")
        sys.exit(1)

    X_train, X_test, y_train, y_test = train_test_split(
        texts, labels, test_size=args.test_size, random_state=args.seed, stratify=labels
    )
    print(f"Train: {len(X_train)}, Test: {len(X_test)}")

    print("Training model...")
    model = PhishingMLModel()
    model.fit(X_train, y_train)

    y_pred = [model.predict(t) for t in X_test]
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, zero_division=0)
    rec = recall_score(y_test, y_pred, zero_division=0)
    f1 = f1_score(y_test, y_pred, zero_division=0)
    print("\nTest set performance:")
    print(f"  Accuracy:  {acc:.4f}")
    print(f"  Precision: {prec:.4f}")
    print(f"  Recall:    {rec:.4f}")
    print(f"  F1-score:  {f1:.4f}")
    print("\nClassification report:")
    print(classification_report(y_test, y_pred, target_names=["Legitimate", "Phishing"]))

    out_path = args.output or (DEFAULT_MODEL_DIR / DEFAULT_MODEL_FILE)
    if not out_path.is_absolute():
        out_path = PROJECT_ROOT / out_path
    out_path = model.save(out_path)
    print(f"\nModel saved to: {out_path}")
    print("Restart the Flask app to use the ML model in the detection pipeline.")


if __name__ == "__main__":
    main()
