import csv
import re
import os
from pathlib import Path
import pandas as pd
from backup_config import BACKUP_DIR # Para obtener la ruta de los respaldos
from utils import write_log  # Para registrar eventos

# Nombre del archivo de log y del reporte de salida
LOG_FILE = Path("backup.log")
REPORT_FILE = Path("backup_report.csv")

def get_folder_size(folder_path: Path) -> float:
    """Calcula el tamaño total de una carpeta en megabytes (MB)."""
    if not folder_path.is_dir():
        return 0.0
    
    total_bytes = 0
    # Itera sobre todos los archivos y subcarpetas
    for dirpath, dirnames, filenames in os.walk(folder_path):
        for f in filenames:
            fp = Path(dirpath) / f

            if not fp.is_symlink():      # Asegura que no es un enlace simbólico para evitar errores o conteos dobles
                total_bytes += fp.stat().st_size
                
    # Convierte bytes a Megabytes (1024 * 1024)
    return total_bytes / (1024 * 1024)

def generate_csv_report():
    """Analiza el log y genera un reporte CSV de respaldos."""
    
    if not LOG_FILE.exists():
        write_log("ERROR: No se pudo generar el reporte. Archivo 'backup.log' no encontrado.")
        print("ERROR: Archivo 'backup.log' no encontrado.")
        return

    write_log("INFO: Iniciando generación de reporte CSV.")
    
    # 1. Procesar el Log
    # Cargamos el log completo
    df = pd.read_csv(LOG_FILE, sep="]", header=None, engine='python', on_bad_lines='skip')
    df[['Timestamp', 'Message']] = df[0].str.split('[', expand=True).iloc[:, [1, 0]]
    df['Timestamp'] = pd.to_datetime(df['Timestamp'].str.strip())
    df['Message'] = df['Message'].str.strip()
    
    # Filtrar solo los mensajes de ÉXITO
    success_df = df[df['Message'].str.startswith('EXITO: Respaldo local finalizado')]
    
    report_data = []
    
    for index, row in success_df.iterrows():
        message = row['Message']
        timestamp = row['Timestamp']
        
        # 2. Extraer Duración
        # Usamos regex para extraer la duración 
        duration_match = re.search(r"en\s*(\d+\.?\d*)\s*segundos", message)
        duration_s = float(duration_match.group(1)) if duration_match else 0.0
        
        # 3. Determinar el nombre de la carpeta de respaldo
        # Usamos la hora del log para buscar la carpeta más probable
        date_str = timestamp.strftime("respaldo_%Y%m%d_%H%M%S")
        
        # Intentamos encontrar la carpeta que empieza con el prefijo de la fecha
        backup_folder = None
        for folder in BACKUP_DIR.glob(f"{date_str}*"):
            if folder.is_dir():
                backup_folder = folder
                break
        
        # 4. Calcular Tamaño y Registrar
        size_mb = get_folder_size(backup_folder) if backup_folder else 0.0
        folder_name = backup_folder.name if backup_folder else "NO ENCONTRADO"
        
        report_data.append({
            'FECHA_EJECUCION': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            'NOMBRE_CARPETA': folder_name,
            'DURACION_SEGUNDOS': f"{duration_s:.2f}",
            'TAMANO_MB': f"{size_mb:.2f}",
            'ESTADO': 'EXITOSO'
        })

    # 5. Escribir el CSV
    if report_data:
        keys = report_data[0].keys()
        with open(REPORT_FILE, 'w', newline='', encoding='utf-8') as output_file:
            dict_writer = csv.DictWriter(output_file, fieldnames=keys)
            dict_writer.writeheader()
            dict_writer.writerows(report_data)
        
        write_log(f"EXITO: Reporte CSV generado correctamente: {REPORT_FILE.name}")
        print(f"Reporte generado en: {REPORT_FILE.name}")
    else:
        write_log("INFO: No se encontraron respaldos exitosos para reportar.")
        print("INFO: No se encontraron respaldos exitosos para reportar.")


if __name__ == "__main__":
    generate_csv_report()