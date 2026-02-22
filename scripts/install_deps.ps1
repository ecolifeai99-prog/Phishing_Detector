# Install dependencies, avoiding TLS errors from PostgreSQL/other SSL env vars
# Run from project root: .\scripts\install_deps.ps1

$ErrorActionPreference = "Stop"
$env:SSL_CERT_FILE = $null
$env:REQUESTS_CA_BUNDLE = $null

$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $root

$pipArgs = @("install", "-r", "requirements.txt")
& "$root\.venv\Scripts\pip.exe" @pipArgs
if ($LASTEXITCODE -ne 0) {
    Write-Host "First attempt failed. Retrying with trusted hosts..." -ForegroundColor Yellow
    $pipArgs = @(
        "install",
        "--trusted-host", "pypi.org",
        "--trusted-host", "pypi.python.org",
        "--trusted-host", "files.pythonhosted.org",
        "-r", "requirements.txt"
    )
    & "$root\.venv\Scripts\pip.exe" @pipArgs
}
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Write-Host "Dependencies installed successfully." -ForegroundColor Green
