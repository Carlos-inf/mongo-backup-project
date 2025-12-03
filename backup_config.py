from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv() 

MONGO_URI = os.getenv("MONGO_URI") 
MONGO_DB = os.getenv("MONGO_DB", "admin").strip()
BACKUP_DIR = Path(r"C:\MongoBackups")
MONGODUMP_BIN = r'C:\Program Files\MongoDB\Tools\100\bin\mongodump.exe'
MONGORESTORE_BIN = r'C:\Program Files\MongoDB\Tools\100\bin\mongorestore.exe'

SMTP_SERVER = os.getenv("SMTP_SERVER")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587)) # Se convierte a entero
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
EMAIL_RECIPIENT = os.getenv("EMAIL_RECIPIENT")