import streamlit as st
import time
import pandas as pd
import random
from datetime import datetime, timedelta

# --- CONFIGURACIÓN ---
st.set_page_config(page_title="ISP ERP Financiero", page_icon="📈", layout="wide")

# ==========================================
# 1. BASE DE DATOS INICIAL (ESTADO CERO)
# ==========================================
if 'clientes' not in st.session_state:
    st.session_state['clientes'] = {
        "101": {"nombre": "Juan Pérez", "direccion": "Cll 10 # 5-20", "contrato": "CTR-001", "plan": "Plan Hogar 10 Mb", "valor": 40000, "meses_deuda": 0, "estado": "ACTIVO"},
        "102": {"nombre": "María Castillo", "direccion": "Av Principal # 45", "contrato": "CTR-002", "plan": "Plan Hogar 20 Mb", "valor": 60000, "meses_deuda": 2, "estado": "SUSPENDIDO"},
        "103": {"nombre": "Luis Rojas", "direccion": "Oficina Centro 203", "contrato": "CTR-EMP", "plan": "Plan Empresarial", "valor": 150000, "meses_deuda": 1, "estado": "SUSPENDIDO"},
        "104": {"nombre": "Diana Medina", "direccion": "Urb. Los Pinos", "contrato": "CTR-004", "plan": "Plan Hogar 15 Mb", "valor": 50000, "meses_deuda": 3, "estado": "SUSPENDIDO"},
        "105": {"nombre": "Jorge Ramírez", "direccion": "Barrio El Sol", "contrato": "CTR-005", "plan": "Plan Básico", "valor": 30000, "meses_deuda": 0, "estado": "ACTIVO"},
        "106": {"nombre": "Patricia Olarte", "direccion": "Conjunto Real", "contrato": "CTR-006", "plan": "Plan Hogar 30 Mb", "valor": 80000, "meses_deuda": 4, "estado": "SUSPENDIDO"},
    }

# --- MOTOR FINANCIERO (Simulación de Caja) ---
# Creamos transacciones falsas de "Ayer" y "Semana Pasada" para que las gráficas se vean bonitas
if 'transacciones' not in st.session_state:
    st.session_state['transacciones'] = [
        {"fecha": (datetime.now() - timedelta(days=1)).date(), "monto": 450000, "concepto": "Recaudo Ayer"},
        {"fecha": (datetime.now() - timedelta(days=2)).date(), "monto": 320000, "concepto": "Recaudo Antier"},
        {"fecha": (datetime.now() - timedelta(days=3)).date(), "monto": 280000, "concepto": "Recaudo"},
        {"fecha": (datetime.now() - timedelta(days=4)).date(), "monto": 500000, "concepto": "Recaudo"},
        # Hoy iniciamos en cero (o con un pago pequeño de prueba)
        {"fecha": datetime.now().date(), "monto": 0, "concepto": "Inicio del Día"}, 
    ]

# Historial de WhatsApp
if 'whatsapp_log' not in st.session_state:
    st.session_state['whatsapp_log'] = []

# --- NAVEGACIÓN ---
st.sidebar.title("Panel de Navegación")
menu = st.sidebar.radio("Ir a:", ["📱 Portal Cliente (QR)", "📈 Dashboard Financiero"])

# ==========================================
# VISTA 1: PORTAL CLIENTE (QR & PAGOS)
# ==========================================
if menu == "📱 Portal Cliente (QR)":
    st.title("📡 Tu Internet S.A.S.")
    st.markdown("---")
    
    st.info("ℹ️ Simulación: IDs disponibles: 101, 102, 103, 104, 106")
    id_detectado = st.text_input("🆔 Escaneando Código QR...", "")

    if id_detectado in st.session_state['clientes']:
        c = st.session_state['clientes'][id_detectado]
        deuda_total = c['valor'] * c['meses_deuda']
        mes_actual = datetime.now().strftime("%B").capitalize()
        
        # ENCABEZADO DEL CLIENTE
        st.subheader(f"Bienvenido, {c['nombre']}")
        col_info1, col_info2 = st.columns(2)
        col_info1.text(f"🏠 Dirección: {c['direccion']}")
        col_info2.text(f"📄 Contrato: {c['contrato']}")
        
        st.markdown("---")

        # --- ESCENARIO: AL DÍA ---
        if c['meses_deuda'] == 0:
            st.success("✅ ESTADO: AL DÍA")
            st.balloons()
            st.metric("Tu Plan Actual", c['plan'])
            st.info(f"📅 Factura pagada: **{mes_actual}**")

        # --- ESCENARIO: CON DEUDA ---
        else:
            st.error(f"🚨 ESTADO: EN MORA ({c['meses_deuda']} facturas)")
            
            # Descripción de Factura
            st.write(f"🧾 **Concepto:** Servicio de Internet - {c['plan']}")
            st.metric("Total a Pagar", f"${deuda_total:,}")

            st.markdown("### 🛠️ Opciones de Pago y Acuerdos")
            
            monto_final = 0
            tipo_acuerdo = ""

            # === REGLA DEL 60% (Para deudas de 2 o más meses) ===
            if c['meses_deuda'] >= 2:
                minimo_60 = int(deuda_total * 0.60)
                valor_1_mes = c['valor']
                
                st.warning(f"💡 Tienes varias facturas vencidas. Puedes reactivar hoy pagando el **60%** (${minimo_60:,}).")
                
                opcion_pago = st.radio("Selecciona tu opción:", 
                    [
                        f"1️⃣ Pagar TOTALIDAD (${deuda_total:,}) - Paz y Salvo",
                        f"2️⃣ Acuerdo de Pago 60% (${minimo_60:,}) - Reactivación Inmediata",
                        f"3️⃣ Abonar solo 1 Factura (${valor_1_mes:,})"
                    ]
                )
                
                if "TOTALIDAD" in opcion_pago:
                    monto_final = deuda_total
                    tipo_acuerdo = "PAGO TOTAL"
                elif "60%" in opcion_pago:
                    monto_final = minimo_60
                    tipo_acuerdo = "ACUERDO DE REACTIVACIÓN (60%)"
                else:
                    monto_final = valor_1_mes
                    tipo_acuerdo = "ABONO 1 FACTURA"
            
            # === PAGO NORMAL (1 Mes) ===
            else:
                monto_final = deuda_total
                tipo_acuerdo = "PAGO MENSUALIDAD"
                st.info(f"Pagar factura del mes: ${monto_final:,}")

            # === BOTÓN DE PAGO ===
            st.markdown("#### 🏦 Selecciona Banco:")
            banco = st.radio("", ["🟣 Nequi", "🔴 Daviplata", "🔵 PSE", "💳 Tarjeta"], horizontal=True)

            if st.button(f"Pagar ${monto_final:,} ahora"):
                
                # 1. Simulación Proceso
                with st.spinner("🔄 Verificando transacción con el banco..."):
                    time.sleep(2)
                
                # 2. Lógica de Reactivación Automática
                with st.spinner("📡 Enviando señal de activación al Router..."):
                    time.sleep(1.5)
                    
                    # ACTUALIZAR ESTADO DEL CLIENTE
                    # Si pagó total o el 60%, se activa. Si solo abonó 1 mes y debía 4, sigue suspendido (regla opcional)
                    if "ABONO" in tipo_acuerdo and c['meses_deuda'] > 2:
                         st.warning("Abono recibido. Aún insuficiente para reactivación total.")
                    else:
                         st.session_state['clientes'][id_detectado]['estado'] = "ACTIVO"
                         st.session_state['clientes'][id_detectado]['meses_deuda'] = 0 # Simplificación visual
                    
                    # REGISTRAR DINERO EN CAJA (MOTOR FINANCIERO)
                    nueva_transaccion = {
                        "fecha": datetime.now().date(), 
                        "monto": monto_final, 
                        "concepto": f"Pago {id_detectado} - {tipo_acuerdo}"
                    }
                    st.session_state['transacciones'].append(nueva_transaccion)

                    # ENVIAR WHATSAPP
                    hora = datetime.now().strftime("%H:%M")
                    msg_wa = f"""
                    🔔 *INGRESO CONFIRMADO*
                    👤 Cliente: {c['nombre']} ({c['contrato']})
                    💰 Valor: ${monto_final:,}
                    📝 Tipo: {tipo_acuerdo}
                    🏦 Banco: {banco}
                    ✅ ESTADO: SERVICIO HABILITADO
                    """
                    st.session_state['whatsapp_log'].insert(0, msg_wa)

                st.success("¡PAGO EXITOSO! Comprobante enviado a la oficina.")
                st.experimental_rerun()

    elif id_detectado != "":
        st.error("QR Inválido.")

# ==========================================
# VISTA 2: DASHBOARD FINANCIERO (GERENCIA)
# ==========================================
elif menu == "📈 Dashboard Financiero":
    st.title("📊 Control Financiero Diario")
    st.markdown("---")

    # --- CÁLCULOS MATEMÁTICOS ---
    df = pd.DataFrame(st.session_state['transacciones'])
    df['fecha'] = pd.to_datetime(df['fecha']).dt.date
    
    hoy = datetime.now().date()
    ayer = hoy - timedelta(days=1)
    
    ingreso_hoy = df[df['fecha'] == hoy]['monto'].sum()
    ingreso_ayer = df[df['fecha'] == ayer]['monto'].sum()
    
    diferencia = ingreso_hoy - ingreso_ayer
    
    # --- TARJETAS DE INDICADORES (KPIs) ---
    col1, col2, col3 = st.columns(3)
    
    col1.metric("💰 Ingresos HOY", f"${ingreso_hoy:,}", f"{diferencia:,} vs Ayer")
    col2.metric("📅 Ingresos AYER", f"${ingreso_ayer:,}")
    col3.metric("💳 Total Transacciones Hoy", len(df[df['fecha'] == hoy]))

    # --- GRÁFICOS ---
    st.markdown("### 📊 Comportamiento de Ingresos (Últimos Días)")
    
    # Agrupamos por fecha para el gráfico
    chart_data = df.groupby('fecha')['monto'].sum()
    st.bar_chart(chart_data)

    # --- DOBLE COLUMNA: WHATSAPP Y DETALLE ---
    c1, c2 = st.columns([1, 1])

    with c1:
        st.subheader("📲 Notificaciones WhatsApp (En Vivo)")
        chat_box = st.container()
        with chat_box:
            if not st.session_state['whatsapp_log']:
                st.write("Esperando pagos...")
            else:
                for msg in st.session_state['whatsapp_log']:
                    if "60%" in msg:
                        st.warning(msg) # Naranja para acuerdos
                    else:
                        st.success(msg) # Verde para pagos full

    with c2:
        st.subheader("📋 Detalle de Ingresos de Hoy")
        # Filtramos solo lo de hoy para mostrar en tabla
        df_hoy = df[df['fecha'] == hoy][['concepto', 'monto']]
        st.table(df_hoy)