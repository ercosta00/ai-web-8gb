# ================== GENESIS STOP ALL ==================
$ErrorActionPreference = 'SilentlyContinue'

$LogDir = Join-Path $env:USERPROFILE 'Documents'
$ApiPid = Join-Path $LogDir 'genesis_api_backend.pid'
$WebPid = Join-Path $LogDir 'genesis_webserver.pid'

if (Test-Path $ApiPid) {
  $pid = Get-Content $ApiPid | Select-Object -First 1
  if ($pid) { Get-Process -Id $pid -ErrorAction SilentlyContinue | Stop-Process -Force }
  Remove-Item $ApiPid -Force
  Write-Host 'Stopped backend.'
} else {
  Write-Host 'Backend PID file not found.'
}

if (Test-Path $WebPid) {
  $pid = Get-Content $WebPid | Select-Object -First 1
  if ($pid) { Get-Process -Id $pid -ErrorAction SilentlyContinue | Stop-Process -Force }
  Remove-Item $WebPid -Force
  Write-Host 'Stopped web server.'
} else {
  Write-Host 'Web PID file not found.'
}

Write-Host 'All stopped.'
