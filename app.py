import streamlit as st
import pymongo
import pandas as pd
from datetime import datetime

# CONFIGURACIÓN DE CONEXIÓN
# REEMPLAZA 'TU_PASSWORD' con la contraseña que pusiste en Database Access
USUARIO = "sn38898_db_user"
PASSWORD = "Santiago123456" 
HOST = "cluster0.tu9txia.mongodb.net" 

URI = f"mongodb+srv://{USUARIO}:{PASSWORD}@{HOST}/?retryWrites=true&w=majority&appName=Cluster0"

# Conexión a Mongo
client = pymongo.MongoClient(URI)
db = client['analitica_estudiantil']
coleccion = db['registros_diarios']

# DISEÑO DE LA WEB
st.set_page_config(page_title="Hábitos Estudiantiles", layout="wide")

st.title("📊 Registro de Hábitos - Proyecto Big Data")
st.write("Hola. Ingresa tus datos para que aparezcan en la analítica grupal.")

# COLUMNAS: Izquierda Formulario, Derecha Gráfica
col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("📝 Registrar Actividad")
    with st.form("form_mongo"):
        nombre = st.text_input("Nombre o ID")
        carrera = st.selectbox("Carrera", ["Ingeniería", "Medicina", "Derecho", "Diseño", "Artes"])
        habito = st.selectbox("Hábito", ["Estudio", "Sueño", "Ejercicio"])
        valor = st.number_input("Cantidad (Horas/Minutos/Páginas)", min_value=0)
        enviar = st.form_submit_button("Enviar Datos")

if enviar and nombre:
    coleccion.insert_one({
        "usuario": nombre, "carrera": carrera, 
        "habito": habito, "valor": valor, "fecha": datetime.now()
    })
    st.success("¡Datos guardados!")

with col2:
    st.subheader("📈 Analítica en Vivo")
    df = pd.DataFrame(list(coleccion.find()))
    if not df.empty:
        st.bar_chart(df.groupby('habito')['valor'].sum())
    else:
        st.info("Esperando los primeros datos...")
