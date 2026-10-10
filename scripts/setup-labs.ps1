$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
New-Item -ItemType Directory -Force .state, artifacts/labs4-8 | Out-Null
if (-not (Test-Path .state/labs.env)) {
    & .venv/Scripts/python.exe -c "import secrets; from pathlib import Path; Path('.state/labs.env').write_text('DVWA_DB_PASSWORD='+secrets.token_hex(24)+'\nDVWA_ROOT_PASSWORD='+secrets.token_hex(24)+'\nLAB_ADMIN_PASSWORD=password\n',encoding='utf-8')"
    if ($LASTEXITCODE) { throw 'Local environment initialization failed' }
}
docker compose --env-file .state/labs.env -f lab4/compose.yaml up -d --wait
if ($LASTEXITCODE) { throw 'DVWA compose failed' }
Write-Host 'First run only: .venv/Scripts/python.exe -m lab4.setup_dvwa (resets dedicated training DB)'
