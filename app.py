import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
from supabase import create_client

URL_SUPA = "https://" + "aojypwzpjtshneuufavf" + ".supabase.co"
supabase = create_client(URL_SUPA, "sb_publishable_8aFGiCOCuwKgUK1rn3OMlQ_2bB3mWFW")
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
        st.title("🔐 Bienvenido a Axxo Trading")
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
        st.markdown("""
        <div style="background:linear-gradient(145deg,#111827,#0b0f19);border:1px solid #1f2937;border-radius:16px;padding:20px;text-align:center;margin-top:20px;">
        <svg viewBox="0 0 400 260" width="100%" xmlns="http://w3.org">
          <rect x="70" y="30" width="260" height="145" rx="10" fill="#1e293b" stroke="#38bdf8" stroke-width="3"/>
          <rect x="82" y="42" width="236" height="120" rx="4" fill="#0f172a"/>
          <line x1="115" y1="70" x2="115" y2="140" stroke="#22c55e" stroke-width="2"/><rect x="109" y="85" width="12" height="40" fill="#22c55e"/>
          <line x1="145" y1="60" x2="145" y2="130" stroke="#ef4444" stroke-width="2"/><rect x="139" y="75" width="12" height="35" fill="#ef4444"/>
          <line x1="175" y1="55" x2="175" y2="125" stroke="#22c55e" stroke-width="2"/><rect x="169" y="65" width="12" height="45" fill="#22c55e"/>
          <line x1="205" y1="50" x2="205" y2="115" stroke="#22c55e" stroke-width="2"/><rect x="199" y="58" width="12" height="42" fill="#22c55e"/>
          <polyline points="115,105 145,92 175,85 205,70 285,55" fill="none" stroke="#38bdf8" stroke-width="2.5"/>
          <rect x="230" y="75" width="75" height="65" rx="6" fill="#1e293b" stroke="#334155"/>
          <text x="240" y="96" fill="#38bdf8" font-size="11" font-family="sans-serif" font-weight="bold">AXXO AI</text>
          <text x="240" y="114" fill="#22c55e" font-size="11" font-family="sans-serif">CICLO 48H</text>
          <text x="240" y="130" fill="#94a3b8" font-size="10" font-family="sans-serif">ACTIVO</text>
          <rect x="45" y="175" width="310" height="10" rx="5" fill="#475569"/>
          <circle cx="200" cy="145" r="24" fill="#cbd5e1"/>
          <path d="M150,245 C150,195 250,195 250,245 Z" fill="#334155"/>
        </svg>
        <p style="color:#9ca3af;font-size:13px;margin-top:10px;"><b>Axxo Trading</b> — Ejecución Algorítmica y Análisis en Mercados Globales</p>
        </div>
        """, unsafe_allow_html=True)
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
