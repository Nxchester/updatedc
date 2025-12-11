# Script de setup automatizado para Foqus
# Ejecuta este script para configurar todo el proyecto

Write-Host "=== Foqus - Script de Instalación ===" -ForegroundColor Cyan
Write-Host ""

# Verificar Node.js
Write-Host "Verificando Node.js..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version
    Write-Host "✓ Node.js encontrado: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Node.js no encontrado. Por favor instala Node.js v18+" -ForegroundColor Red
    Write-Host "  Descarga desde: https://nodejs.org/" -ForegroundColor Yellow
    exit 1
}

# Verificar Python
Write-Host "Verificando Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version
    Write-Host "✓ Python encontrado: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Python no encontrado. Por favor instala Python 3.8+" -ForegroundColor Red
    Write-Host "  Descarga desde: https://www.python.org/" -ForegroundColor Yellow
    exit 1
}

# Verificar Rust
Write-Host "Verificando Rust..." -ForegroundColor Yellow
try {
    $rustVersion = rustc --version
    Write-Host "✓ Rust encontrado: $rustVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Rust no encontrado." -ForegroundColor Red
    $installRust = Read-Host "¿Quieres instalar Rust ahora? (s/n)"
    
    if ($installRust -eq 's') {
        Write-Host "Descargando Rust installer..." -ForegroundColor Yellow
        Invoke-WebRequest -Uri https://win.rustup.rs/x86_64 -OutFile rustup-init.exe
        Write-Host "Ejecutando installer..." -ForegroundColor Yellow
        .\rustup-init.exe
        Write-Host "✓ Rust instalado. Por favor reinicia PowerShell y ejecuta este script de nuevo." -ForegroundColor Green
        exit 0
    } else {
        Write-Host "Instalación cancelada. Rust es requerido para compilar Tauri." -ForegroundColor Red
        exit 1
    }
}

Write-Host ""
Write-Host "=== Instalando Dependencias ===" -ForegroundColor Cyan
Write-Host ""

# Instalar dependencias de Node
Write-Host "Instalando dependencias de Node.js..." -ForegroundColor Yellow
npm install
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Dependencias de Node.js instaladas" -ForegroundColor Green
} else {
    Write-Host "✗ Error instalando dependencias de Node.js" -ForegroundColor Red
    exit 1
}

# Crear entorno virtual de Python
Write-Host "Creando entorno virtual de Python..." -ForegroundColor Yellow
if (Test-Path "venv") {
    Write-Host "  Entorno virtual ya existe" -ForegroundColor Yellow
} else {
    python -m venv venv
    Write-Host "✓ Entorno virtual creado" -ForegroundColor Green
}

# Activar entorno virtual e instalar dependencias
Write-Host "Instalando dependencias de Python..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"
pip install -r backend\requirements.txt
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Dependencias de Python instaladas" -ForegroundColor Green
} else {
    Write-Host "✗ Error instalando dependencias de Python" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "=== Configuración Inicial ===" -ForegroundColor Cyan
Write-Host ""

# Crear directorios necesarios
$appDataPath = Join-Path $env:APPDATA "foqus"
if (-not (Test-Path $appDataPath)) {
    New-Item -ItemType Directory -Path $appDataPath | Out-Null
    Write-Host "✓ Directorio de datos creado: $appDataPath" -ForegroundColor Green
}

# Generar datos de ejemplo (opcional)
$generateSample = Read-Host "¿Quieres generar datos de ejemplo para probar? (s/n)"
if ($generateSample -eq 's') {
    Write-Host "Generando datos de ejemplo..." -ForegroundColor Yellow
    python backend\db_manager.py
}

Write-Host ""
Write-Host "=== ✓ Instalación Completada ===" -ForegroundColor Green
Write-Host ""
Write-Host "Para iniciar la aplicación en modo desarrollo:" -ForegroundColor Cyan
Write-Host "  npm run tauri:dev" -ForegroundColor White
Write-Host ""
Write-Host "Para compilar la aplicación:" -ForegroundColor Cyan
Write-Host "  npm run tauri:build" -ForegroundColor White
Write-Host ""
Write-Host "Lee QUICKSTART.md para más información." -ForegroundColor Yellow
Write-Host ""

# Preguntar si quiere iniciar ahora
$startNow = Read-Host "¿Quieres iniciar la aplicación ahora? (s/n)"
if ($startNow -eq 's') {
    Write-Host "Iniciando Foqus..." -ForegroundColor Cyan
    npm run tauri:dev
}
