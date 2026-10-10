param([ValidateSet('start','demo','stop')][string]$Action='start')
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
function CheckExit([string]$step) { if ($LASTEXITCODE) { throw "$step failed" } }
if ($Action -eq 'stop') {
    docker compose --env-file .state/labs.env -f lab8/compose.yaml stop
    CheckExit 'site stop'
    docker compose --env-file .state/labs.env -f lab4/compose.yaml stop
    CheckExit 'DVWA stop'
    $names = docker ps --format '{{.Names}}'
    foreach ($name in @('sdlc-lab4-burp','sdlc-lab4-sonar')) { if ($names -contains $name) { docker stop $name | Out-Null } }
    exit
}
& "$PSScriptRoot/setup-labs.ps1"
if (-not (Test-Path .state/dvwa-ready)) {
    & .venv/Scripts/python.exe -m lab4.setup_dvwa
    CheckExit 'DVWA initialization'
    New-Item -ItemType File .state/dvwa-ready | Out-Null
}
New-Item -ItemType Directory -Force .state/site | Out-Null
docker compose --env-file .state/labs.env -f lab8/compose.yaml up -d --build --wait
CheckExit 'site startup'
if ($Action -eq 'demo') {
    & .venv/Scripts/python.exe -m lab4.demo
    CheckExit 'DVWA/fixed comparison'
    & .venv/Scripts/python.exe scripts/labs-test.py
    CheckExit 'security tests'

}
Write-Host 'DVWA: http://127.0.0.1:4280 | Protected site: http://127.0.0.1:4281'
