import subprocess
from pathlib import Path
from backup_config import MONGO_URI, MONGO_DB, MONGORESTORE_BIN   # Importamos la configuración necesaria desde backup_config
from utils import write_log  # Importamos la función de log

def verify_backup_integrity(backup_folder: Path) -> bool:
    """
    Verifica la integridad del respaldo usando mongorestore --dryRun.
    Utiliza las variables de configuración importadas.
    Retorna True si la verificación es exitosa, False en caso contrario.
    """
    write_log(f"INFO: Verificando integridad del respaldo en {backup_folder.name}...")
    
    bson_folder = backup_folder / MONGO_DB

    full_bson_path = bson_folder.resolve()
    
    # Construcción del comando mongorestore
    cmd = [
        MONGORESTORE_BIN,
        "--uri", MONGO_URI,  
        "--dryRun",        # CLAVE: Indica que sólo verifique sin restaurar
        "--drop",          
        f'"{str(full_bson_path)}"' # Directorio de respaldo a verificar
    ]
    
    try:
        subprocess.run(cmd, capture_output=True, text=True, check=True)
        write_log("EXITO: La integridad del respaldo fue verificada (mongorestore --dryRun completado).")
        return True
    
    except subprocess.CalledProcessError as e:
        error_msg = f"ERROR: Falló la verificación de integridad. El respaldo no es válido. Mensaje: {e.stderr.strip()}"
        write_log(error_msg)
        return False
        
    except FileNotFoundError:
        write_log(f"ERROR: No se encontró el binario de mongorestore en la ruta: {MONGORESTORE_BIN}")
        return False