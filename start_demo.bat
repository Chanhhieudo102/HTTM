@echo off
chcp 65001 >nul
cd /d "%~dp0"
powershell -NoProfile -Command "try { $response = Invoke-WebRequest -Uri 'http://127.0.0.1:7860/config' -UseBasicParsing -TimeoutSec 2; $cfg = $response.Content | ConvertFrom-Json; if ($cfg.title -eq 'ULD — Demo nhóm 02') { exit 0 } } catch {}; exit 1" >nul 2>&1
if not errorlevel 1 (
    start "" "http://127.0.0.1:7860"
    exit /b 0
)
if not exist ".venv\Scripts\python.exe" (
    echo Chua co moi truong. Hay chay setup_demo.ps1 truoc.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" demo_app.py --open-browser
if errorlevel 1 pause
