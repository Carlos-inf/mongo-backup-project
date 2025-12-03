import smtplib
from email.message import EmailMessage
from backup_config import SMTP_SERVER, SMTP_PORT, EMAIL_USER, EMAIL_PASSWORD, EMAIL_RECIPIENT
from utils import write_log # Para registrar el intento de envío

def send_alert_email(subject: str, body: str):
    """Envía un correo electrónico de alerta cuando el respaldo falla."""
    
    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] = EMAIL_USER
    msg['To'] = EMAIL_RECIPIENT
    msg.set_content(body)
    
    write_log(f"INFO: Intentando enviar alerta de correo a {EMAIL_RECIPIENT}")

    try:
        # 1. Conexión al servidor SMTP
        # Usamos 587 y starttls para seguridad (el estándar para Gmail/Outlook)
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls() # Inicia el cifrado de seguridad
            
            # 2. Autenticación
            server.login(EMAIL_USER, EMAIL_PASSWORD)
            
            # 3. Envío del correo
            server.send_message(msg)
            
        write_log("EXITO: Correo de alerta enviado correctamente.")

    except smtplib.SMTPAuthenticationError:
        write_log("ERROR: Fallo la autenticación SMTP. Revisa EMAIL_USER y la Contraseña de Aplicación/Token.")
    except Exception as e:
        write_log(f"ERROR: No se pudo enviar el correo de alerta: {e}")