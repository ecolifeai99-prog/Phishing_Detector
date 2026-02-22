# Phishing Email Detection System

AI-driven phishing email detection with **real-time analysis**, **intent classification**, **psychological trigger detection**, and **explainable output**. The system is modular, lightweight, and designed for interpretability and future ML integration.

## Features

- **Real-time detection**: Paste email text and get an immediate classification (Phishing / Legitimate).
- **Intent analysis**: Identifies attacker intent (Credential Harvesting, Financial Fraud, Malware Delivery, Brand Impersonation).
- **Psychological triggers**: Detects Urgency, Authority, Fear, and Greed.
- **Explainable results**: Classification, confidence, intent, trigger indicators, rule matches, and a short reason summary.
- **Web dashboard**: Flask-based UI with email input and highlighted detection indicators.
- **REST API**: `POST /analyze` with JSON body `{ "email_text": "..." }`.

## Quick Start

### 1. Install dependencies

```bash
cd Phishing_Detector
python -m venv .venv
.venv\Scripts\activate   # Windows
# source .venv/bin/activate  # Linux/macOS
pip install -r requirements.txt
```

**If `pip install` fails with a TLS/SSL error** (e.g. "Could not find a suitable TLS CA certificate bundle"), follow **[STEP_BY_STEP_SETUP.md](STEP_BY_STEP_SETUP.md)** for detailed steps and a fallback install method.

### 2. Run the application

```bash
python app.py
```

Open **http://127.0.0.1:5000** in a browser. Paste an email (or use “Load sample phishing” / “Load sample legitimate”), then click **Analyze**.

### 3. Use the API

```bash
curl -X POST http://127.0.0.1:5000/analyze -H "Content-Type: application/json" -d "{\"email_text\": \"Urgent: verify your account now. Click here.\"}"
```

## Project Structure

```
Phishing_Detector/
├── app.py                 # Flask app and routes
├── config.py              # App configuration
├── requirements.txt
├── backend/
│   ├── preprocessing.py      # Text validation and normalization
│   ├── detection_engine.py    # Rule-based (+ optional ML) detection
│   ├── ml_model.py           # ML model (TF-IDF + LogisticRegression) load/save
│   ├── intent_analysis.py     # Intent classification
│   ├── vulnerability_detection.py  # Psychological triggers
│   ├── explainability.py      # Explainable output builder
│   └── pipeline.py           # Full pipeline orchestration
├── scripts/
│   ├── train_model.py        # Train on CSV (e.g. Kaggle dataset)
│   └── download_kaggle_dataset.py  # Download Kaggle phishing emails dataset
├── templates/              # Flask HTML templates
├── static/
│   ├── css/style.css
│   └── js/app.js
├── data/
│   ├── raw/                 # Place Kaggle CSV here
│   ├── models/              # Trained model (phishing_model.joblib)
│   └── sample_emails.json   # Sample dataset for demo
└── docs/
    ├── ARCHITECTURE.md      # Architecture overview
    ├── MODULES.md           # Module descriptions
    └── EXTENSION_GUIDELINES.md  # How to extend (ML, intents, API)
```

## ML model (Kaggle datasets)

The model can be trained on one or more datasets for better performance:

- **Phishing emails**: [subhajournal/phishingemails](https://www.kaggle.com/datasets/subhajournal/phishingemails)
- **SMS Spam**: [uciml/sms-spam-collection-dataset](https://www.kaggle.com/datasets/uciml/sms-spam-collection-dataset) (v1=spam/ham, v2=message)

1. **Install ML dependencies** (if not already):
   ```bash
   pip install scikit-learn pandas joblib
   ```

2. **Download datasets** (choose one):
   - **Kaggle CLI**: `pip install kaggle`, configure `~/.kaggle/kaggle.json`, then:
     ```bash
     python scripts/download_kaggle_dataset.py
     ```
     This downloads both phishing emails and SMS spam into `data/raw/`.
     - SMS only: `python scripts/download_kaggle_dataset.py --sms`
     - Phishing only: `python scripts/download_kaggle_dataset.py --phishing`
   - **Manual**: Download from the Kaggle links above, unzip, and place the CSV(s) in `data/raw/`.

3. **Train the model** (on all CSVs in `data/raw/` for best performance):
   ```bash
   python scripts/train_model.py
   ```
   Or on specific files:  
   `python scripts/train_model.py --data data/raw/phishing.csv data/raw/spam.csv`

4. **Restart the app**. The pipeline loads `data/models/phishing_model.joblib` and combines rule-based + ML scores.

The training script auto-detects text and label columns (e.g. "Email Text"/"Label", or "v2"/"v1" for SMS). Override with `--text-col` and `--label-col` if needed.

## Documentation

- **Architecture**: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- **Modules**: [docs/MODULES.md](docs/MODULES.md)
- **Extending**: [docs/EXTENSION_GUIDELINES.md](docs/EXTENSION_GUIDELINES.md)

## Out of Scope (Current Phase)

- Email server integration (IMAP/SMTP)
- Enterprise deployment and cloud infrastructure
- Large-scale distributed training
- Automated incident response
- Real-time network traffic analysis

## Troubleshooting

### TLS CA certificate bundle error on Windows

If you see:
```text
OSError: Could not find a suitable TLS CA certificate bundle, invalid path: C:\Program Files\PostgreSQL\...\ca-bundle.crt
```
a system or PostgreSQL install has set `SSL_CERT_FILE` or `REQUESTS_CA_BUNDLE` to a path that doesn’t exist. Fix for the current terminal:

**PowerShell:**
```powershell
$env:SSL_CERT_FILE = $null
$env:REQUESTS_CA_BUNDLE = $null
pip install -r requirements.txt
```

**CMD:**
```cmd
set SSL_CERT_FILE=
set REQUESTS_CA_BUNDLE=
pip install -r requirements.txt
```

To fix permanently, remove or correct those variables in System Environment Variables (or unset them in your shell profile).

## License

Use as needed for the project. Ensure compliance with any dataset licenses when integrating external phishing datasets.
