import streamlit as st
import pymongo
import pandas as pd
from datetime import datetime

# ==========================================
# 1. CONFIGURACIÓN DE CONEXIÓN
# ==========================================
USUARIO = "sn38898_db_user"
PASSWORD = "Santiago123456" 
HOST = "cluster0.tu9txia.mongodb.net" 

URI = f"mongodb+srv://{USUARIO}:{PASSWORD}@{HOST}/?retryWrites=true&w=majority&appName=Cluster0"

# Conexión Segura a MongoDB
@st.cache_resource
def conectar_db():
    client = pymongo.MongoClient(URI)
    return client['analitica_estudiantil']

db = conectar_db()
coleccion = db['registros_diarios']

# ==========================================
# 2. DISEÑO DE LA INTERFAZ (UI)
# ==========================================
st.set_page_config(page_title="Hábitos Estudiantiles", layout="wide")

st.title("📊 Registro de Hábitos - Proyecto Big Data")
st.markdown("---")

# Creamos dos columnas
col1, col2 = st.columns([1, 2])

# --- COLUMNA 1: FORMULARIO DE ENTRADA ---
with col1:
    st.subheader("📝 Registrar Actividad")
    with st.form("form_mongo", clear_on_submit=True):
        nombre = st.text_input("Nombre o ID del Estudiante")
        carrera = st.selectbox("Carrera", ["Ingeniería", "Medicina", "Derecho", "Diseño", "Artes"])
        habito = st.selectbox("Hábito", ["Estudio", "Sueño", "Ejercicio"])
        valor = st.number_input("Cantidad (Páginas / Horas / Minutos)", min_value=0, step=1)
        
        enviar = st.form_submit_button("Guardar en la Nube")

    if enviar:
        if nombre:
            nuevo_registro = {
                "usuario": nombre,
                "carrera": carrera,
                "habito": habito,
                "valor": valor,
                "fecha": datetime.now()
            }
            coleccion.insert_one(nuevo_registro)
            st.success(f"✅ ¡Excelente {nombre}! Datos guardados.")
            # Forzamos recarga para actualizar la gráfica inmediatamente
            st.rerun()
        else:
            st.warning("⚠️ Por favor escribe tu nombre.")

# --- COLUMNA 2: VISUALIZACIÓN DE DATOS ---
with col2:
    st.subheader("📈 Analítica en Tiempo Real")
    
    # Intentamos obtener los datos de MongoDB
    datos_crudos = list(coleccion.find())
    
    if datos_crudos:
        df = pd.DataFrame(datos_crudos)
        
        # Validamos que existan registros con la columna 'valor'
        if 'valor' in df.columns and not df.empty:
            # Gráfica de barras sumando valores por hábito
            st.write("Suma total por tipo de hábito:")
            chart_data = df.groupby('habito')['valor'].sum()
            st.bar_chart(chart_data)
            
            # Tabla de los últimos movimientos
            st.write("Últimos registros detectados:")
            st.dataframe(df[['usuario', 'carrera', 'habito', 'valor']].tail(5), use_container_width=True)
        else:
            st.warning("Se encontraron documentos, pero no tienen el formato esperado.")
    else:
        # Mensaje amigable si la base de datos está limpia
        st.info("Aún no hay datos registrados. ¡Sé el primero en usar el formulario de la izquierda! 👈")
        st.image("https://cdn-icons-png.flaticon.com/512/4076/4076432.png", width=100)
