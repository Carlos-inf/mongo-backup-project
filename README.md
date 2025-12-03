# Sistema de Respaldo Automatizado para MongoDB (CRUD)

## Objetivo del Proyecto

Este proyecto implementa un sistema robusto y automatizado para realizar respaldos (dumps) de una base de datos MongoDB. El sistema no solo realiza el respaldo localmente, sino que también verifica la integridad de los datos, los comprime, los sube a un servicio en la nube (Google Drive), genera reportes de estado (CSV) y notifica al administrador por correo electrónico ante cualquier fallo crítico.

---

## Dependencias

Para ejecutar este proyecto, necesitas tener instalado **Python 3.x** y las siguientes herramientas binarias y librerías de Python.

### 1. Requisitos Binarios (Externos)

* **MongoDB Database Tools (mongodump/mongorestore):** Asegúrate de que los binarios `mongodump.exe` y `mongorestore.exe` estén instalados en tu sistema y que sus rutas estén configuradas correctamente en `backup_config.py`.

### 2. Requisitos de Python

Crea un archivo llamado `requirements.txt` con las siguientes librerías:

```text
python-dotenv
pydrive2

usando: pip install -r requirements.txt

### Instrucciones de Configuración y Ejecución

Antes de ejecutar cualquier script, debes configurar las credenciales en el archivo .env:

Variable	    Descripción	                                    Ejemplo
MONGO_URI	    URL de conexión completa a tu cluster MongoDB.	mongodb+srv://user:pass@cluster.mongodb.net/
MONGO_DB	    Nombre de la base de datos a respaldar.	        respaldos
EMAIL_USER	    Correo electrónico de envío para alertas.	    alerts@example.com
EMAIL_PASSWORD	Contraseña/App Password del correo de envío.	xxxx-xxxx-xxxx-xxxx
EMAIL_RECIPIENT	Correo electrónico que recibirá las alertas.	admin@example.com

### Ejecución de Scripts

Script Principal
Ejecuta este archivo para realizar un respaldo único, validar su integridad, comprimirlo y subirlo a Google Drive (si la validación es exitosa).
usando en la terminal: python backup_runner.py

Programador de Tareas (Scheduler)
Ejecuta este archivo para automatizar el proceso de respaldo. El script ejecutará run_backup() automáticamente cada 60 segundos (configurable en scheduler.py).

usando en la terminal: python scheduler.py
Nota: Presiona Ctrl+C para detener la ejecución del programador.

### Ejercicios Avanzados Implementados

Archivo: verify_integrity.py	
Característica Avanzada: Verificación de Integridad de Datos.
¿Cómo Probar?: La función se ejecuta automáticamente en backup_runner.py después de cada dump. Si la base de datos de origen está vacía o el dump falla, el proceso de subida se cancela.

Archivo: upload_to_cloud.py
Característica Avanzada: Subida a la Nube (Google Drive).
¿Cómo Probar?: Requiere la configuración de credenciales de Google Drive (token.json/settings.yaml). Después de un respaldo exitoso, el archivo .zip se subirá a una carpeta predefinida en tu Drive.

Archivo: email_alerts.py
Característica Avanzada: Alertas de Fallo por Email.
¿Cómo Probar?: Si mongodump falla o si la Verificación de Integridad falla, el script enviará un correo electrónico de alerta al EMAIL_RECIPIENT con el detalle del error.

Archivo: csv_reporter.py
Característica Avanzada: Reporte de Estado (CSV).
¿Cómo Probar?: Se registra un estado (ÉXITO/FALLO) después de cada intento de respaldo. El archivo reporte_respaldos.csv se actualiza con la fecha, la base de datos y el estado final del proceso.

Archivo: scheduler.py
Característica Avanzada: Programador de Tareas.
¿Cómo Probar?: Ejecuta python scheduler.py. El script inicia automáticamente el ciclo de respaldo y lo repite indefinidamente en el intervalo configurado.