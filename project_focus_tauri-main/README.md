# Foqus - Aplicación de Productividad para TDAH

Foqus es una aplicación de escritorio diseñada para ayudar a personas con TDAH a mantener el foco y ser más productivas. Utiliza monitoreo inteligente de aplicaciones, alertas amables y un planner personalizable.

## 🎯 Características Principales

- **Monitoreo de Aplicaciones**: Detecta automáticamente qué aplicaciones estás usando y las clasifica como productivas o distractoras
- **Alertas Inteligentes**: Recibe notificaciones cuando se detecta una aplicación distractora
- **Planner Diario**: Organiza tu día con un planificador visual y personalizable
- **Métricas de Productividad**: Visualiza tu tiempo productivo vs tiempo de distracción
- **Índice FOQUS**: Mide tu nivel de concentración y energía a lo largo del día
- **Reportes Semanales/Mensuales**: Analiza tus patrones de productividad

## 🛠️ Tecnologías

- **Frontend**: Vue 3 (Composition API)
- **Desktop Framework**: Tauri 2.0
- **Backend**: Python 3.8+
- **Almacenamiento**: JSON local
- **Monitoreo**: psutil, win32gui (Python)
- **Build**: Vite

## 📋 Requisitos Previos

Antes de instalar Foqus, asegúrate de tener instalado:

- **Node.js** v18 o superior
- **Rust** (para Tauri) - Instalar desde [rustup.rs](https://rustup.rs/)
- **Python** 3.8 o superior
- **Git**

### Instalación de Rust (Windows)

```powershell
# Descargar e instalar rustup
Invoke-WebRequest -Uri https://win.rustup.rs/x86_64 -OutFile rustup-init.exe
.\rustup-init.exe
```

## 🚀 Instalación y Configuración

### 1. Clonar el repositorio

```powershell
git clone https://github.com/tu-usuario/foqus.git
cd foqus
```

### 2. Instalar dependencias de Node.js

```powershell
npm install
```

### 3. Instalar dependencias de Python

```powershell
# Crear entorno virtual (recomendado)
python -m venv venv
.\venv\Scripts\Activate.ps1

# Instalar dependencias
pip install -r backend\requirements.txt
```

### 4. Instalar Tauri CLI

```powershell
npm install --save-dev @tauri-apps/cli
```

## 🎮 Uso

### Modo Desarrollo

Para ejecutar la aplicación en modo desarrollo:

```powershell
npm run tauri:dev
```

Esto iniciará:
1. El servidor de desarrollo de Vite (frontend)
2. La aplicación Tauri
3. Recarga automática cuando editas archivos

### Probar el Backend de Python

Para probar el monitor de aplicaciones independientemente:

```powershell
# Activar entorno virtual
.\venv\Scripts\Activate.ps1

# Ejecutar monitor
python backend\monitor.py
```

Para probar las estadísticas:

```powershell
python backend\stats.py
```

### Compilar para Producción

Para crear un ejecutable de la aplicación:

```powershell
npm run tauri:build
```

El ejecutable se generará en `src-tauri\target\release\`

## 📁 Estructura del Proyecto

```
project_focus_tauri/
├── backend/                    # Backend Python
│   ├── monitor.py             # Monitor de aplicaciones
│   ├── stats.py               # Cálculo de estadísticas
│   ├── data_manager.py        # Gestión de datos JSON
│   └── requirements.txt       # Dependencias Python
├── src/                       # Frontend Vue
│   ├── pages/                 # Páginas de la aplicación
│   │   ├── login.vue
│   │   ├── onboarding.vue
│   │   ├── dashboard.vue
│   │   ├── planner.vue
│   │   ├── report.vue
│   │   ├── focus.vue
│   │   └── settings.vue
│   ├── components/            # Componentes reutilizables
│   │   └── Sidebar.vue
│   ├── styles/               # Estilos CSS
│   │   └── main.css
│   ├── assets/               # Recursos estáticos
│   ├── index.html            # HTML principal
│   └── main.js               # JavaScript principal
├── src-tauri/                # Configuración Tauri
│   ├── src/
│   │   └── main.rs          # Código Rust
│   ├── Cargo.toml           # Dependencias Rust
│   └── tauri.conf.json      # Configuración Tauri
## 🔧 Configuración

### Clasificación de Aplicaciones

Puedes personalizar qué aplicaciones se consideran productivas o distractoras en la configuración de la app (próximamente en UI) o editando `backend/data/app_config.json`:

```json
{
  "productive_apps": {
    "code.exe": "Visual Studio Code",
    "figma.exe": "Figma"
  },
  "distraction_apps": {
    "discord.exe": "Discord",
    "steam.exe": "Steam"
  }
}
```TRACTION_APPS = {
    'discord.exe': 'Discord',
    'steam.exe': 'Steam',
    # Agrega tus apps aquí
}
```

### Intervalo de Monitoreo
### Intervalo de Monitoreo

El monitoreo revisa la aplicación activa cada 10 segundos y guarda automáticamente cada 30 segundos. Para cambiar estos valores, modifica en `backend/monitor.py`:

```python
time.sleep(10)  # Revisar cada 10 segundos
self.auto_save_interval = 30  # Auto-guardar cada 30 segundos
```
### Cooldown de Alertas

Para cambiar el tiempo entre alertas para la misma app:

```python
self.alert_cooldown = 300  # 5 minutos (en segundos)
```

## 📊 Base de Datos

Foqus almacena todos los datos localmente en formato JSON en:

```
%APPDATA%\foqus\
├── app_activities.json    # Sesiones y estadísticas
├── app_config.json        # Configuración de apps
└── login_data.json        # Datos de usuario
```

Los datos incluyen:
- Historial de uso de aplicaciones
- Estadísticas diarias/semanales
- Actividades del planner
- Configuración del usuario

## 🐛 Solución de Problemas

### Error: "Rust no encontrado"

```powershell
# Reinstalar Rust
rustup update
```

### Error: "Python no encontrado"

Asegúrate de que Python está en tu PATH:

```powershell
python --version
```

### Base de datos corrupta

Elimina los archivos JSON y reinicia:

```powershell
Remove-Item "$env:APPDATA\foqus\*.json"
```mina la base de datos y reinicia:

```powershell
Remove-Item "$env:APPDATA\foqus\foqus.db"
```

## 🔐 Privacidad y Seguridad

- **Todos los datos se almacenan localmente** - Nada se envía a servidores externos
- **Sin tracking** - La aplicación no recopila telemetría
- **Código abierto** - Puedes revisar todo el código fuente
### Versión 1.0 (Actual)
- ✅ Monitoreo básico de aplicaciones con auto-guardado
- ✅ Clasificación productivo/distractor
- ✅ Alertas de distracción
- ✅ Dashboard de estadísticas en tiempo real
- ✅ Planner diario con FullCalendar
- ✅ Reportes semanales con datos granulares
- ✅ Modo Focus con métricas de energía
- ✅ Sistema de autenticación localtractor
- ✅ Alertas de distracción
- ✅ Dashboard de estadísticas
- ✅ Planner diario
- ✅ Reportes semanales/mensuales

### Versión 1.1 (Próximamente)
- [ ] Detección de URLs en navegadores
- [ ] Reglas personalizadas de clasificación
- [ ] Modo Pomodoro integrado
- [ ] Exportar reportes a PDF
- [ ] Temas personalizables

### Versión 2.0 (Futuro)
- [ ] Sincronización entre dispositivos
- [ ] Integración con calendarios
- [ ] Objetivos y gamificación
- [ ] Reconocimiento facial opcional (con consentimiento)
- [ ] Modo equipo/colaborativo

## 🤝 Contribuir

Las contribuciones son bienvenidas. Para contribuir:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📝 Licencia

Este proyecto está bajo la Licencia MIT.

## 👥 Autores

- **Foqus Team**

## 🙏 Agradecimientos

- A la comunidad TDAH por inspirar este proyecto
- A todos los beta testers
- A los contribuidores de código abierto

## 📞 Soporte

Para reportar bugs o solicitar features, abre un issue en el repositorio.

---

**Nota**: Este es un proyecto en desarrollo activo. Algunas características pueden estar incompletas o cambiar en futuras versiones.
