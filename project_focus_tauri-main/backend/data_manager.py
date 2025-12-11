"""
Gestor de datos para Foqus
Maneja la persistencia de datos en archivos JSON
"""

import json
from pathlib import Path
from datetime import datetime, date
import threading

# Directorio de datos
DATA_DIR = Path.home() / 'AppData' / 'Roaming' / 'foqus'
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Archivos JSON
LOGIN_DATA_FILE = DATA_DIR / 'login_data.json'
APP_ACTIVITIES_FILE = DATA_DIR / 'app_activities.json'
APP_CONFIG_FILE = DATA_DIR / 'app_config.json'

# Lock para escritura thread-safe
_lock = threading.Lock()


def _initialize_data_files():
    """Inicializa los archivos de datos si no existen"""
    try:
        # Inicializar login_data.json
        if not LOGIN_DATA_FILE.exists():
            with open(LOGIN_DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump({
                    'users': [],
                    'current_user': None
                }, f, indent=2)
        
        # Inicializar app_activities.json
        if not APP_ACTIVITIES_FILE.exists():
            with open(APP_ACTIVITIES_FILE, 'w', encoding='utf-8') as f:
                json.dump({
                    'sessions': [],
                    'daily_stats': {}
                }, f, indent=2)
        
        # Inicializar app_config.json con configuración por defecto
        if not APP_CONFIG_FILE.exists():
            default_config = {
                'productive_apps': {
                    'code.exe': 'Visual Studio Code',
                    'devenv.exe': 'Visual Studio',
                    'excel.exe': 'Microsoft Excel',
                    'word.exe': 'Microsoft Word',
                    'powerpoint.exe': 'PowerPoint',
                    'outlook.exe': 'Outlook',
                    'teams.exe': 'Microsoft Teams',
                    'slack.exe': 'Slack',
                    'notion.exe': 'Notion',
                    'figma.exe': 'Figma',
                },
                'distraction_apps': {
                    'discord.exe': 'Discord',
                    'steam.exe': 'Steam',
                    'spotify.exe': 'Spotify',
                    'netflix.exe': 'Netflix',
                    'twitch.exe': 'Twitch',
                }
            }
            with open(APP_CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(default_config, f, indent=2)
        
    except Exception as e:
        print(f"Error inicializando archivos de datos: {e}")


# Inicializar archivos al importar el módulo
_initialize_data_files()


class DateEncoder(json.JSONEncoder):
    """Encoder personalizado para manejar fechas"""
    def default(self, obj):
        if isinstance(obj, (date, datetime)):
            return obj.isoformat()
        return super().default(obj)


def load_json(file_path, default=None):
    """Carga datos desde un archivo JSON"""
    if default is None:
        default = {}
    
    try:
        if file_path.exists():
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        print(f"Error loading {file_path}: {e}")
    
    return default


def save_json(file_path, data):
    """Guarda datos en un archivo JSON"""
    with _lock:
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False, cls=DateEncoder)
            return True
        except Exception as e:
            print(f"Error saving {file_path}: {e}")
            return False


def get_login_data():
    """Obtiene datos de login"""
    return load_json(LOGIN_DATA_FILE, {
        'users': [],
        'current_user': None
    })


def save_login_data(data):
    """Guarda datos de login"""
    return save_json(LOGIN_DATA_FILE, data)


def get_app_activities():
    """Obtiene el registro de actividades de aplicaciones"""
    return load_json(APP_ACTIVITIES_FILE, {
        'sessions': [],
        'daily_stats': {}
    })


def save_app_activities(data):
    """Guarda el registro de actividades"""
    return save_json(APP_ACTIVITIES_FILE, data)


def add_app_session(app_name, process_name, is_productive, duration_seconds, start_time=None):
    """Agrega una sesión de uso de aplicación"""
    if start_time is None:
        start_time = datetime.now()
    
    data = get_app_activities()
    
    session = {
        'app_name': app_name,
        'process_name': process_name,
        'is_productive': is_productive,
        'duration_seconds': duration_seconds,
        'start_time': start_time.isoformat() if isinstance(start_time, datetime) else start_time,
        'date': start_time.date().isoformat() if isinstance(start_time, datetime) else datetime.now().date().isoformat()
    }
    
    data['sessions'].append(session)
    
    # Actualizar estadísticas diarias
    today = datetime.now().date().isoformat()
    if today not in data['daily_stats']:
        data['daily_stats'][today] = {
            'productive_seconds': 0,
            'distraction_seconds': 0,
            'neutral_seconds': 0,
            'total_seconds': 0
        }
    
    stats = data['daily_stats'][today]
    stats['total_seconds'] += duration_seconds
    
    if is_productive:
        stats['productive_seconds'] += duration_seconds
    elif is_productive is False:
        stats['distraction_seconds'] += duration_seconds
    else:
        stats['neutral_seconds'] += duration_seconds
    
    return save_app_activities(data)


def get_app_config():
    """Obtiene la configuración de aplicaciones"""
    default_config = {
        'productive_apps': {
            'code.exe': 'Visual Studio Code',
            'devenv.exe': 'Visual Studio',
            'excel.exe': 'Microsoft Excel',
            'word.exe': 'Microsoft Word',
            'powerpoint.exe': 'PowerPoint',
            'outlook.exe': 'Outlook',
            'teams.exe': 'Microsoft Teams',
            'slack.exe': 'Slack',
            'notion.exe': 'Notion',
            'figma.exe': 'Figma',
        },
        'distraction_apps': {
            'discord.exe': 'Discord',
            'steam.exe': 'Steam',
            'spotify.exe': 'Spotify',
            'netflix.exe': 'Netflix',
            'twitch.exe': 'Twitch',
        }
    }
    return load_json(APP_CONFIG_FILE, default_config)


def save_app_config(config):
    """Guarda la configuración de aplicaciones"""
    return save_json(APP_CONFIG_FILE, config)


def add_productive_app(process_name, app_name):
    """Agrega una app a la lista de productivas"""
    config = get_app_config()
    
    # Remover de distractoras si existe
    if process_name in config['distraction_apps']:
        del config['distraction_apps'][process_name]
    
    config['productive_apps'][process_name] = app_name
    return save_app_config(config)


def add_distraction_app(process_name, app_name):
    """Agrega una app a la lista de distractoras"""
    config = get_app_config()
    
    # Remover de productivas si existe
    if process_name in config['productive_apps']:
        del config['productive_apps'][process_name]
    
    config['distraction_apps'][process_name] = app_name
    return save_app_config(config)


def remove_app_classification(process_name):
    """Remueve la clasificación de una app (la marca como neutral)"""
    config = get_app_config()
    
    if process_name in config['productive_apps']:
        del config['productive_apps'][process_name]
    
    if process_name in config['distraction_apps']:
        del config['distraction_apps'][process_name]
    
    return save_app_config(config)


def reset_all_data():
    """Resetea todos los datos (configuración, actividades, etc.)"""
    try:
        # Resetear actividades
        save_app_activities({
            'sessions': [],
            'daily_stats': {}
        })
        
        # Resetear configuración a valores por defecto
        config = get_app_config()
        save_app_config(config)
        
        return True
    except Exception as e:
        print(f"Error resetting data: {e}")
        return False


def get_daily_stats(days=7):
    """Obtiene estadísticas de los últimos N días"""
    data = get_app_activities()
    stats = data.get('daily_stats', {})
    
    # Ordenar por fecha y tomar los últimos N días
    sorted_dates = sorted(stats.keys(), reverse=True)[:days]
    
    result = {}
    for date_str in sorted_dates:
        result[date_str] = stats[date_str]
    
    return result
