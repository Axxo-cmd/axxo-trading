import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
from supabase import create_client

URL_SUPABASE = "https://" + "aojypwzpjtshneuufavf" + ".supabase.co"
KEY_SUPABASE = "sb_publishable_8aFGiCOCuwKgUK1rn3OMlQ_2bB3mWFW"
supabase = create_client(URL_SUPABASE, KEY_SUPABASE)

st.set_page_config(layout="wide", page_title="Axxo Trading")st.set_page_config(layout="wide", page_title="Axxo Trading")

st.markdown("""
    <style>
    [data-testid="manage-app-button"] {display: none !important;}
    .stDeployButton {display: none !important;}
    footer {visibility: hidden !important;}
    #MainMenu {visibility: hidden !important;}
    </style>
""", unsafe_allow_html=True)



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

def obtener_velas_en_vivo(simbolo):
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
    col_izq, col_der = st.columns([1.2, 1])
    with col_izq:
        st.title("🔐 Bienvenido a AXXO Trading")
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
            acepto = st.checkbox("Acepto los Terminos Legales, Politicas AML/KYC y advertencias de riesgo conforme a IOSCO.")
            if st.button("Crear Cuenta"):
                if not acepto:
                    st.warning("Marca la casilla legal para continuar.")
                else:
                    try:
                        supabase.auth.sign_up({"email": new_email, "password": new_pass})
                        st.success("Cuenta creada! Ya puedes iniciar sesion.")
                    except Exception as e:
                        st.error(f"Error: {e}")
                    st.image("portada.jpg", caption="Axxo Trading — Tecnología Algorítmica y Ejecución en Mercados Globales", use_container_width=True)

        st.image("https://unsplash.com", caption="Axxo Trading — Tecnología Algorítmica y Ejecución en Mercados Globales", use_container_width=True)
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
        st.title("🤖 Axxo AI Trading: Mercados en Vivo (Ciclo 48H)")
        mercado = st.sidebar.radio("Mercado:", ["Materias Primas", "Acciones"])
        
        materias = {"Oro": "GC=F", "Plata": "SI=F", "Petroleo WTI": "CL=F", "Gas Natural": "NG=F", "Cafe": "KC=F"}
        acciones = {"Apple": "AAPL", "Microsoft": "MSFT", "NVIDIA": "NVDA", "Tesla": "TSLA", "Ecopetrol": "EC", "Bancolombia": "CIB"}
        
        if mercado == "Materias Primas":
            nombre_activo = st.sidebar.selectbox("Materia Prima:", list(materias.keys()))
            simbolo = materias[nombre_activo]
        else:
            nombre_activo = st.sidebar.selectbox("Accion:", list(acciones.keys()))
            simbolo = acciones[nombre_activo]

        st.info("⏱️ **Modalidad Operativa Axxo Trading:** Por tratarse de mercados de **Materias Primas y Acciones**, Axxo Trading opera en ciclos programados de **48 horas (48H)**.")

        @st.fragment(run_every=10)
        def panel_en_vivo():
            datos = obtener_velas_en_vivo(simbolo)
            if datos is not None and not datos.empty:
                precio = float(datos['Close'].iloc[-1])
                apertura = float(datos['Open'].iloc[0])
                variacion = ((precio - apertura) / apertura) * 100

                with st.container(border=True):
                    st.subheader(f"🧠 Agente IA Axxo — {nombre_activo} ({simbolo}) • EN VIVO 🟢")
                    c_ia1, c_ia2, c_ia3 = st.columns(3)
                    c_ia1.metric("Precio en Vivo", f"${precio:,.2f} USD", f"{variacion:+.2f}%")
                    c_ia2.metric("Ciclo de Operación", "48 Horas", "Materias Primas / Acciones")
                    senal = "ALCISTA (COMPRA)" if variacion >= 0 else "BAJISTA (VENTA)"
                    c_ia3.metric("Señal Algorítmica IA", senal, "Actualización automática")

                fig = go.Figure(data=[go.Candlestick(
                    x=datos.index,
                    open=datos['Open'],
                    high=datos['High'],
                    low=datos['Low'],
                    close=datos['Close'],
                    increasing_line_color='#00ff88',
                    decreasing_line_color='#ff4444'
                )])
                fig.update_layout(
                    title=f"Velas Japonesas en Vivo - {nombre_activo}",
                    xaxis_rangeslider_visible=False,
                    template="plotly_dark",
                    height=430,
                    margin=dict(l=10, r=10, t=40, b=10)
                )
                st.plotly_chart(fig, use_container_width=True)

                st.subheader("⚡ Ejecutar Orden (Ciclo 48H)")
                c1, c2, c3 = st.columns([2, 1, 1])
                with c1:
                    monto = st.number_input("Monto (USD):", min_value=10.0, max_value=max(10.0, float(st.session_state.saldo)), value=min(500.0, max(10.0, float(st.session_state.saldo))), key="monto_op")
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
                    st.subheader("📊 Posiciones Activas (Ciclo 48H)")
                    for i, pos in enumerate(st.session_state.posiciones):
                        p_ref = precio if pos['simbolo'] == simbolo else pos['entrada']
                        pct = ((p_ref - pos['entrada']) / pos['entrada']) * (-1 if "VENTA" in pos['tipo'] else 1)
                        gan = pos['monto'] * pct
                        col_a, col_b, col_c = st.columns([3, 2, 1])
                        col_a.write(f"**{pos['tipo']}** {pos['activo']} (Entrada: ${pos['entrada']:,.2f})")
                        col_b.write(f"Rendimiento en Vivo: **${gan:+,.2f} USD**")
                        if col_c.button("Liquidar", key=f"c_{i}"):
                            st.session_state.saldo += pos['monto'] + gan
                            st.session_state.posiciones.pop(i)
                            st.rerun()
            else:
                st.warning("Sincronizando flujo de velas en vivo...")

        panel_en_vivo()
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
            st.code("")
            m_dep = st.number_input("Monto USDT:", min_value=10.0, max_value=50000.0, value=1000.0)
            if st.button("Registrar Deposito USDT"):
                st.session_state.saldo += m_dep
                st.session_state.historial.append(f"Deposito USDT (TRC20): +${m_dep:,.2f}")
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
        st.title("💸 Retiros en USDT (TRC20) y PayPal")
        st.write(f"Saldo disponible para retiro: **${st.session_state.saldo:,.2f} USD**")
        m_ret = st.selectbox("Selecciona el método de retiro:", ["USDT (Red TRC20)", "PayPal"])
        if "USDT" in m_ret:
            dest = st.text_input("Ingresa tu dirección de billetera USDT (Red TRC20):")
        else:
            dest = st.text_input("Ingresa tu correo electrónico de PayPal:")
        val_ret = st.number_input("Monto a retirar (USD):", min_value=10.0, max_value=max(10.0, float(st.session_state.saldo)), value=min(100.0, max(10.0, float(st.session_state.saldo))))
        if st.button("Solicitar Retiro"):
            if dest.strip() == "":
                st.error("Por favor ingresa tu billetera USDT TRC20 o tu correo de PayPal.")
            elif val_ret <= st.session_state.saldo:
                st.session_state.saldo -= val_ret
                st.session_state.historial.append(f"Retiro ({m_ret}): -${val_ret:,.2f} -> {dest}")
                st.success(f"Solicitud de retiro por ${val_ret:,.2f} USD vía {m_ret} registrada correctamente.")
                st.rerun()
        if st.session_state.historial:
            st.subheader("📋 Historial de Movimientos")
            for h in reversed(st.session_state.historial):
                st.write(f"• {h}")

    elif seccion == "⚖️ Apartado Legal":
        st.title("⚖️ Apartado Legal, Políticas AML/KYC y Estándares IOSCO")
        st.warning("⚠️ **Advertencia General de Riesgo sobre CFD:** Operar con Contratos por Diferencia (CFD) conlleva un riesgo sustancial debido a la naturaleza volátil de estos instrumentos, que puede dar lugar a pérdidas significativas. Como producto apalancado, los CFD pueden provocar la disminución total o parcial de su capital, ya que el apalancamiento amplifica tanto los beneficios como las pérdidas. Además, al operar con CFD, usted no posee ni obtiene ningún derecho sobre los activos subyacentes (materias primas o acciones). La negociación de CFD no es adecuada para todo el mundo. Las rentabilidades pasadas no constituyen un indicador de resultados futuros, y no puede garantizarse ninguna proyección algorítmica o afirmación futura.")
        st.info("**🌐 Divulgación de Riesgos (Lineamientos IOSCO):** Siguiendo las recomendaciones de la **Organización Internacional de Comisiones de Valores (IOSCO)** sobre productos apalancados y derivados OTC, Axxo Trading informa previamente los riesgos asociados a la volatilidad, los costos de ejecución y los ciclos operativos de **48 horas** aplicables a materias primas y acciones. Cada usuario debe operar únicamente con capital que pueda permitirse perder. Las señales del motor algorítmico tienen fines estrictamente analíticos y no constituyen asesoría financiera personalizada.")
        st.success("**🛡️ Política AML y KYC:** Conforme a los protocolos de **Conozca a su Cliente (KYC)** y **Prevención de Lavado de Activos (AML)**, AXXO Trading verifica la identidad y titularidad de las cuentas **PayPal** y billeteras **USDT (TRC20)** antes de procesar depósitos o retiros. Se prohíbe el uso de la plataforma para blanqueo de capitales o transacciones de terceros; los fondos deben provenir y enviarse únicamente a cuentas del mismo titular registrado.")
