"""
Script de utilidad para gestionar la base de datos de Foqus
"""

import sqlite3
import json
from datetime import datetime, timedelta
from pathlib import Path

DB_PATH = Path.home() / 'AppData' / 'Roaming' / 'foqus' / 'foqus.db'


class DatabaseManager:
    def __init__(self):
        self.conn = sqlite3.connect(DB_PATH)
        self.cursor = self.conn.cursor()
    
    def reset_database(self):
        """Elimina todos los datos y reinicia las tablas"""
        tables = ['app_usage', 'daily_stats', 'alerts']
        for table in tables:
            self.cursor.execute(f'DELETE FROM {table}')
        self.conn.commit()
        print("✓ Base de datos reiniciada")
    
    def export_data(self, output_file='foqus_export.json'):
        """Exporta todos los datos a JSON"""
        data = {}
        
        # Exportar app_usage
        self.cursor.execute('SELECT * FROM app_usage')
        columns = [desc[0] for desc in self.cursor.description]
        data['app_usage'] = [dict(zip(columns, row)) for row in self.cursor.fetchall()]
        
        # Exportar daily_stats
        self.cursor.execute('SELECT * FROM daily_stats')
        columns = [desc[0] for desc in self.cursor.description]
        data['daily_stats'] = [dict(zip(columns, row)) for row in self.cursor.fetchall()]
        
        # Exportar alerts
        self.cursor.execute('SELECT * FROM alerts')
        columns = [desc[0] for desc in self.cursor.description]
        data['alerts'] = [dict(zip(columns, row)) for row in self.cursor.fetchall()]
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Datos exportados a {output_file}")
    
    def import_data(self, input_file='foqus_export.json'):
        """Importa datos desde JSON"""
        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Importar app_usage
        for row in data.get('app_usage', []):
            columns = ', '.join(row.keys())
            placeholders = ', '.join(['?' for _ in row])
            self.cursor.execute(
                f'INSERT INTO app_usage ({columns}) VALUES ({placeholders})',
                list(row.values())
            )
        
        # Importar daily_stats
        for row in data.get('daily_stats', []):
            columns = ', '.join(row.keys())
            placeholders = ', '.join(['?' for _ in row])
            self.cursor.execute(
                f'INSERT INTO daily_stats ({columns}) VALUES ({placeholders})',
                list(row.values())
            )
        
        # Importar alerts
        for row in data.get('alerts', []):
            columns = ', '.join(row.keys())
            placeholders = ', '.join(['?' for _ in row])
            self.cursor.execute(
                f'INSERT INTO alerts ({columns}) VALUES ({placeholders})',
                list(row.values())
            )
        
        self.conn.commit()
        print(f"✓ Datos importados desde {input_file}")
    
    def get_summary(self):
        """Muestra un resumen de los datos"""
        print("\n=== Resumen de Base de Datos ===\n")
        
        # Total de registros
        self.cursor.execute('SELECT COUNT(*) FROM app_usage')
        print(f"Total de registros de uso: {self.cursor.fetchone()[0]}")
        
        self.cursor.execute('SELECT COUNT(*) FROM alerts')
        print(f"Total de alertas: {self.cursor.fetchone()[0]}")
        
        # Rango de fechas
        self.cursor.execute('SELECT MIN(date), MAX(date) FROM app_usage')
        min_date, max_date = self.cursor.fetchone()
        if min_date and max_date:
            print(f"Rango de fechas: {min_date} a {max_date}")
        
        # Top apps productivas
        print("\n--- Top 5 Apps Productivas ---")
        self.cursor.execute('''
            SELECT app_name, SUM(duration_seconds) as total
            FROM app_usage
            WHERE is_productive = 1
            GROUP BY app_name
            ORDER BY total DESC
            LIMIT 5
        ''')
        for app, duration in self.cursor.fetchall():
            hours = duration / 3600
            print(f"  {app}: {hours:.1f} horas")
        
        # Top apps distractoras
        print("\n--- Top 5 Apps Distractoras ---")
        self.cursor.execute('''
            SELECT app_name, SUM(duration_seconds) as total
            FROM app_usage
            WHERE is_productive = 0
            GROUP BY app_name
            ORDER BY total DESC
            LIMIT 5
        ''')
        for app, duration in self.cursor.fetchall():
            hours = duration / 3600
            print(f"  {app}: {hours:.1f} horas")
        
        print()
    
    def generate_sample_data(self, days=7):
        """Genera datos de ejemplo para pruebas"""
        import random
        
        productive_apps = ['Visual Studio Code', 'Figma', 'Photoshop', 'Chrome (Work)']
        distraction_apps = ['Discord', 'Steam', 'TikTok', 'Instagram']
        
        today = datetime.now().date()
        
        for i in range(days):
            date = today - timedelta(days=i)
            
            # Generar registros productivos
            for app in productive_apps:
                duration = random.randint(1800, 7200)  # 30 min a 2 horas
                self.cursor.execute('''
                    INSERT INTO app_usage (app_name, process_name, is_productive, 
                                          start_time, date, duration_seconds)
                    VALUES (?, ?, 1, ?, ?, ?)
                ''', (app, app.lower() + '.exe', datetime.now(), date, duration))
            
            # Generar registros de distracción
            for app in distraction_apps:
                duration = random.randint(600, 3600)  # 10 min a 1 hora
                self.cursor.execute('''
                    INSERT INTO app_usage (app_name, process_name, is_productive, 
                                          start_time, date, duration_seconds)
                    VALUES (?, ?, 0, ?, ?, ?)
                ''', (app, app.lower() + '.exe', datetime.now(), date, duration))
        
        self.conn.commit()
        print(f"✓ Generados datos de ejemplo para {days} días")
    
    def close(self):
        """Cierra la conexión"""
        self.conn.close()


def main():
    print("=== Foqus Database Manager ===\n")
    print("1. Ver resumen")
    print("2. Exportar datos")
    print("3. Importar datos")
    print("4. Reiniciar base de datos")
    print("5. Generar datos de ejemplo")
    print("0. Salir")
    
    db = DatabaseManager()
    
    while True:
        choice = input("\nSelecciona una opción: ")
        
        if choice == '1':
            db.get_summary()
        elif choice == '2':
            filename = input("Nombre del archivo (foqus_export.json): ") or "foqus_export.json"
            db.export_data(filename)
        elif choice == '3':
            filename = input("Nombre del archivo (foqus_export.json): ") or "foqus_export.json"
            db.import_data(filename)
        elif choice == '4':
            confirm = input("¿Seguro que quieres reiniciar la base de datos? (s/n): ")
            if confirm.lower() == 's':
                db.reset_database()
        elif choice == '5':
            days = input("¿Cuántos días de datos generar? (7): ") or "7"
            db.generate_sample_data(int(days))
        elif choice == '0':
            break
        else:
            print("Opción no válida")
    
    db.close()
    print("\n¡Hasta luego!")


if __name__ == "__main__":
    main()
