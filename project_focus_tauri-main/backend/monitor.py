"""
Monitor de aplicaciones para Foqus
Detecta aplicaciones en ejecución y las clasifica como productivas o distractoras
"""

import psutil
import time
import sys
from datetime import datetime
from pathlib import Path
import data_manager

# Para detectar la ventana activa en Windows
try:
    import win32gui
    import win32process
    HAS_WIN32 = True
except ImportError:
    HAS_WIN32 = False
    print("Warning: pywin32 not available, using process detection only", file=sys.stderr)

class AppMonitor:
    def __init__(self):
        self.current_app = None
        self.app_start_time = None
        self.last_alert_time = {}
        self.alert_cooldown = 30  # 30 segundos entre alertas para la misma app
        self.config_reload_interval = 10  # Recargar config cada 10 segundos
        self.last_config_reload = 0
        self.auto_save_interval = 30  # Guardar automáticamente cada 30 segundos
        self.last_auto_save = 0
        self.running = True  # Flag para controlar el loop
        # Flush stdout para que Rust pueda leer en tiempo real
        sys.stdout.reconfigure(line_buffering=True)
        # Cargar configuración de apps
        self.reload_app_config()
    
    def reload_app_config(self):
        """Recarga la configuración de aplicaciones desde el JSON"""
        print("DEBUG:Attempting to reload config...", flush=True)
        try:
            print("DEBUG:Calling data_manager.get_app_config()...", flush=True)
            config = data_manager.get_app_config()
            print(f"DEBUG:Config received: {config}", flush=True)
            
            old_productive = set(self.productive_apps.keys()) if hasattr(self, 'productive_apps') else set()
            old_distraction = set(self.distraction_apps.keys()) if hasattr(self, 'distraction_apps') else set()
            
            # Normalizar claves a minúsculas para evitar problemas de case-sensitivity
            self.productive_apps = {k.lower(): v for k, v in config.get('productive_apps', {}).items()}
            self.distraction_apps = {k.lower(): v for k, v in config.get('distraction_apps', {}).items()}
            
            print(f"DEBUG:Productive apps dict: {self.productive_apps}", flush=True)
            print(f"DEBUG:Distraction apps dict: {self.distraction_apps}", flush=True)
            
            # SIEMPRE mostrar la configuración cargada
            print(f"INFO:Config loaded - {len(self.productive_apps)} productive, {len(self.distraction_apps)} distraction apps", flush=True)
            if self.distraction_apps:
                print(f"INFO:Distraction apps: {', '.join(self.distraction_apps.keys())}", flush=True)
            else:
                print("WARNING:No distraction apps loaded!", flush=True)
            
            # Log si hubo cambios desde la última carga
            new_productive = set(self.productive_apps.keys())
            new_distraction = set(self.distraction_apps.keys())
            
            if new_productive != old_productive or new_distraction != old_distraction:
                print(f"INFO:Config changed!", flush=True)
                if self.productive_apps:
                    print(f"INFO:Productive apps: {', '.join(self.productive_apps.keys())}", flush=True)
            
            self.last_config_reload = time.time()
        except Exception as e:
            print(f"ERROR:Failed to reload config: {e}", file=sys.stderr, flush=True)
            import traceback
            traceback.print_exc()
    
    def check_reload_config(self):
        """Verifica si es momento de recargar la configuración"""
        if time.time() - self.last_config_reload > self.config_reload_interval:
            print("RECARGANDO CONFIG...", flush=True)
            self.reload_app_config()
    
    def get_active_window_info(self):
        """Obtiene información de la ventana activa"""
        if not HAS_WIN32:
            return None, None
        
        try:
            hwnd = win32gui.GetForegroundWindow()
            if not hwnd:
                return None, None
                
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            
            # Validar que el PID sea válido
            if pid <= 0 or pid > 2147483647:  # Max PID en Windows
                return None, None
            
            try:
                process = psutil.Process(pid)
                process_name = process.name().lower()
                window_title = win32gui.GetWindowText(hwnd)
                return process_name, window_title
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                return None, None
        except Exception as e:
            # Solo mostrar error si no es el error común de PID inválido
            if "pid must be a positive integer" not in str(e):
                print(f"Error getting active window: {e}", file=sys.stderr)
            return None, None
    
    def get_running_processes(self):
        """Obtiene todos los procesos en ejecución"""
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'create_time']):
            try:
                processes.append({
                    'pid': proc.info['pid'],
                    'name': proc.info['name'].lower(),
                    'create_time': proc.info['create_time']
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        return processes
    
    def classify_app(self, process_name):
        """Clasifica una aplicación como productiva, distractora o neutral"""
        if process_name in self.productive_apps:
            return 'productive', self.productive_apps[process_name]
        elif process_name in self.distraction_apps:
            return 'distraction', self.distraction_apps[process_name]
        else:
            return 'neutral', process_name
    
    def log_app_usage(self, app_name, process_name, is_productive, duration=None):
        """Registra el uso de una aplicación en el JSON"""
        if duration and duration > 0:
            data_manager.add_app_session(
                app_name=app_name,
                process_name=process_name,
                is_productive=is_productive,
                duration_seconds=duration
            )
    
    def should_alert(self, app_name):
        """Verifica si debe enviar una alerta para esta app"""
        current_time = time.time()
        last_alert = self.last_alert_time.get(app_name, 0)
        
        if current_time - last_alert > self.alert_cooldown:
            self.last_alert_time[app_name] = current_time
            return True
        return False
    
    def send_alert(self, app_name):
        """Envía alerta a Tauri"""
        # Enviar a stdout para que Tauri lo capture
        print(f"DISTRACTION:{app_name}", flush=True)
    
    def save_app_session(self, force=False):
        """Guarda la sesión de uso de app actual"""
        if self.current_app and self.app_start_time:
            duration = int(time.time() - self.app_start_time)
            # Solo guardar si hay duración de al menos 3 segundos (a menos que sea forzado)
            if duration >= 3 or force:
                app_type, app_name = self.classify_app(self.current_app)
                # Convertir el tipo a booleano: True si es productive, False si es distraction, None si es neutral
                is_productive = True if app_type == 'productive' else (False if app_type == 'distraction' else None)
                self.log_app_usage(app_name, self.current_app, is_productive, duration)
                print(f"INFO:Saved session - {app_name} ({app_type}): {duration}s", flush=True)
                # Reiniciar el tiempo de inicio para la próxima auto-guardado
                if not force:
                    self.app_start_time = time.time()
    
    def auto_save_current_session(self):
        """Guarda periódicamente la sesión actual sin reiniciar el contador"""
        current_time = time.time()
        if current_time - self.last_auto_save >= self.auto_save_interval:
            if self.current_app and self.app_start_time:
                duration = int(current_time - self.app_start_time)
                if duration >= 3:  # Solo si ha pasado al menos 3 segundos
                    app_type, app_name = self.classify_app(self.current_app)
                    is_productive = True if app_type == 'productive' else (False if app_type == 'distraction' else None)
                    self.log_app_usage(app_name, self.current_app, is_productive, duration)
                    print(f"INFO:Auto-saved session - {app_name} ({app_type}): {duration}s", flush=True)
                    # Reiniciar el tiempo para el siguiente intervalo
                    self.app_start_time = current_time
            self.last_auto_save = current_time
    
    def stop_monitoring(self):
        """Detiene el monitoreo y guarda la sesión actual"""
        print("INFO:Stopping monitor...", flush=True)
        self.running = False
        self.save_app_session(force=True)
        print("INFO:Monitor stopped and session saved", flush=True)
    
    def monitor_loop(self):
        """Loop principal de monitoreo"""
        print("INFO:Monitor iniciado", flush=True)
        print(f"INFO:Monitoring {len(self.productive_apps)} productive apps and {len(self.distraction_apps)} distraction apps", flush=True)
        
        while self.running:
            try:
                # Recargar configuración periódicamente
                self.check_reload_config()
                
                # Auto-guardar sesión actual periódicamente
                self.auto_save_current_session()
                
                # Detectar ventana activa
                process_name, window_title = self.get_active_window_info()
                
                if process_name:
                    # Si cambió la app activa
                    if process_name != self.current_app:
                        # Guardar sesión anterior
                        self.save_app_session(force=True)
                        
                        # Iniciar nueva sesión
                        self.current_app = process_name
                        self.app_start_time = time.time()
                        
                        # Clasificar nueva app
                        app_type, app_name = self.classify_app(process_name)
                        print(f"INFO:Active app changed to {app_name} ({app_type}) [process: {process_name}]", flush=True)
                        
                        # Alertar cada vez que cambias a una distracción (con cooldown)
                        if app_type == 'distraction':
                            if self.should_alert(app_name):
                                self.send_alert(app_name)
                
                time.sleep(10)  # Revisar cada 10 segundos (más eficiente)
                
            except KeyboardInterrupt:
                print("INFO:Monitor detenido por usuario", flush=True)
                self.stop_monitoring()
                break
            except Exception as e:
                print(f"ERROR:{str(e)}", file=sys.stderr, flush=True)
                time.sleep(10)

if __name__ == "__main__":
    monitor = AppMonitor()
    monitor.monitor_loop()