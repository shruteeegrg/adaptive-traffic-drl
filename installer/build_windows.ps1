# Builds build\SignalStudio_Setup.exe on Windows. Run from the project root:
#   powershell -ExecutionPolicy Bypass -File installer\build_windows.ps1
# Needs: internet, and Inno Setup 6 (https://jrsoftware.org/isdl.php, free). No Python install needed.
$ErrorActionPreference = "Stop"
$py = "3.12.8"
Remove-Item build -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force build\app\python | Out-Null
Invoke-WebRequest "https://www.python.org/ftp/python/$py/python-$py-embed-amd64.zip" -OutFile build\py.zip
Expand-Archive build\py.zip build\app\python
$pth = Get-ChildItem build\app\python\python*._pth
(Get-Content $pth) -replace '#import site','import site' | Set-Content $pth
Add-Content $pth ".."
Invoke-WebRequest https://bootstrap.pypa.io/get-pip.py -OutFile build\get-pip.py
build\app\python\python.exe build\get-pip.py --no-warn-script-location
build\app\python\python.exe -m pip install --no-warn-script-location numpy matplotlib pandas traci sumolib pyyaml streamlit fastapi uvicorn eclipse-sumo openpyxl
foreach ($d in "traffic_drl","configs","models","checkpoints","figures") { Copy-Item $d build\app\$d -Recurse }
New-Item -ItemType Directory -Force build\app\docs | Out-Null
Copy-Item docs\results_final.md build\app\docs\ -ErrorAction SilentlyContinue
Copy-Item README.md build\app\
Copy-Item installer\SignalStudio.bat build\app\
Get-ChildItem build\app -Recurse -Directory -Filter __pycache__ | Remove-Item -Recurse -Force

# quick check: package imports and SUMO is found
$env:SUMO_HOME = "$PWD\build\app\python\Lib\site-packages\sumo"
$env:PATH = "$env:SUMO_HOME\bin;$env:PATH"
Push-Location build\app
python\python.exe -c "import traffic_drl.web.server, traci; print('imports ok')"
sumo --version
Pop-Location

$iscc = "C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
if (-not (Test-Path $iscc)) { $iscc = "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe" }
& $iscc installer\SignalStudio.iss
Write-Host "Done: build\SignalStudio_Setup.exe"
