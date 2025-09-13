# ================== GENESIS CLEANUP ==================
# Questo script elimina tutte le cache di Python per alleggerire il progetto.

$ErrorActionPreference = 'SilentlyContinue'
$Root = Get-Location

# Trova ed elimina tutte le cartelle __pycache__
Write-Host "Cerco le cartelle __pycache__ in: $Root"
$pycacheDirs = Get-ChildItem -Path $Root -Directory -Recurse -Filter "__pycache__"

if ($pycacheDirs) {
    foreach ($dir in $pycacheDirs) {
        Write-Host "Elimino: $($dir.FullName)"
        Remove-Item -Path $dir.FullName -Recurse -Force
    }
    Write-Host "Pulizia delle cache completata con successo."
} else {
    Write-Host "Nessuna cartella __pycache__ da eliminare."
}

Write-Host ""
Write-Host "RICORDA: Puoi anche eliminare manualmente i vecchi file nella cartella 'logs'."
Write-Host "NON eliminare la cartella '.venv' o il file 'ai_consciousness.db' a meno che tu non voglia resettare tutto."
Write-Host "================================================="