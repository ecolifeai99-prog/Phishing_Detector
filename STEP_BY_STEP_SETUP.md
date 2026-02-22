# Step-by-step setup (Windows)

Follow these steps **in order** in PowerShell. If one step fails, stop and try the fix for that step.

---

## Step 1: Open PowerShell in the project folder

1. Press `Win + R`, type `powershell`, press Enter.  
   **Or** in File Explorer, go to `C:\Users\Lenovo\Desktop\Phishing_Detector`, click the address bar, type `powershell`, press Enter.

2. Confirm you are in the right folder:
   ```powershell
   cd C:\Users\Lenovo\Desktop\Phishing_Detector
   pwd
   ```
   You should see: `Path ... \Phishing_Detector`

---

## Step 2: Activate the virtual environment

Run **exactly**:

```powershell
.\.venv\Scripts\Activate.ps1
```

- If you see `(.venv)` at the start of the next line, activation worked.
- If you see an error about execution policy, run **once**:
  ```powershell
  Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
  ```
  Then run the activate command again.

---

## Step 3: Clear the broken SSL certificate path

Copy and paste these **two lines together**, then press Enter:

```powershell
$env:SSL_CERT_FILE = $null
$env:REQUESTS_CA_BUNDLE = $null
```

Nothing will be printed; that’s normal.

---

## Step 4: Install dependencies (method A – normal)

Run:

```powershell
pip install -r requirements.txt
```

- If it finishes without error, go to **Step 5**.
- If you still see an error about **TLS** or **CA certificate** or **ca-bundle.crt**, do **Step 4B** instead.

---

## Step 4B: Install dependencies (method B – if Step 4 fails)

Use this only if Step 4 failed with a certificate error:

```powershell
pip install --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org -r requirements.txt
```

This tells pip to trust PyPI for this run so it doesn’t use the broken certificate path. When it finishes, go to **Step 5**.

---

## Step 5: Run the app

```powershell
python app.py
```

You should see something like:

```text
 * Running on http://127.0.0.1:5000
```

---

## Step 6: Open the app in your browser

1. Open a browser (Chrome, Edge, etc.).
2. In the address bar type: **http://127.0.0.1:5000**
3. Press Enter. You should see the Phishing Detector page.
4. Click **“Load sample phishing”**, then **“Analyze”**, to test.

---

## If something still fails

- **Step 2 (activation):** Make sure you ran `cd C:\Users\Lenovo\Desktop\Phishing_Detector` first. The `.venv` folder must be inside this folder.
- **Step 3:** You must run the two `$env:...` lines in the **same** PowerShell window **before** running `pip install`. Don’t close the window in between.
- **Step 4 / 4B:** If both fail, say which step number and paste the **full** error message so we can fix it.
