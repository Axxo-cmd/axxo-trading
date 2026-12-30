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
        st.info("**🌐 Divulgación de Riesgos (Lineamientos IOSCO):** Siguiendo las recomendaciones de la **Organización Internacional de Comisiones de Valores (IOSCO)** sobre productos apalancados y derivados OTC dirigidos a inversores minoristas, Axxo Trading informa previamente los riesgos asociados a la volatilidad, los costos de ejecución y los ciclos operativos de **48 horas** aplicables a materias primas y acciones. Cada usuario debe operar únicamente con capital que pueda permitirse perder. Las señales del motor algorítmico tienen fines estrictamente analíticos y no constituyen asesoría financiera personalizada.")
        st.success("**🛡️ Política AML y KYC:** Conforme a los protocolos de **Conozca a su Cliente (KYC)** y **Prevención de Lavado de Activos (AML)**, Axxo Trading verifica la identidad y titularidad de las cuentas **PayPal** y billeteras **USDT (TRC20)** antes de procesar depósitos o retiros. Se prohíbe el uso de la plataforma para blanqueo de capitales o transacciones de terceros; los fondos deben provenir y enviarse únicamente a cuentas del mismo titular registrado.")
