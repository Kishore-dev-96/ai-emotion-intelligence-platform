$ErrorActionPreference = "Stop"
Write-Host "Starting AI Emotion Intelligence Platform..."
$pythonCmd = $null
foreach ($candidate in @("py", "python", "python3")) {
  $found = Get-Command $candidate -ErrorAction SilentlyContinue
  if ($found) {
    $pythonCmd = $candidate
    break
  }
}
if (!$pythonCmd) {
  throw "Python was not found. Install Python 3.10+ from https://www.python.org/downloads/"
}
if (!(Test-Path ".venv")) {
  & $pythonCmd -m venv .venv
}
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
if ($env:FULL_AI -eq "1") {
  python -m pip install -r requirements.txt
} else {
  python -m pip install -r requirements-lite.txt
}
python app.py
