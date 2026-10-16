param([switch]$Neo4j, [switch]$Demo, [int]$Port = 8765)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$pythonPath = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $pythonPath)) {
    Write-Host 'Creation de l environnement Python...'
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Impossible de creer l environnement Python.' }
    & $pythonPath -m pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) { throw 'Installation des bibliotheques incomplete.' }
}
if (-not $Demo -and -not $Neo4j -and (Test-Path -LiteralPath (Join-Path $PSScriptRoot 'runtime\local-settings.json'))) {
    & $pythonPath -X utf8 scripts/run_local_stack.py $Port
    exit $LASTEXITCODE
}
if ($Neo4j) {
    if (-not $env:NEO4J_PASSWORD) { throw 'Definissez NEO4J_PASSWORD avant le mode Neo4j.' }
    $env:NEREIS_DATA_SOURCE = 'neo4j'
} else {
    $env:NEREIS_DATA_SOURCE = 'demo'
}
Write-Host "NEREIS : http://127.0.0.1:$Port"
Write-Host 'Gardez cette fenetre ouverte. Ctrl+C pour arreter.'
Start-Process "http://127.0.0.1:$Port"
& $pythonPath -m uvicorn app.main:app --host 127.0.0.1 --port $Port
