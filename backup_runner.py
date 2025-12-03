import subprocess
from pathlib import Path
from backup_config import MONGO_URI, MONGO_DB, BACKUP_DIR, MONGODUMP_BIN, MONGORESTORE_BIN
from utils import timestamp, ensure_dir, write_log, zip_folder
import time # Para medir duración
from datetime import datetime
from upload_to_cloud import upload_to_cloud
from verify_integrity import verify_backup_integrity
from email_alerts import send_alert_email  #envio de alerta via email

def run_backup():
    write_log("INFO: Iniciando respaldo local.") 
    
    ensure_dir(BACKUP_DIR)
    # Definimos la carpeta de respaldo aquí
    backup_folder = BACKUP_DIR / f"respaldo_{timestamp()}_{MONGO_DB}"
    
    start_time = time.time()
    
    cmd = [
        MONGODUMP_BIN,
        "--uri", MONGO_URI,
        "--db", MONGO_DB,
        "--out", str(backup_folder)
    ]

    try:
        subprocess.run(cmd, capture_output=True, text=True, check=True)
        
        end_time = time.time()
        duration = end_time - start_time
        
        # 1. Log de ÉXITO LOCAL
        success_msg = f"EXITO: Respaldo local finalizado en {duration:.2f} segundos."
        write_log(success_msg)
        print(f"Respaldo local completado con éxito en: {backup_folder.name}")

        if not verify_backup_integrity(backup_folder):
            write_log("ERROR: Subida a la nube cancelada debido a fallo en la verificación de integridad.")
            print("Verificación de integridad fallida. Subida a la nube cancelada.")
            return # Detiene la ejecución si falla la verificación
        
        # 2. PROCESO DE SUBIDA A LA NUBE (NUEVO BLOQUE)
        write_log(f"INFO: Iniciando compresión del respaldo: {backup_folder.name}")
        zip_file_path = zip_folder(backup_folder)
        write_log(f"INFO: Compresión completada. Archivo: {zip_file_path.name}")
        
        upload_to_cloud(zip_file_path) # Llama a la función de subida
        
    except subprocess.CalledProcessError as e:
        error_msg = f"ERROR: Fallo al ejecutar mongodump. Mensaje: {e.stderr.strip()}"
        write_log(error_msg)
        print("Error en el respaldo. Revisa backup.log.")

        subject = "FALLO CRÍTICO: Respaldo de MongoDB"
        body = (
        f"El respaldo de MongoDB (DB: {MONGO_DB}) ha fallado.\n\n"
        f"Hora de la falla: {datetime.now().isoformat()}\n"
        f"Mensaje de error del sistema:\n{e.stderr.strip()}"
        )
        send_alert_email(subject, body)

    except Exception as e:
        write_log(f"ERROR: Fallo general durante la ejecución/subida: {e}")
        print("Error. Revisa backup.log.")

        subject = "FALLO GENERAL: Respaldo de MongoDB (Script)"
    body = (
        f"El script de respaldo ha fallado debido a un error de Python.\n\n"
        f"Hora de la falla: {datetime.now().isoformat()}\n"
        f"Detalles: {e}"
    )
    send_alert_email(subject, body)

if __name__ == "__main__":
    run_backup()