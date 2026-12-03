# Windows PowerShell: creates a virtual environment, installs packages, runs the tests,
# then runs one simulated day. Usage:  .\setup.ps1
$ErrorActionPreference = "Stop"
python -m venv .venv
$py = ".\.venv\Scripts\python.exe"      # call the venv's Python directly, so no activation is needed
& $py -m pip install --upgrade pip
& $py -m pip install -r requirements.txt
& $py -m pytest -q
& $py -m sim.run_day --seed 42
Write-Host "`nDone. The plot is in outputs\day_seed42.png"
Write-Host "To work in this environment later, run:  .\.venv\Scripts\Activate.ps1"



