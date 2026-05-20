# Installation du backend MovieApp (Windows PowerShell)
# Python recommande : 3.12.x 64 bits (eviter 3.14 pour l'instant)

$ErrorActionPreference = "Stop"

function Find-Python312 {
    $candidates = @(
        "py -3.12",
        "C:\Program Files\Python312\python.exe",
        "C:\Users\$env:USERNAME\AppData\Local\Programs\Python\Python312\python.exe"
    )
    foreach ($cmd in $candidates) {
        try {
            $version = Invoke-Expression "$cmd --version 2>&1"
            if ($version -match "3\.12") { return $cmd }
        } catch { }
    }
    return $null
}

$pythonCmd = Find-Python312
if (-not $pythonCmd) {
    $current = python --version 2>&1
    if ($current -match "3\.1[34]\.") {
        Write-Host ""
        Write-Host "ERREUR: Python 3.13/3.14 detecte ($current)" -ForegroundColor Red
        Write-Host "pydantic-core n'a pas de binaires precompiles pour cette version."
        Write-Host "pip tente une compilation Rust qui echoue sans Visual C++."
        Write-Host ""
        Write-Host "Solution recommandee:" -ForegroundColor Yellow
        Write-Host "  1. Installer Python 3.12 : https://www.python.org/downloads/release/python-3129/"
        Write-Host "     Cocher 'Add python.exe to PATH'"
        Write-Host "  2. Ou via winget : winget install Python.Python.3.12"
        Write-Host "  3. Recreer le venv :"
        Write-Host "     Remove-Item -Recurse -Force venv"
        Write-Host "     py -3.12 -m venv venv"
        Write-Host "     .\install.ps1"
        Write-Host ""
        exit 1
    }
    $pythonCmd = "python"
}

Write-Host "Utilisation de: $pythonCmd" -ForegroundColor Green
Set-Location $PSScriptRoot

if (Test-Path venv) {
    $venvVersion = .\venv\Scripts\python.exe --version 2>&1
    if ($venvVersion -match "3\.1[34]\.") {
        Write-Host "Suppression du venv Python 3.14 incompatible..." -ForegroundColor Yellow
        Remove-Item -Recurse -Force venv
    }
}

if (-not (Test-Path venv)) {
    Invoke-Expression "$pythonCmd -m venv venv"
}

.\venv\Scripts\python.exe -m pip install --upgrade pip wheel
.\venv\Scripts\pip.exe install --prefer-binary -r requirements.txt

Write-Host ""
Write-Host "Installation terminee. Demarrer le serveur avec:" -ForegroundColor Green
Write-Host "  .\venv\Scripts\uvicorn.exe app.main:app --reload --host 0.0.0.0 --port 8000"
