# Script para desarrollo rápido
# Activa el entorno virtual y ejecuta la app

Write-Host "=== Foqus Development ===" -ForegroundColor Cyan
Write-Host ""

# Activar entorno virtual
if (Test-Path "venv\Scripts\Activate.ps1") {
    Write-Host "Activando entorno virtual..." -ForegroundColor Yellow
    & ".\venv\Scripts\Activate.ps1"
    Write-Host "✓ Entorno virtual activado" -ForegroundColor Green
} else {
    Write-Host "✗ Entorno virtual no encontrado. Ejecuta setup.ps1 primero." -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Iniciando Foqus en modo desarrollo..." -ForegroundColor Cyan
Write-Host "La aplicación se abrirá automáticamente." -ForegroundColor Yellow
Write-Host "Presiona Ctrl+C para detener." -ForegroundColor Yellow
Write-Host ""

npm run tauri:dev
