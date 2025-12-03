from datetime import datetime
from pathlib import Path
import zipfile

def timestamp():
    return datetime.now().strftime("%Y%m%d_%H%M%S")

def ensure_dir(path: Path):
    path.mkdir(parents=True, exist_ok=True)

def write_log(message: str, log_file: Path = Path("backup.log")):
    ts = datetime.now().isoformat(timespec="seconds")
    with log_file.open("a", encoding="utf-8") as f:
        f.write(f"[{ts}] {message}\n")

def get_latest_backup_folder(backup_dir: Path) -> Path | None:
    """Encuentra la carpeta de respaldo más reciente."""
    try:
        # Busca todas las carpetas dentro de BACKUP_DIR y las ordena por nombre (que incluye la marca de tiempo)
        folders = sorted([p for p in backup_dir.iterdir() if p.is_dir()], reverse=True)
        return folders[0] if folders else None
    except Exception as e:
        write_log(f"ERROR: No se pudo encontrar la carpeta de respaldo más reciente: {e}")
        return None

def zip_folder(folder_path: Path) -> Path:
    """Comprime una carpeta de respaldo en un archivo ZIP."""
    
    # Asegura que el nombre del zip se cree en el directorio padre de la carpeta de respaldo
    zip_filename = folder_path.with_suffix('.zip') 
    
    # Crea el archivo zip
    with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        # Itera sobre todos los archivos y subcarpetas dentro de la carpeta
        for file_path in folder_path.rglob('*'):
            # zipf.write(ruta_a_incluir, nombre_dentro_del_zip)
            zipf.write(file_path, file_path.relative_to(folder_path.parent))
            
    return zip_filename