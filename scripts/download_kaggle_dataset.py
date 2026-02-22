"""
Download Kaggle datasets for training the phishing/spam model.

Datasets:
  1. Phishing emails: https://www.kaggle.com/datasets/subhajournal/phishingemails
  2. SMS Spam:        https://www.kaggle.com/datasets/uciml/sms-spam-collection-dataset

Requires:
  1. Kaggle account and API key (kaggle.json in ~/.kaggle/ or %USERPROFILE%\\.kaggle\\)
  2. pip install kaggle

Run from project root:
  python scripts/download_kaggle_dataset.py          # download both
  python scripts/download_kaggle_dataset.py --sms   # SMS only
  python scripts/download_kaggle_dataset.py --phishing   # phishing emails only
"""
import argparse
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"

DATASETS = {
    "phishing": "subhajournal/phishingemails",
    "sms": "uciml/sms-spam-collection-dataset",
}


def download_one(dataset_key: str) -> bool:
    slug = DATASETS[dataset_key]
    try:
        subprocess.run(
            [
                sys.executable, "-m", "kaggle", "datasets", "download",
                "-d", slug,
                "-p", str(RAW_DIR),
                "--unzip",
            ],
            check=True,
            capture_output=True,
        )
        print(f"  Downloaded: {slug}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"  Failed: {slug} - {e.stderr.decode() if e.stderr else e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Download Kaggle datasets into data/raw/")
    parser.add_argument("--phishing", action="store_true", help="Download only phishing emails dataset")
    parser.add_argument("--sms", action="store_true", help="Download only SMS spam dataset")
    args = parser.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)

    if args.phishing:
        to_download = ["phishing"]
    elif args.sms:
        to_download = ["sms"]
    else:
        to_download = ["phishing", "sms"]

    try:
        subprocess.run(
            [sys.executable, "-m", "kaggle", "--version"],
            check=True,
            capture_output=True,
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("Kaggle CLI not found. Install with: pip install kaggle")
        print("Then configure ~/.kaggle/kaggle.json with your API key.")
        print("Or download datasets manually from Kaggle and place CSVs in data/raw/")
        sys.exit(1)

    print(f"Downloading to {RAW_DIR}")
    ok = 0
    for key in to_download:
        if download_one(key):
            ok += 1
    print(f"Done: {ok}/{len(to_download)} dataset(s) downloaded.")
    if ok > 0:
        print("Next: python scripts/train_model.py")
    if ok < len(to_download):
        sys.exit(1)


if __name__ == "__main__":
    main()
