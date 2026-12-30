import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
from supabase import create_client

supabase = create_client("https://supabase.co", "sb_publishable_8aFGiCOCuwKgUK1rn3OMlQ_2bB3mWFW")
st.set_page_config(layout="wide", page_title="Axxo Trading")
st.markdown("<style>[data-testid='manage-app-button'], .stDeployButton, #MainMenu {display: none !important;} footer {visibility: hidden !important;}</style>", unsafe_allow_html=True)

for k, v in [("usuario", None), ("saldo", 10000.0), ("posiciones", []), ("historial", []), ("perfil", {"nombre": "", "telefono": "", "pais": "Colombia"})]:
    if k not in st.session_state:
        st.session_state[k] = v

def obtener_velas(simbolo):
    try:
        datos = yf.download(simbolo, period="1d", interval="5m", progress=False)
        if hasattr(datos.columns, 'levels'):
            datos.columns = datos.columns.get_level_values(0)
        if datos.empty:
            datos = yf.download(simbolo, period="5d", interval="1h", progress=False)
            if hasattr(datos.columns, 'levels'):
                datos.columns = datos.columns.get_level_values(0)
        return datos
    except Exception:
        return None

if st.session_state.usuario is None:
    col1, col2 = st.columns([1.2, 1])
    with col1:
        st.title("🔐 Bienvenido a AXXO Trading")
        st.subheader("Opera con seguridad en los mercados financieros globales.")
        st.caption("⚠️ **Descargo de responsabilidad:** Operar con CFD puede llevar a la pérdida significativa de fondos. Opere con responsabilidad.")
        st.divider()
        t1, t2 = st.tabs(["Iniciar Sesion", "Registrarse"])
        with t1:
            em = st.text_input("Correo electronico", key="le")
            pw = st.text_input("Contrasena", type="password", key="lp")
            if st.button("Entrar"):
                try:
                    st.session_state.usuario = supabase.auth.sign_in_with_password({"email": em, "password": pw}).user
                    st.rerun()
                except Exception:
                    st.error("Correo o contrasena incorrectos.")
        with t2:
            nem = st.text_input("Tu correo electronico", key="re")
            npw = st.text_input("Contrasena (minimo 6 caracteres)", type="password", key="rp")
            ok = st.checkbox("Acepto los Terminos Legales, Politicas AML/KYC y advertencias de riesgo conforme a IOSCO.")
            if st.button("Crear Cuenta"):
                if not ok:
                    st.warning("Marca la casilla legal para continuar.")
                else:
                    try:
                        supabase.auth.sign_up({"email": nem, "password": npw})
                        st.success("Cuenta creada! Ya puedes iniciar sesion.")
                    except Exception as e:
                        st.error(f"Error: {e}")
    with col2:
        try:
            st.image("portada.jpg", caption="Axxo Trading — Tecnología Algorítmica Global", use_container_width=True)
        except Exception:
            st.info("💻 **Axxo Trading:** Sube el archivo `portada.jpg` a tu repositorio en GitHub para mostrar tu imagen aquí.")
else:
    st.sidebar.write(f"👤 **{st.session_state.usuario.email}**")
    st.sidebar.metric("💰 Saldo Disponible", f"${st.session_state.saldo:,.2f} USD")
    sec = st.sidebar.radio("Menu:", ["📈 Mercados", "👤 Informacion Personal", "💳 Depositos", "💸 Retiros", "⚖️ Apartado Legal"])
    st.sidebar.divider()
    if st.sidebar.button("Cerrar Sesion"):
        supabase.auth.sign_out()
        st.session_state.usuario = None
        st.rerun()

    if sec == "📈 Mercados":
        st.title("🤖 Axxo AI Trading: Mercados en Vivo (Ciclo 48H)")
        merc = st.sidebar.radio("Mercado:", ["Materias Primas", "Acciones"])
        activos = {"Oro": "GC=F", "Plata": "SI=F", "Petroleo WTI": "CL=F", "Gas Natural": "NG=F", "Cafe": "KC=F"} if merc == "Materias Primas" else {"Apple": "AAPL", "Microsoft": "MSFT", "NVIDIA": "NVDA", "Tesla": "TSLA", "Ecopetrol": "EC", "Bancolombia": "CIB"}
        nom_act = st.sidebar.selectbox("Activo:", list(activos.keys()))
        simb = activos[nom_act]
        st.info("⏱️ **Modalidad Operativa Axxo Trading:** Por tratarse de mercados de **Materias Primas y Acciones**, Axxo Trading opera en ciclos programados de **48 horas (48H)**.")

        @st.fragment(run_every=10)
        def panel_vivo():
            df = obtener_velas(simb)
            if df is not None and not df.empty:
                p, ap = float(df['Close'].iloc[-1]), float(df['Open'].iloc[0])
                var = ((p - ap) / ap) * 100
                with st.container(border=True):
                    st.subheader(f"🧠 Agente IA Axxo — {nom_act} ({simb}) • EN VIVO 🟢")
                    c1, c2, c3 = st.columns(3)
                    c1.metric("Precio en Vivo", f"${p:,.2f} USD", f"{var:+.2f}%")
                    c2.metric("Ciclo de Operación", "48 Horas", "Materias Primas / Acciones")
                    c3.metric("Señal Algorítmica IA", "ALCISTA (COMPRA)" if var >= 0 else "BAJISTA (VENTA)", "En tiempo real")
                fig = go.Figure(data=[go.Candlestick(x=df.index, open=df['Open'], high=df['High'], low=df['Low'], close=df['Close'], increasing_line_color='#00ff88', decreasing_line_color='#ff4444')])
                fig.update_layout(title=f"Velas Japonesas en Vivo - {nom_act}", xaxis_rangeslider_visible=False, template="plotly_dark", height=420, margin=dict(l=10, r=10, t=40, b=10))
                st.plotly_chart(fig, use_container_width=True)
                st.subheader("⚡ Ejecutar Orden (Ciclo 48H)")
                col_m, col_c, col_v = st.columns([2, 1, 1])
                monto = col_m.number_input("Monto (USD):", min_value=10.0, max_value=max(10.0, float(st.session_state.saldo)), value=min(500.0, max(10.0, float(st.session_state.saldo))), key="mop")
                if col_c.button("🟢 COMPRAR (48H)", use_container_width=True) and monto <= st.session_state.saldo:
                    st.session_state.saldo -= monto
                    st.session_state.posiciones.append({"activo": nom_act, "simbolo": simb, "tipo": "COMPRA (48H)", "monto": monto, "entrada": p})
                    st.rerun()
                if col_v.button("🔴 VENDER (48H)", use_container_width=True) and monto <= st.session_state.saldo:
                    st.session_state.saldo -= monto
                    st.session_state.posiciones.append({"activo": nom_act, "simbolo": simb, "tipo": "VENTA (48H)", "monto": monto, "entrada": p})
                    st.rerun()
                if st.session_state.posiciones:
                    st.subheader("📊 Posiciones Activas (Ciclo 48H)")
                    for i, pos in enumerate(st.session_state.posiciones):
                        pref = p if pos['simbolo'] == simb else pos['entrada']
                        gan = pos['monto'] * (((pref - pos['entrada']) / pos['entrada']) * (-1 if "VENTA" in pos['tipo'] else 1))
                        ca, cb, cc = st.columns([3, 2, 1])
                        ca.write(f"**{pos['tipo']}** {pos['activo']} (Entrada: ${pos['entrada']:,.2f})")
                        cb.write(f"Rendimiento: **${gan:+,.2f} USD**")
                        if cc.button("Liquidar", key=f"c_{i}"):
                            st.session_state.saldo += pos['monto'] + gan
                            st.session_state.posiciones.pop(i)
                            st.rerun()
            else:
                st.warning("Sincronizando flujo de velas en vivo...")
        panel_vivo()

    elif sec == "👤 Informacion Personal":
        st.title("👤 Información Personal")
        st.write(f"**Correo:** {st.session_state.usuario.email}")
        with st.form("fp"):
            nom = st.text_input("Nombre completo:", value=st.session_state.perfil["nombre"])
            tel = st.text_input("Telefono:", value=st.session_state.perfil["telefono"])
            pais = st.selectbox("Pais:", ["Colombia", "Mexico", "Argentina", "Espana", "Chile", "Peru", "Otro"])
            if st.form_submit_button("Guardar Datos"):
                st.session_state.perfil = {"nombre": nom, "telefono": tel, "pais": pais}
                st.success("Guardado correctamente.")

    elif sec == "💳 Depositos":
        st.title("💳 Depósitos")
        met = st.selectbox("Metodo:", ["USDT (Red TRC20)", "PayPal"])
        st.write("Billetera USDT (TRC20):" if "USDT" in met else "Cuenta PayPal:")
        st.code("T9yD14Nj9j7xAB4dbGeiX9h8unkKHxuWwb" if "USDT" in met else "pagos@axxo-trading.com")
        m_dep = st.number_input("Monto (USD):", min_value=10.0, max_value=50000.0, value=1000.0)
        if st.button("Registrar Deposito"):
            st.session_state.saldo += m_dep
            st.session_state.historial.append(f"Deposito ({met}): +${m_dep:,.2f}")
            st.rerun()

    elif sec == "💸 Retiros":
        st.title("💸 Retiros en USDT (TRC20) y PayPal")
        st.write(f"Saldo disponible para retiro: **${st.session_state.saldo:,.2f} USD**")
        m_ret = st.selectbox("Selecciona el método de retiro:", ["USDT (Red TRC20)", "PayPal"])
        dest = st.text_input("Ingresa tu dirección de billetera USDT (Red TRC20):" if "USDT" in m_ret else "Ingresa tu correo electrónico de PayPal:")
        val_ret = st.number_input("Monto a retirar (USD):", min_value=10.0, max_value=max(10.0, float(st.session_state.saldo)), value=min(100.0, max(10.0, float(st.session_state.saldo))))
        if st.button("Solicitar Retiro"):
            if dest.strip() == "":
                st.error("Por favor ingresa tu billetera USDT TRC20 o tu correo de PayPal.")
            elif val_ret <= st.session_state.saldo:
                st.session_state.saldo -= val_ret
                st.session_state.historial.append(f"Retiro ({m_ret}): -${val_ret:,.2f} -> {dest}")
                st.rerun()
        for h in reversed(st.session_state.historial):
            st.write(f"• {h}")

