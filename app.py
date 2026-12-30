import streamlit as st
import yfinance as yf
from supabase import create_client

URL_SUPABASE = "https://" + "aojypwzpjtshneuufavf" + ".supabase.co"
KEY_SUPABASE = "sb_publishable_8aFGiCOCuwKgUK1rn3OMlQ_2bB3mWFW"
supabase = create_client(URL_SUPABASE, KEY_SUPABASE)

st.set_page_config(layout="wide", page_title="AXXO TRADING")

if "usuario" not in st.session_state:
    st.session_state.usuario = None
if "saldo" not in st.session_state:
    st.session_state.saldo = 10000.0
if "posiciones" not in st.session_state:
    st.session_state.posiciones = []
if "historial" not in st.session_state:
    st.session_state.historial = []
if "perfil" not in st.session_state:
    st.session_state.perfil = {"nombre": "", "telefono": "", "pais": "Colombia"}

@st.cache_data(ttl=60)
def cargar_datos_ia(simbolo):
    try:
        datos = yf.download(simbolo, period="5d", interval="1d", progress=False)
        if hasattr(datos.columns, 'levels'):
            datos.columns = datos.columns.get_level_values(0)
        if not datos.empty and len(datos) >= 2:
            actual = float(datos['Close'].iloc[-1])
            anterior = float(datos['Close'].iloc[-2])
            variacion = ((actual - anterior) / anterior) * 100
            return actual, variacion
        elif not datos.empty:
            return float(datos['Close'].iloc[-1]), 0.0
        return None, None
    except Exception:
        return None, None

if st.session_state.usuario is None:
    st.title("🔐 Bienvenido a Axxo Trading")
    st.subheader("Opera con seguridad en los mercados financieros globales.")
    st.caption("⚠️ **Descargo de responsabilidad:** Operar con CFD puede llevar a la pérdida significativa de fondos. Opere con responsabilidad.")
    st.divider()
    
    tab1, tab2 = st.tabs(["Iniciar Sesion", "Registrarse"])
    with tab1:
        email = st.text_input("Correo electronico", key="l_email")
        password = st.text_input("Contrasena", type="password", key="l_pass")
        if st.button("Entrar"):
            try:
                res = supabase.auth.sign_in_with_password({"email": email, "password": password})
                st.session_state.usuario = res.user
                st.rerun()
            except Exception:
                st.error("Correo o contrasena incorrectos.")
    with tab2:
        new_email = st.text_input("Tu correo electronico", key="r_email")
        new_pass = st.text_input("Contrasena (minimo 6 caracteres)", type="password", key="r_pass")
        acepto = st.checkbox("Acepto los Terminos Legales y el Descargo de Responsabilidad.")
        if st.button("Crear Cuenta"):
            if not acepto:
                st.warning("Marca la casilla legal para continuar.")
            else:
                try:
                    supabase.auth.sign_up({"email": new_email, "password": new_pass})
                    st.success("Cuenta creada! Ya puedes iniciar sesion.")
                except Exception as e:
                    st.error(f"Error: {e}")
else:
    st.sidebar.write(f"👤 **{st.session_state.usuario.email}**")
    st.sidebar.metric("💰 Saldo Disponible", f"${st.session_state.saldo:,.2f} USD")
    seccion = st.sidebar.radio("Menu:", ["📈 Mercados", "👤 Informacion Personal", "💳 Depositos", "💸 Retiros", "⚖️ Apartado Legal"])
    st.sidebar.divider()
    if st.sidebar.button("Cerrar Sesion"):
        supabase.auth.sign_out()
        st.session_state.usuario = None
        st.rerun()

    if seccion == "📈 Mercados":
        st.title("🤖 Axxo AI Trading: Motor Algorítmico")
        mercado = st.sidebar.radio("Mercado:", ["Materias Primas", "Acciones"])
        
        materias = {"Oro": "GC=F", "Plata": "SI=F", "Petroleo WTI": "CL=F", "Gas Natural": "NG=F", "Cafe": "KC=F"}
        acciones = {"Apple": "AAPL", "Microsoft": "MSFT", "NVIDIA": "NVDA", "Tesla": "TSLA", "Ecopetrol": "EC", "Bancolombia": "CIB"}
        
        if mercado == "Materias Primas":
            nombre_activo = st.sidebar.selectbox("Materia Prima:", list(materias.keys()))
            simbolo = materias[nombre_activo]
        else:
            nombre_activo = st.sidebar.selectbox("Accion:", list(acciones.keys()))
            simbolo = acciones[nombre_activo]

        precio, variacion = cargar_datos_ia(simbolo)

        # Panel Visual del Agente de IA (Reemplaza al grafico)
        st.info("⏱️ **Modalidad Operativa Axxo Trading:** Por tratarse de mercados de **Materias Primas y Acciones**, Axxo Trading opera exclusivamente en ciclos programados de **48 horas (48H)**.")

        if precio is not None:
            with st.container(border=True):
                st.subheader(f"🧠 Agente IA Axxo — Análisis Activo: {nombre_activo} ({simbolo})")
                col_ia1, col_ia2, col_ia3 = st.columns(3)
                col_ia1.metric("Cotización Indexada", f"${precio:,.2f} USD", f"{variacion:+.2f}%")
                col_ia2.metric("Ventana de Ejecución", "48 Horas", "Ciclo Institucional")
                senal = "ALCISTA (COMPRA)" if variacion >= 0 else "BAJISTA (VENTA)"
                col_ia3.metric("Lectura Algorítmica", senal, "Motor Activo")
                
                st.caption(f"🟢 **Estado del Agente:** Monitoreando liquidez y volatilidad institucional en **{nombre_activo}**. La orden ejecutada permanecerá bajo gestión algorítmica durante el ciclo estándar de **48H**.")

            st.subheader("⚡ Ejecutar Orden (Ciclo 48H)")
            c1, c2, c3 = st.columns([2, 1, 1])
            with c1:
                monto = st.number_input("Monto de inversión (USD):", min_value=10.0, max_value=max(10.0, float(st.session_state.saldo)), value=min(500.0, max(10.0, float(st.session_state.saldo))))
            with c2:
                st.write("")
                st.write("")
                if st.button("🟢 COMPRAR (48H)", use_container_width=True) and monto <= st.session_state.saldo:
                    st.session_state.saldo -= monto
                    st.session_state.posiciones.append({"activo": nombre_activo, "simbolo": simbolo, "tipo": "COMPRA (48H)", "monto": monto, "entrada": precio})
                    st.rerun()
            with c3:
                st.write("")
                st.write("")
                if st.button("🔴 VENDER (48H)", use_container_width=True) and monto <= st.session_state.saldo:
                    st.session_state.saldo -= monto
                    st.session_state.posiciones.append({"activo": nombre_activo, "simbolo": simbolo, "tipo": "VENTA (48H)", "monto": monto, "entrada": precio})
                    st.rerun()

            if st.session_state.posiciones:
                st.subheader("📊 Posiciones Activas en Ciclo 48H")
                for i, pos in enumerate(st.session_state.posiciones):
                    p_ref = precio if pos['simbolo'] == simbolo else pos['entrada']
                    pct = ((p_ref - pos['entrada']) / pos['entrada']) * (-1 if "VENTA" in pos['tipo'] else 1)
                    gan = pos['monto'] * pct
                    col_a, col_b, col_c = st.columns([3, 2, 1])
                    col_a.write(f"**{pos['tipo']}** {pos['activo']} (Entrada: ${pos['entrada']:,.2f})")
                    col_b.write(f"Rendimiento Actual: **${gan:+,.2f} USD**")
                    if col_c.button("Liquidar", key=f"c_{i}"):
                        st.session_state.saldo += pos['monto'] + gan
                        st.session_state.posiciones.pop(i)
                        st.rerun()
        else:
            st.warning("El Agente IA está sincronizando la cotización de este activo. Intenta de nuevo en unos segundos.")

    elif seccion == "👤 Informacion Personal":
        st.title("👤 Información Personal")
        st.write(f"**Correo:** {st.session_state.usuario.email}")
        with st.form("f_perfil"):
            nom = st.text_input("Nombre completo:", value=st.session_state.perfil["nombre"])
            tel = st.text_input("Telefono:", value=st.session_state.perfil["telefono"])
            pais = st.selectbox("Pais:", ["Colombia", "Mexico", "Argentina", "Espana", "Chile", "Peru", "Otro"])
            if st.form_submit_button("Guardar Datos"):
                st.session_state.perfil = {"nombre": nom, "telefono": tel, "pais": pais}
                st.success("Guardado correctamente.")

    elif seccion == "💳 Depositos":
        st.title("💳 Depósitos")
        met = st.selectbox("Metodo:", ["USDT (Red TRC20)", "PayPal"])
        if "USDT" in met:
            st.write("Billetera USDT (TRC20):")
            st.code("T9yD14Nj9j7xAB4dbGeiX9h8unkKHxuWwb")
            m_dep = st.number_input("Monto USDT:", min_value=10.0, max_value=50000.0, value=1000.0)
            if st.button("Registrar Deposito USDT"):
                st.session_state.saldo += m_dep
                st.session_state.historial.append(f"Deposito USDT: +${m_dep:,.2f}")
                st.rerun()
        else:
            st.write("Cuenta PayPal:")
            st.code("pagos@axxo-trading.com")
            m_pp = st.number_input("Monto USD:", min_value=10.0, max_value=50000.0, value=500.0)
            if st.button("Registrar Deposito PayPal"):
                st.session_state.saldo += m_pp
                st.session_state.historial.append(f"Deposito PayPal: +${m_pp:,.2f}")
                st.rerun()

    elif seccion == "💸 Retiros":
        st.title("💸 Retiros")
        st.write(f"Saldo disponible: **${st.session_state.saldo:,.2f} USD**")
        m_ret = st.selectbox("Metodo:", ["USDT (TRC20)", "PayPal"])
        dest = st.text_input("Tu billetera USDT o correo PayPal:")
        val_ret = st.number_input("Monto a retirar:", min_value=10.0, max_value=max(10.0, float(st.session_state.saldo)), value=min(100.0, max(10.0, float(st.session_state.saldo))))
        if st.button("Solicitar Retiro"):
            if dest.strip() == "":
                st.error("Ingresa un destino.")
            elif val_ret <= st.session_state.saldo:
                st.session_state.saldo -= val_ret
