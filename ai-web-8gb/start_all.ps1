# ================== GENESIS START ALL ==================
# Avvia backend FastAPI su :8000 e server statico web su :3000
# Progetto: C:\Users\Utente\Documents\ai-web-8gb
# Requisiti: Python 3.10+, Ollama su 127.0.0.1:11435
# ======================================================

$ErrorActionPreference = 'Stop'

# --- CONFIG ---
$Root     = 'C:\Users\Utente\Documents\ai-web-8gb'
$WebDir   = Join-Path $Root 'web'
$Venv     = Join-Path $Root '.venv'
$PyExe    = Join-Path $Venv 'Scripts\python.exe'
$RunPy    = Join-Path $Root 'run.py'

$LogDir   = Join-Path $env:USERPROFILE 'Documents'
$ApiPid   = Join-Path $LogDir 'genesis_api_backend.pid'
$WebPid   = Join-Path $LogDir 'genesis_webserver.pid'

$BackendUrl = 'http://127.0.0.1:8000'
$HealthUrl  = "$BackendUrl/health"
$FrontUrl   = 'http://127.0.0.1:3000'

function Port-In-Use([int]$port) {
  @(Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue).Count -gt 0
}
function Wait-Url([string]$url, [int]$timeoutSec=60) {
  $deadline = (Get-Date).AddSeconds($timeoutSec)
  while ((Get-Date) -lt $deadline) {
    try {
      $r = Invoke-WebRequest -Uri $url -TimeoutSec 3 -UseBasicParsing
      if ($r.StatusCode -ge 200 -and $r.StatusCode -lt 500) { return $true }
    } catch { Start-Sleep -Milliseconds 400 }
  }
  return $false
}
function Ensure-Venv {
  if (-not (Test-Path $Venv)) { python -m venv $Venv }
  if (-not (Test-Path $PyExe)) { throw 'Virtualenv missing or corrupted.' }
}
function Install-Requirements {
  & $PyExe -m pip install --upgrade pip setuptools wheel | Out-Null
  & $PyExe -m pip install -r (Join-Path $Root 'server\requirements.txt')
}

# --- PRECHECK ---
if (-not (Test-Path $Root))   { throw "Project root not found: $Root" }
if (-not (Test-Path $WebDir)) { throw "Web dir not found: $WebDir" }
if (Port-In-Use 8000) { Write-Host 'WARNING: port 8000 is in use.' }
if (Port-In-Use 3000) { Write-Host 'WARNING: port 3000 is in use.' }

# --- VENV + REQS ---
Ensure-Venv
Install-Requirements

# --- BACKEND ---
if (Test-Path $ApiPid) {
  $old = Get-Content $ApiPid -ErrorAction SilentlyContinue | Select-Object -First 1
  if ($old) { Get-Process -Id $old -ErrorAction SilentlyContinue | Stop-Process -Force }
  Remove-Item $ApiPid -Force -ErrorAction SilentlyContinue
}
$backendCmd = "cd '$Root'; .\.venv\Scripts\Activate.ps1; `$env:PYTHONPATH='$Root'; python .\run.py"
$backend = Start-Process powershell -ArgumentList @('-NoExit','-Command', $backendCmd) -PassThru
Set-Content $ApiPid $backend.Id
Write-Host "Backend PID: $($backend.Id)"

Write-Host 'Waiting for backend /health...'
if (-not (Wait-Url $HealthUrl 60)) {
  Write-Host 'ERROR: backend did not respond at /health (timeout 60s).'
  exit 1
}

# --- WEB SERVER ---
if (Test-Path $WebPid) {
  $oldw = Get-Content $WebPid -ErrorAction SilentlyContinue | Select-Object -First 1
  if ($oldw) { Get-Process -Id $oldw -ErrorAction SilentlyContinue | Stop-Process -Force }
  Remove-Item $WebPid -Force -ErrorAction SilentlyContinue
}
$webCmd = "cd '$WebDir'; python -m http.server 3000"
$web = Start-Process powershell -ArgumentList @('-NoExit','-Command', $webCmd) -PassThru
Set-Content $WebPid $web.Id
Write-Host "Web PID: $($web.Id)"

Start-Sleep -Milliseconds 800
Start-Process $FrontUrl

Write-Host ''
Write-Host 'GENESIS started.'
Write-Host "Backend: $BackendUrl"
Write-Host "Frontend: $FrontUrl"
Write-Host "To stop: .\stop_all.ps1"


