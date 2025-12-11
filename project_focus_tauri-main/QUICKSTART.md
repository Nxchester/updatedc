# Guía de Inicio Rápido - Foqus

## ⚡ Instalación Express (5 minutos)

### Paso 1: Verificar requisitos

```powershell
# Verificar Node.js
node --version  # Debe ser v18+

# Verificar Python
python --version  # Debe ser 3.8+

# Verificar Rust (si no está instalado, ver abajo)
rustc --version
```

### Paso 2: Instalar Rust (si es necesario)

```powershell
# Descargar e instalar
Invoke-WebRequest -Uri https://win.rustup.rs/x86_64 -OutFile rustup-init.exe
.\rustup-init.exe

# Reiniciar PowerShell después de la instalación
```

### Paso 3: Instalar dependencias

```powershell
# Navegar a la carpeta del proyecto
cd path/to/project_focus_tauri

# Instalar dependencias Node
npm install

# Crear y activar entorno virtual Python
python -m venv venv
.\venv\Scripts\Activate.ps1

# Instalar dependencias Python
pip install -r backend\requirements.txt
```

### Paso 4: Ejecutar la aplicación

```powershell
# En modo desarrollo
npm run tauri:dev
```

¡Listo! La aplicación debería abrirse automáticamente.

## 🎯 Primeros Pasos en la Aplicación

1. **Registro**: Completa el formulario de registro
2. **Onboarding**: Responde las preguntas sobre tus hábitos de trabajo
3. **Consentimientos**: Autoriza las funciones que desees usar
4. **Dashboard**: Haz clic en "Iniciar Monitoreo" para comenzar
5. **Planner**: Configura tus actividades del día

## 🔥 Atajos Útiles

- **Dashboard**: Ver resumen de productividad
- **Planner**: Organizar tu día
- **Reporte**: Ver estadísticas mensuales
- **FOCUS**: Ver tu índice de concentración

## ⚠️ Problemas Comunes

### "Cannot find module"
```powershell
npm install
```

### "Python command not found"
```powershell
# Usar py en lugar de python
py --version
py -m venv venv
```

### "Rust compiler not found"
```powershell
rustup update
# Reiniciar PowerShell
```

### La app no detecta aplicaciones
- Ejecuta como administrador
- Verifica que psutil esté instalado: `pip list | Select-String psutil`

## 📖 Próximos Pasos

- Lee el [README completo](README.md) para más detalles
- Personaliza las apps productivas/distractoras en `backend/monitor.py`
- Explora los reportes de productividad
- Configura tu planner diario

## 💡 Tips

- **Mantén el monitoreo activo** para obtener datos precisos
- **Revisa tu reporte semanal** para identificar patrones
- **Personaliza las alertas** según tus necesidades
- **Usa el planner** para estructurar tu día

---

¿Necesitas ayuda? Revisa la sección de [Solución de Problemas](README.md#-solución-de-problemas) en el README.
