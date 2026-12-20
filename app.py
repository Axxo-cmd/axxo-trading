import streamlit as st
import streamlit.components.v1 as components
import yfinance as yf
from supabase import create_client

URL_SUPABASE = "https://" + "aojypwzpjtshneuufavf" + ".supabase.co"
KEY_SUPABASE = "sb_publishable_8aFGiCOCuwKgUK1rn3OMlQ_2bB3mWFW"
supabase = create_client(URL_SUPABASE, KEY_SUPABASE)

st.set_page_config(layout="wide", page_title="Axxo Trading")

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

if st.session_state.usuario is None:
    st.title("🔐 Bienvenido a AXXO Trading")
    st.write("Plataforma de trading en tiempo real.")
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
        acepto = st.checkbox("Acepto los Terminos Legales.")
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
    st.sidebar.metric("💰 Saldo", f"${st.session_state.saldo:,.2f} USD")
    seccion = st.sidebar.radio("Menu:", ["📈 Mercados", "👤 Informacion Personal", "💳 Depositos", "💸 Retiros", "⚖️ Apartado Legal"])
    st.sidebar.divider()
    if st.sidebar.button("Cerrar Sesion"):
        supabase.auth.sign_out()
        st.session_state.usuario = None
        st.rerun()

    if seccion == "📈 Mercados (TradingView)":
        st.title("📈 Axxo Trading: Gráficos en Vivo")
        mercado = st.sidebar.radio("Mercado:", ["Materias Primas", "Acciones"])
        
        # Diccionario: Nombre -> (Simbolo TradingView, Simbolo Yahoo para calcular precio demo)
        materias = {
            "Oro (Gold)": ("OANDA:XAUUSD", "GC=F"),
            "Plata (Silver)": ("OANDA:XAGUSD", "SI=F"),
            "Petroleo WTI": ("TVC:USOIL", "CL=F"),
            "Gas Natural": ("TVC:NATURALGAS", "NG=F"),
            "Cafe": ("ICEUS:KC1!", "KC=F")
        }
        acciones = {
            "Apple (AAPL)": ("NASDAQ:AAPL", "AAPL"),
            "Microsoft (MSFT)": ("NASDAQ:MSFT", "MSFT"),
            "NVIDIA (NVDA)": ("NASDAQ:NVDA", "NVDA"),
            "Tesla (TSLA)": ("NASDAQ:TSLA", "TSLA"),
            "Ecopetrol (EC)": ("NYSE:EC", "EC"),
            "Bancolombia (CIB)": ("NYSE:CIB", "CIB")
        }

        if mercado == "Materias Primas":
            nombre_activo = st.sidebar.selectbox("Materia Prima:", list(materias.keys()))
            tv_simbolo, yf_simbolo = materias[nombre_activo]
        else:
            nombre_activo = st.sidebar.selectbox("Accion:", list(acciones.keys()))
            tv_simbolo, yf_simbolo = acciones[nombre_activo]

        # Widget Oficial de TradingView (Gratis)
        tv_html = f"""
        <div class="tradingview-widget-container">
          <div id="tradingview_chart"></div>
          <script type="text/javascript" src="https://tradingview.com"></script>
          <script type="text/javascript">
          new TradingView.widget({{
            "width": "100%",
            "height": 500,
            "symbol": "{tv_simbolo}",
            "interval": "D",
            "timezone": "America/Bogota",
            "theme": "dark",
            "style": "1",
            "locale": "es",
            "enable_publishing": false,
            "allow_symbol_change": true,
            "container_id": "tradingview_chart"
          }});
          </script>
        </div>
        """
        components.html(tv_html, height=510)

        # Obtener precio de referencia para simular operaciones
        datos = yf.download(yf_simbolo, period="5d", interval="1d")
        if hasattr(datos.columns, 'levels'):
            datos.columns = datos.columns.get_level_values(0)
        precio = float(datos['Close'].iloc[-1]) if not datos.empty else 100.0

        st.subheader(f"⚡ Operar en Modo Simulación — {nombre_activo} (Ref: ${precio:,.2f} USD)")
        c1, c2, c3 = st.columns([2, 1, 1])
        with c1:
            monto = st.number_input("Monto (USD):", min_value=10.0, max_value=max(10.0, float(st.session_state.saldo)), value=min(500.0, max(10.0, float(st.session_state.saldo))))
        with c2:
            st.write("")
            st.write("")
            if st.button("🟢 COMPRAR", use_container_width=True) and monto <= st.session_state.saldo:
                st.session_state.saldo -= monto
                st.session_state.posiciones.append({"activo": nombre_activo, "simbolo": yf_simbolo, "tipo": "COMPRA", "monto": monto, "entrada": precio})
                st.rerun()
        with c3:
            st.write("")
            st.write("")
            if st.button("🔴 VENDER", use_container_width=True) and monto <= st.session_state.saldo:
                st.session_state.saldo -= monto
                st.session_state.posiciones.append({"activo": nombre_activo, "simbolo": yf_simbolo, "tipo": "VENTA", "monto": monto, "entrada": precio})
                st.rerun()

        if st.session_state.posiciones:
            st.subheader("📊 Posiciones Abiertas")
            for i, pos in enumerate(st.session_state.posiciones):
                p_ref = precio if pos['simbolo'] == yf_simbolo else pos['entrada']
                pct = ((p_ref - pos['entrada']) / pos['entrada']) * (-1 if pos['tipo'] == "VENTA" else 1)
                gan = pos['monto'] * pct
                col_a, col_b, col_c = st.columns([3, 2, 1])
                col_a.write(f"**{pos['tipo']}** {pos['activo']} (Entrada: ${pos['entrada']:,.2f})")
                col_b.write(f"Resultado Virtual: **${gan:+,.2f} USD**")
                if col_c.button("Cerrar", key=f"c_{i}"):
                    st.session_state.saldo += pos['monto'] + gan
                    st.session_state.posiciones.pop(i)
                    st.rerun()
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

    elif seccion == "💳 Depositos (Demo)":
        st.title("💳 Depósitos (Entorno de Pruebas)")
        st.info("⚠️ Aviso: Simulador educativo. No envíes dinero ni criptomonedas reales.")
        met = st.selectbox("Metodo:", ["USDT (Red TRC20 - Prueba)", "PayPal (Sandbox)"])
        if "USDT" in met:
            st.write("Billetera USDT (TRC20)")
            st.code("TX4xMJotehhq5rzRvyJDA2gksAgdSgQcE3")
            m_dep = st.number_input("Monto virtual USDT:", min_value=10.0, max_value=50000.0, value=1000.0)
            if st.button("Deposito USDT"):
                st.session_state.saldo += m_dep
                st.session_state.historial.append(f"Deposito USDT: +${m_dep:,.2f}")
                st.rerun()
        else:
            st.write("Cuenta PayPal:")
            st.code("SOLICITAR AL DEPARTAMENTO DE ATENCION AL INVERSIONISTA")
            m_pp = st.number_input("Monto virtual USD:", min_value=10.0, max_value=50000.0, value=500.0)
            if st.button("Simular Deposito PayPal"):
                st.session_state.saldo += m_pp
                st.session_state.historial.append(f"Deposito Virtual PayPal: +${m_pp:,.2f}")
                st.rerun()

    elif seccion == "💸 Retiros":
        st.title("💸 Retiros")
        st.write(f"Saldo virtual disponible: **${st.session_state.saldo:,.2f} USD**")
        m_ret = st.selectbox("Metodo:", ["USDT (TRC20)", "PayPal"])
        dest = st.text_input("Tu billetera USDT o correo PayPal de prueba:")
        val_ret = st.number_input("Monto virtual a retirar:", min_value=10.0, max_value=max(10.0, float(st.session_state.saldo)), value=min(100.0, max(10.0, float(st.session_state.saldo))))
        if st.button("Solicitar Retiro"):
            if dest.strip() == "":
                st.error("Ingresa un destino.")
            elif val_ret <= st.session_state.saldo:
                st.session_state.saldo -= val_ret
                st.session_state.historial.append(f"Retiro Virtual ({m_ret}): -${val_ret:,.2f} -> {dest}")
                st.rerun()
        for h in reversed(st.session_state.historial):
            st.write(f"• {h}")

    elif seccion == "⚖️ Apartado Legal":
        st.title("⚖️ Apartado Legal y Advertencia de Riesgo")
        st.warning("⚠️ **Operar con Contratos por Diferencia (CFD) conlleva un riesgo sustancial debido a la naturaleza volátil de estos instrumentos, que puede dar lugar a pérdidas significativas. Como producto apalancado, los CFD pueden provocar la disminución de su capital, ya que el apalancamiento amplifica tanto los beneficios como las pérdidas. Además, al operar con CFD, usted no posee ni obtiene ningún derecho sobre los activos subyacentes. La negociación de CFD no es adecuada para todo el mundo. Las rentabilidades pasadas podrán no considerarse un indicador de resultados futuros, y no puede garantizarse ninguna afirmación futura. Usted debe comprender plenamente los riesgos que implica. Axxo Trading da por entendido este descargo de responsabilidad y no emite sugerencias u opiniones sobre la compra, retención o venta de productos financieros.**")
        st.info("ℹ️ **Aviso Regulatorio:**POLITICA AML/KYC SEGUN COMITE DE BASILEA.")
