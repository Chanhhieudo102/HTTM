$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
if (-not (Test-Path -LiteralPath '.venv/Scripts/python.exe')) {
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Không tạo được môi trường Python.' }
}
& '.venv/Scripts/python.exe' -m pip install torch==2.9.1 --index-url https://download.pytorch.org/whl/cpu
if ($LASTEXITCODE -ne 0) { throw 'Không cài được PyTorch CPU.' }
& '.venv/Scripts/python.exe' -m pip install -r requirements-demo.txt
if ($LASTEXITCODE -ne 0) { throw 'Không cài được thư viện demo.' }
Write-Output 'Môi trường đã sẵn sàng. Chạy start_demo.bat.'
