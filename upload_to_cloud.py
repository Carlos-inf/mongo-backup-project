# upload_to_cloud.py
import os
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from pathlib import Path
from utils import write_log

# Si se modifica el SCOPE, elimina token.json para que se vuelva a generar.
# SCOPE (Alcance): Acceso sólo a los archivos creados por esta app.
SCOPES = ['https://www.googleapis.com/auth/drive.file']
CREDENTIALS_FILE = 'credentials.json'
TOKEN_FILE = 'token.json'
# DRIVE_FOLDER_ID: Opcional. Si quieres subir a una carpeta específica, 
# encuentra el ID de la carpeta en la URL de Drive (ej: .../folders/ESTE_ES_EL_ID)
# DRIVE_FOLDER_ID = 'TU_ID_DE_CARPETA_AQUI' 


def authenticate_drive():
    """Maneja el flujo de autenticación (OAuth2) y devuelve el objeto de servicio de Drive."""
    creds = None
    
    # 1. Cargar token existente si existe
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    
    # 2. Refrescar o iniciar el flujo de autenticación si no es válido
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            # Refrescar token sin intervención del usuario
            creds.refresh(Request())
        else:
            # Iniciar flujo de autenticación (requiere interacción del navegador la primera vez)
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        
        # 3. Guardar las credenciales actualizadas
        with open(TOKEN_FILE, 'w') as token:
            token.write(creds.to_json())

    return build('drive', 'v3', credentials=creds)


def upload_to_cloud(file_path: Path):
    """Comprime el archivo y lo sube a Google Drive."""
    
    write_log(f"INFO: Iniciando subida a Google Drive del archivo: {file_path.name}")
    
    try:
        service = authenticate_drive()
        
        file_metadata = {
            'name': file_path.name,
            # Añade esta línea si definiste un DRIVE_FOLDER_ID
            # 'parents': [DRIVE_FOLDER_ID] 
        }
        
        # Objeto para manejar la subida del archivo (resumable = True para archivos grandes)
        media = MediaFileUpload(file_path, mimetype='application/zip', resumable=True)
        
        uploaded_file = service.files().create(
            body=file_metadata,
            media_body=media,
            fields='id'
        ).execute()
        
        write_log(f"EXITO: Respaldo subido a Google Drive. ID: {uploaded_file.get('id')}")
        
        
    except Exception as e:
        write_log(f"ERROR: Fallo la subida a Google Drive de {file_path.name}: {e}")