# scheduler.py
import threading
import time
from datetime import datetime
from backup_runner import run_backup
from utils import write_log

# Define el intervalo de tiempo en segundos
# Usamos 60 segundos (1 minuto) para la prueba inicial.
INTERVALO_SEGUNDOS = 60

def schedule_backup():
    """
    Programa la ejecución de run_backup usando threading.Timer.
    Una vez que la función se ejecuta, se reprograma a sí misma.
    """
    # 1. Registra el tiempo de la próxima ejecución programada
    next_run_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"\n--- ⏳ Respaldo programado. Próxima ejecución: {next_run_time} ---")
    write_log(f"INFO: Programador iniciado. Próxima ejecución a las: {next_run_time}")

    # 2. Ejecuta la función de respaldo
    try:
        run_backup()
    except Exception as e:
        # Captura errores generales que puedan ocurrir dentro de run_backup
        write_log(f"ERROR: Fallo al ejecutar el respaldo programado: {e}")
        
    # 3. Reprogramación: Crea un nuevo temporizador
    # El temporizador espera INTERVALO_SEGUNDOS antes de volver a llamar a schedule_backup.
    timer = threading.Timer(INTERVALO_SEGUNDOS, schedule_backup)
    timer.daemon = True  # Permite que el programa principal termine si solo quedan hilos daemon
    timer.start()

def run_scheduler():
    """
    Función principal para iniciar el programador y mantener el hilo principal vivo.
    """
    print("==================================================")
    print("🚀 Iniciando Programador de Respaldos (Scheduler) 🚀")
    print(f"Intervalo de ejecución: {INTERVALO_SEGUNDOS} segundos.")
    print("Presiona Ctrl+C para detener el servicio.")
    print("==================================================")
    
    # Inicia el primer temporizador inmediatamente
    schedule_backup()

    # Mantiene el hilo principal vivo para que los hilos Timer puedan ejecutarse
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n--- Programador de Respaldos detenido por el usuario. ---")
        write_log("INFO: Programador de Respaldos detenido por el usuario.")

if __name__ == "__main__":
    run_scheduler()