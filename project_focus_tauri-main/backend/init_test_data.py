"""Script para inicializar datos de prueba"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from data_manager import *
from datetime import datetime, timedelta

# Crear sesiones de prueba
now = datetime.now()

print("Agregando sesiones de prueba...")

# Sesión productiva - Visual Studio Code (1 hora)
add_app_session('Visual Studio Code', 'code.exe', True, 3600, now - timedelta(hours=2))

# Sesión neutral - Chrome (30 minutos)
add_app_session('Chrome', 'chrome.exe', None, 1800, now - timedelta(hours=1))

# Sesión de distracción - Discord (15 minutos)
add_app_session('Discord', 'discord.exe', False, 900, now - timedelta(minutes=30))

# Más sesiones para tener datos variados
add_app_session('Visual Studio Code', 'code.exe', True, 5400, now - timedelta(days=1))
add_app_session('Excel', 'excel.exe', True, 2700, now - timedelta(days=1))
add_app_session('Steam', 'steam.exe', False, 1200, now - timedelta(days=2))

print("Sesiones agregadas!")

# Mostrar estadísticas
data = get_app_activities()
sessions = data.get('sessions', [])
daily_stats = data.get('daily_stats', {})

print(f"\nTotal de sesiones: {len(sessions)}")
print(f"\nEstadísticas diarias:")
for date_str, stats in daily_stats.items():
    productive_hours = stats['productive_seconds'] / 3600
    distraction_hours = stats['distraction_seconds'] / 3600
    neutral_hours = stats['neutral_seconds'] / 3600
    total_hours = stats['total_seconds'] / 3600
    
    print(f"\n{date_str}:")
    print(f"  Productivo: {productive_hours:.2f}h")
    print(f"  Distracción: {distraction_hours:.2f}h")
    print(f"  Neutral: {neutral_hours:.2f}h")
    print(f"  Total: {total_hours:.2f}h")

print(f"\nArchivos creados en: {DATA_DIR}")
