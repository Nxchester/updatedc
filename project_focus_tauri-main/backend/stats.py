"""
Módulo de estadísticas para Foqus
Calcula métricas de productividad y genera reportes
"""

import json
import sys
import psutil
import data_manager
from datetime import datetime


def get_running_apps():
    """Obtiene todas las aplicaciones en ejecución"""
    apps = {}
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            name = proc.info['name'].lower()
            if name not in apps and name.endswith('.exe'):
                # Obtener nombre legible
                display_name = name.replace('.exe', '').title()
                apps[name] = {
                    'process_name': name,
                    'display_name': display_name,
                    'pid': proc.info['pid']
                }
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    
    return list(apps.values())


def get_stats():
    """Obtiene estadísticas de uso"""
    daily_stats = data_manager.get_daily_stats(days=7)
    activities = data_manager.get_app_activities()
    
    # Calcular totales semanales
    total_productive = 0
    total_distraction = 0
    total_neutral = 0
    
    for date_str, stats in daily_stats.items():
        total_productive += stats.get('productive_seconds', 0)
        total_distraction += stats.get('distraction_seconds', 0)
        total_neutral += stats.get('neutral_seconds', 0)
    
    total_seconds = total_productive + total_distraction + total_neutral
    
    # Calcular estadísticas de hoy
    today_str = datetime.now().date().isoformat()
    today_stats = daily_stats.get(today_str, {
        'productive_seconds': 0,
        'distraction_seconds': 0,
        'neutral_seconds': 0,
        'total_seconds': 0
    })
    
    today_total = today_stats.get('total_seconds', 0)
    today_productive = today_stats.get('productive_seconds', 0)
    today_distraction = today_stats.get('distraction_seconds', 0)
    
    # Agrupar sesiones por app
    app_usage = {}
    for session in activities.get('sessions', []):
        app_name = session.get('app_name', 'Unknown')
        duration = session.get('duration_seconds', 0)
        is_productive = session.get('is_productive')
        
        if app_name not in app_usage:
            app_usage[app_name] = {
                'name': app_name,
                'total_seconds': 0,
                'session_count': 0,
                'is_productive': is_productive
            }
        
        app_usage[app_name]['total_seconds'] += duration
        app_usage[app_name]['session_count'] += 1
    
    # Separar en productivas y distracciones
    productive_apps = [
        {
            'name': app['name'],
            'total_minutes': round(app['total_seconds'] / 60, 1),
            'total_seconds': app['total_seconds'],
            'session_count': app['session_count']
        }
        for app in app_usage.values() 
        if app['is_productive'] == True
    ]
    productive_apps.sort(key=lambda x: x['total_seconds'], reverse=True)
    
    distraction_apps = [
        {
            'name': app['name'],
            'total_minutes': round(app['total_seconds'] / 60, 1),
            'total_seconds': app['total_seconds'],
            'session_count': app['session_count']
        }
        for app in app_usage.values() 
        if app['is_productive'] == False
    ]
    distraction_apps.sort(key=lambda x: x['total_seconds'], reverse=True)
    
    # Obtener sesiones recientes (últimas 20)
    recent_sessions = []
    for session in reversed(activities.get('sessions', [])):
        recent_sessions.append({
            'id': len(recent_sessions),
            'app_name': session.get('app_name', 'Unknown'),
            'process_name': session.get('process_name', 'unknown'),
            'is_productive': session.get('is_productive'),
            'duration_seconds': session.get('duration_seconds', 0),
            'duration_minutes': round(session.get('duration_seconds', 0) / 60, 1),
            'start_time': session.get('start_time', ''),
            'date': session.get('date', '')
        })
        if len(recent_sessions) >= 20:
            break
    
    # Calcular focus score
    focus_score = round((total_productive / total_seconds * 100) if total_seconds > 0 else 0, 1)
    today_focus_score = round((today_productive / today_total * 100) if today_total > 0 else 0, 1)
    
    result = {
        'daily_stats': daily_stats,
        'today': {
            'productive_seconds': today_productive,
            'distraction_seconds': today_distraction,
            'total_seconds': today_total,
            'productive_hours': round(today_productive / 3600, 1),
            'distraction_hours': round(today_distraction / 3600, 1),
            'focus_score': today_focus_score
        },
        'weekly_totals': {
            'productive_seconds': total_productive,
            'distraction_seconds': total_distraction,
            'neutral_seconds': total_neutral,
            'total_seconds': total_seconds,
            'productive_hours': round(total_productive / 3600, 1),
            'distraction_hours': round(total_distraction / 3600, 1),
            'focus_score': focus_score,
            'total_sessions': len(activities.get('sessions', []))
        },
        'most_used_productive': productive_apps[:10],
        'most_used_distractions': distraction_apps[:10],
        'recent_sessions': recent_sessions
    }
    
    return result


def get_app_config():
    """Obtiene la configuración de aplicaciones"""
    return data_manager.get_app_config()


def main():
    if len(sys.argv) < 2:
        print(json.dumps({'error': 'No action specified'}))
        return
    
    action = sys.argv[1]
    
    try:
        if action == 'get_stats':
            result = get_stats()
        elif action == 'get_running_apps':
            result = {'apps': get_running_apps()}
        elif action == 'get_app_config':
            result = get_app_config()
        elif action == 'set_productive':
            if len(sys.argv) < 4:
                result = {'error': 'Missing arguments'}
            else:
                process_name = sys.argv[2]
                app_name = sys.argv[3]
                data_manager.add_productive_app(process_name, app_name)
                result = {'success': True, 'message': f'{app_name} marked as productive'}
        elif action == 'set_distraction':
            if len(sys.argv) < 4:
                result = {'error': 'Missing arguments'}
            else:
                process_name = sys.argv[2]
                app_name = sys.argv[3]
                data_manager.add_distraction_app(process_name, app_name)
                result = {'success': True, 'message': f'{app_name} marked as distraction'}
        elif action == 'set_neutral':
            if len(sys.argv) < 3:
                result = {'error': 'Missing arguments'}
            else:
                process_name = sys.argv[2]
                data_manager.remove_app_classification(process_name)
                result = {'success': True, 'message': f'{process_name} marked as neutral'}
        elif action == 'reset_data':
            data_manager.reset_all_data()
            result = {'success': True, 'message': 'All data has been reset'}
        else:
            result = {'error': f'Unknown action: {action}'}
        
        print(json.dumps(result, ensure_ascii=False))
    
    except Exception as e:
        print(json.dumps({'error': str(e)}))


if __name__ == "__main__":
    main()

    
    def get_weekly_stats(self):
        """Obtiene estadísticas de la semana"""
        today = datetime.now().date()
        week_ago = today - timedelta(days=7)
        
        self.cursor.execute('''
            SELECT date, 
                   SUM(CASE WHEN is_productive = 1 THEN duration_seconds ELSE 0 END) as productive,
                   SUM(CASE WHEN is_productive = 0 THEN duration_seconds ELSE 0 END) as distraction
            FROM app_usage 
            WHERE date >= ? AND date <= ?
            GROUP BY date
            ORDER BY date
        ''', (week_ago, today))
        
        weekly_data = []
        for row in self.cursor.fetchall():
            date, productive, distraction = row
            total = productive + distraction
            weekly_data.append({
                'date': date,
                'productive_hours': round(productive / 3600, 1),
                'distraction_hours': round(distraction / 3600, 1),
                'focus_score': round((productive / total * 100) if total > 0 else 0, 1)
            })
        
        return weekly_data
    
    def get_monthly_stats(self):
        """Obtiene estadísticas del mes"""
        today = datetime.now().date()
        month_start = today.replace(day=1)
        
        self.cursor.execute('''
            SELECT 
                SUM(CASE WHEN is_productive = 1 THEN duration_seconds ELSE 0 END) as productive,
                SUM(CASE WHEN is_productive = 0 THEN duration_seconds ELSE 0 END) as distraction
            FROM app_usage 
            WHERE date >= ? AND date <= ?
        ''', (month_start, today))
        
        row = self.cursor.fetchone()
        productive, distraction = row if row else (0, 0)
        total = productive + distraction
        
        return {
            'month': today.strftime('%B %Y'),
            'productive_hours': round(productive / 3600, 1),
            'distraction_hours': round(distraction / 3600, 1),
            'focus_score': round((productive / total * 100) if total > 0 else 0, 1),
            'total_hours': round(total / 3600, 1)
        }
    
    def get_most_used_apps(self, limit=10, productive=None):
        """Obtiene las apps más usadas"""
        query = '''
            SELECT app_name, SUM(duration_seconds) as total_time
            FROM app_usage
            WHERE date >= date('now', '-30 days')
        '''
        
        if productive is not None:
            query += f' AND is_productive = {1 if productive else 0}'
        
        query += ' GROUP BY app_name ORDER BY total_time DESC LIMIT ?'
        
        self.cursor.execute(query, (limit,))
        
        apps = []
        for row in self.cursor.fetchall():
            app_name, total_time = row
            apps.append({
                'name': app_name,
                'hours': round(total_time / 3600, 1),
                'percentage': 0  # Se calculará después
            })
        
        return apps
    
    def get_hourly_productivity(self):
        """Obtiene patrones de productividad por hora del día"""
        self.cursor.execute('''
            SELECT 
                strftime('%H', start_time) as hour,
                SUM(CASE WHEN is_productive = 1 THEN duration_seconds ELSE 0 END) as productive,
                SUM(CASE WHEN is_productive = 0 THEN duration_seconds ELSE 0 END) as distraction
            FROM app_usage
            WHERE date >= date('now', '-30 days')
            GROUP BY hour
            ORDER BY hour
        ''')
        
        hourly_data = {}
        for row in self.cursor.fetchall():
            hour, productive, distraction = row
            total = productive + distraction
            hourly_data[int(hour)] = {
                'hour': f'{int(hour):02d}:00',
                'productive_minutes': round(productive / 60, 0),
                'distraction_minutes': round(distraction / 60, 0),
                'focus_score': round((productive / total * 100) if total > 0 else 0, 1)
            }
        
        return hourly_data
    
    def get_productivity_peaks(self):
        """Identifica las horas más y menos productivas"""
        hourly = self.get_hourly_productivity()
        
        if not hourly:
            return {'most_productive': None, 'least_productive': None}
        
        sorted_hours = sorted(hourly.items(), key=lambda x: x[1]['focus_score'], reverse=True)
        
        return {
            'most_productive': {
                'start_hour': sorted_hours[0][1]['hour'],
                'end_hour': f'{(sorted_hours[0][0] + 3):02d}:00',
                'score': sorted_hours[0][1]['focus_score']
            },
            'least_productive': {
                'start_hour': sorted_hours[-1][1]['hour'],
                'score': sorted_hours[-1][1]['focus_score']
            }
        }
    
    def get_complete_dashboard(self):
        """Genera un dashboard completo con todas las métricas"""
        return {
            'today': self.get_daily_stats(),
            'weekly': self.get_weekly_stats(),
            'monthly': self.get_monthly_stats(),
            'most_used_productive': self.get_most_used_apps(limit=5, productive=True),
            'most_used_distractions': self.get_most_used_apps(limit=5, productive=False),
            'hourly_productivity': self.get_hourly_productivity(),
            'productivity_peaks': self.get_productivity_peaks(),
            'last_updated': datetime.now().isoformat()
        }


if __name__ == "__main__":
    main()
