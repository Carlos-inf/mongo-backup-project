import streamlit as st
import pandas as pd
import re
from pathlib import Path

# --- Configuración y Carga de Datos ---
LOG_FILE = Path("backup.log")

def load_data():
    """Carga y procesa las entradas del archivo de log."""
    if not LOG_FILE.exists():
        st.error(f"Error: No se encontró el archivo de log: {LOG_FILE}")
        return pd.DataFrame()

    with LOG_FILE.open('r', encoding='utf-8') as f:
        log_lines = f.readlines()

    data = []
    # Patrón para extraer la marca de tiempo y el mensaje/estado
    log_pattern = re.compile(r"^\[(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})\]\s*(.+)$")

    for line in log_lines:
        match = log_pattern.match(line.strip())
        if match:
            timestamp_str, message = match.groups()
            
            # Intentar extraer el estado (INFORMACION, EXITO, ERROR)
            status_match = re.search(r"^(INFORMACION|EXITO|ERROR):", message)
            status = status_match.group(1) if status_match else "DESCONOCIDO"
            
            # Intentar extraer la duración si es un mensaje de ÉXITO
            duration_match = re.search(r"en\s*(\d+\.?\d*)\s*segundos", message)
            duration = float(duration_match.group(1)) if status == "EXITO" and duration_match else None
            
            data.append({
                'Timestamp': pd.to_datetime(timestamp_str),
                'Status': status,
                'Message': message,
                'Duration_s': duration
            })

    df = pd.DataFrame(data)
    return df

# --- Funciones de Visualización ---

def display_stats(df):
    """Muestra métricas clave en la parte superior."""
    total_runs = df[df['Status'].isin(['INFORMACION', 'ERROR', 'EXITO'])].groupby(df['Timestamp'].dt.date)['Timestamp'].count().shape[0]
    successes = df[df['Status'] == 'EXITO'].shape[0]
    errors = df[df['Status'] == 'ERROR'].shape[0]
    
    success_rate = (successes / (successes + errors)) * 100 if (successes + errors) > 0 else 0

    st.subheader("Resumen de Estadísticas")
    col1, col2, col3 = st.columns(3)
    
    col1.metric("Total de Ejecuciones Registradas", f"{total_runs} (Días con actividad)")
    col2.metric("Respaldos Exitosos", successes)
    col3.metric("Tasa de Éxito", f"{success_rate:.1f}%", f"{errors} Errores")

def plot_durations(df):
    """Genera un gráfico de las duraciones de los respaldos exitosos."""
    df_success = df[df['Status'] == 'EXITO'].dropna(subset=['Duration_s'])
    
    if df_success.empty:
        st.info("No hay datos de duración de respaldos exitosos para mostrar.")
        return

    st.subheader("Tiempos de Ejecución (Segundos)")
    
    # Agrupar por la fecha de finalización para la gráfica
    df_success['Date'] = df_success['Timestamp'].dt.date
    
    # Gráfico simple de línea/barras
    st.line_chart(df_success.set_index('Timestamp')['Duration_s'])
    
    st.markdown(f"**Duración Promedio:** {df_success['Duration_s'].mean():.2f} segundos")

def display_errors(df):
    """Muestra una tabla con los errores recientes."""
    df_errors = df[df['Status'] == 'ERROR'].sort_values(by='Timestamp', ascending=False)
    
    st.subheader("Detalle de Errores Recientes")
    
    if df_errors.empty:
        st.info("¡Felicidades! No se han registrado errores.")
        return

    # Mostrar solo las columnas relevantes
    st.dataframe(df_errors[['Timestamp', 'Message']], use_container_width=True)

# --- Aplicación Principal ---

st.title("📊 Dashboard del Respaldo MongoDB")
st.markdown("Analítica de ejecuciones, tiempos y errores del script de respaldo.")

df_logs = load_data()

if not df_logs.empty:
    display_stats(df_logs)
    st.markdown("---")
    plot_durations(df_logs)
    st.markdown("---")
    display_errors(df_logs)
else:
    st.warning("El dashboard está vacío. Asegúrate de que el archivo 'backup.log' existe y contiene datos.")