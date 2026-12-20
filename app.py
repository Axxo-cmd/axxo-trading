import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
from supabase import create_client

# Conexión a tu base de datos de Supabase
URL_SUPABASE = "https://aojypwzpjtshneuufavf.supabase.co"
KEY_SUPABASE = "sb_publishable_8aFGiCOCuwKgUK1rn3OMlQ_2bB3mWFW"
supabase = create_client(URL_SUPABASE, KEY_SUPABASE)

st.set_page_config(layout="wide", page_title="Axxo Trading")

if "usuario" not in st.session_state:
    st.session_state.usuario = None

# --- PANTALLA DE REGISTRO E INICIO DE SESIÓN ---
if st.session_state.usuario is None:
    st.title("🔐 Bienvenido a Axxo Trading")
    st.write("Crea tu cuenta gratis o inicia sesión para acceder a los gráficos en vivo.")
    
    tab1, tab2 = st.tabs(["Iniciar Sesión", "Registrarse"])
    
    with tab1:
        email = st.text_input("Correo electrónico", key="l_email")
        password = st.text_input("Contraseña", type="password", key="l_pass")
        if st.button("Entrar"):
            try:
                res = supabase.auth.sign_in_with_password({"email": email, "password": password})
                st.session_state.usuario = res.user
                st.rerun()
            except Exception:
                st.error("Correo o contraseña incorrectos.")

    with tab2:
        new_email = st.text_input("Tu correo electrónico", key="r_email")
        new_pass = st.text_input("Contraseña (mínimo 6 caracteres)", type="password", key="r_pass")
        if st.button("Crear Cuenta"):
            try:
                supabase.auth.sign_up({"email": new_email, "password": new_pass})
                st.success("¡Cuenta creada! Revisa tu correo para confirmarla o inicia sesión.")
            except Exception as e:
                st.error(f"No se pudo registrar: {e}")

# --- PLATAFORMA PRIVADA PARA USUARIOS REGISTRADOS ---
else:
    st.sidebar.write(f"👤 Usuario: **{st.session_state.usuario.email}**")
    if st.sidebar.button("Cerrar Sesión"):
        supabase.auth.sign_out()
        st.session_state.usuario = None
        st.rerun()

    st.title("📈 Axxo Trading: Materias Primas y Acciones")
    mercado = st.sidebar.radio("Selecciona el mercado:", ["Materias Primas", "Acciones"])

    materias_primas = {
        "Oro (Gold)": "GC=F", "Plata (Silver)": "SI=F", "Petróleo WTI": "CL=F",
        "Petróleo Brent": "BZ=F", "Gas Natural": "NG=F", "Cobre (Copper)": "HG=F", "Café (Coffee)": "KC=F"
    }
    acciones = {
        "Apple (AAPL)": "AAPL", "Microsoft (MSFT)": "MSFT", "NVIDIA (NVDA)": "NVDA",
        "Tesla (TSLA)": "TSLA", "Ecopetrol ADR (EC)": "EC", "Bancolombia ADR (CIB)": "CIB"
    }

    if mercado == "Materias Primas":
        nombre_activo = st.sidebar.selectbox("Elige una Materia Prima:", list(materias_primas.keys()))
        simbolo = materias_primas[nombre_activo]
    else:
        nombre_activo = st.sidebar.selectbox("Elige una Acción:", list(acciones.keys()))
        simbolo = acciones[nombre_activo]

    simbolo_manual = st.sidebar.text_input("O escribe otro símbolo manual:", "")
    if simbolo_manual.strip() != "":
        simbolo = simbolo_manual.strip().upper()
        nombre_activo = simbolo

    periodo = st.sidebar.selectbox("Periodo:", ["1mo", "3mo", "6mo", "1y"], index=2)
    datos = yf.download(simbolo, period=periodo, interval="1d")
    if hasattr(datos.columns, 'levels'):
        datos.columns = datos.columns.get_level_values(0)

    if not datos.empty:
        precio_actual = float(datos['Close'].iloc[-1])
        precio_anterior = float(datos['Close'].iloc[-2])
        variacion = precio_actual - precio_anterior
        porcentaje = (variacion / precio_anterior) * 100

        st.metric(label=f"Precio Actual ({nombre_activo})", value=f"${precio_actual:,.2f}", delta=f"{variacion:,.2f} ({porcentaje:.2f}%)")

        fig = go.Figure(data=[go.Candlestick(
            x=datos.index, open=datos['Open'], high=datos['High'], low=datos['Low'], close=datos['Close']
        )])
        fig.update_layout(title=f"Gráfico de Velas - {nombre_activo} ({simbolo})", xaxis_rangeslider_visible=False, template="plotly_dark", height=600)
        st.plotly_chart(fig, use_container_width=True)
