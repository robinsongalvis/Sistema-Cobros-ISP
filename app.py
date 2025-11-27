import streamlit as st
import time
import pandas as pd
import altair as alt
from datetime import datetime, timedelta
import qrcode
from PIL import Image
import io
import base64
import json
import database  # Tu archivo de base de datos optimizado

# --- CONFIGURACIÓN DE ESTILO ---
st.set_page_config(page_title="CORE ISP System", page_icon="📡", layout="wide")

# --- PREPARACIÓN DE DATOS PARA JAVASCRIPT (JSON) ---
def obtener_data_frontend():
    try:
        conn = database.get_read_connection()
        df = pd.read_sql_query("SELECT nombre, plan, estado, meses_deuda, valor_mensual FROM clientes", conn)
        df['deuda'] = df['meses_deuda'] * df['valor_mensual']
        return df.to_dict(orient='records')
    except:
        return []

clientes_json = json.dumps(obtener_data_frontend())

# --- INYECCIÓN DE CSS ---
st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');

    .stApp {{ background-color: #F9F9F9; font-family: 'Inter', sans-serif; }}
    h1, h2, h3, p, div, span, label {{ font-family: 'Inter', sans-serif; color: #2B2D42; }}

    /* HEADER */
    .main-header {{ font-size: 26px; font-weight: 700; color: #1F4E79; margin-bottom: 5px; }}
    .main-divider {{ border-bottom: 1px solid #E0E0E0; margin-bottom: 30px; }}

    /* GRID DE TARJETAS */
    .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin-bottom: 30px; }}
    
    .kpi-card {{ 
        background-color: #FFFFFF; 
        border-radius: 10px; 
        padding: 20px; 
        box-shadow: 0 4px 15px rgba(0,0,0,0.03); 
        border: 1px solid #EFF0F2; 
        display: flex; 
        flex-direction: column; 
        justify-content: center;
        height: 100%;
        min-height: 140px;
    }}
    
    .kpi-label {{ font-size: 11px; text-transform: uppercase; letter-spacing: 1px; color: #6E7582; font-weight: 600; margin-bottom: 8px; }}
    .kpi-value {{ font-size: clamp(22px, 2.5vw, 32px); font-weight: 700; color: #1F4E79; margin: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
    
    /* BOTONES */
    div.stButton > button:first-child {{ background-color: #1F4E79; color: white; border-radius: 6px; border: none; font-weight: 600; padding: 0.5rem 1rem; width: 100%; }}
    div.stButton > button:first-child:hover {{ background-color: #163A5C; }}
    
    /* MENSAJES WHATSAPP */
    .wa-bubble {{
        background-color: #DCF8C6; 
        border-radius: 10px; 
        padding: 10px 15px; 
        margin-bottom: 10px; 
        border: 1px solid #E0E0E0; 
        font-size: 14px; 
        color: #333; 
        box-shadow: 0 1px 2px rgba(0,0,0,0.1);
    }}
    
    section[data-testid="stSidebar"] {{ background-color: #FFFFFF; border-right: 1px solid #E6E6E6; }}
    .block-container {{ padding-top: 2rem; padding-bottom: 3rem; }}
</style>
""", unsafe_allow_html=True)

# --- FUNCIONES DE AYUDA ---
def generar_html_impresion(cliente):
    fecha = datetime.now().strftime("%Y-%m-%d")
    deuda = cliente['valor_mensual'] * cliente['meses_deuda']
    if deuda == 0: deuda = cliente['valor_mensual']
    
    datos_pago = "https://recarga.nequi.com.co/"
    qr = qrcode.QRCode(version=1, box_size=10, border=2)
    qr.add_data(datos_pago)
    qr.make(fit=True)
    img_qr = qr.make_image(fill_color="black", back_color="white")
    buffered = io.BytesIO()
    img_qr.save(buffered, format="PNG")
    img_str = base64.b64encode(buffered.getvalue()).decode()
    
    html = f"""<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8"><style>body {{ font-family: 'Helvetica Neue', Arial, sans-serif; margin: 0; padding: 0; background-color: #fff; color: #333; }} .container {{ max-width: 800px; margin: 20px auto; padding: 40px; border: 1px solid #eee; background: white; }} .header-title {{ font-size: 32px; font-weight: 700; color: #222; margin: 0; }} .header-subtitle {{ font-size: 18px; font-weight: 400; color: #666; margin: 5px 0 20px 0; }} .red-line {{ height: 3px; background-color: #D32F2F; margin: 25px 0 35px 0; }} table {{ width: 100%; border-collapse: collapse; margin-bottom: 30px; }} th {{ background-color: #2B2B2B; color: white; padding: 15px; text-align: left; }} td {{ padding: 15px; border-bottom: 1px solid #eee; }} .total-box {{ background-color: #EBEBEB; padding: 20px 30px; display: flex; justify-content: space-between; align-items: center; margin-top: 30px; }} .total-value {{ font-size: 28px; font-weight: 700; color: #D32F2F; }}</style></head><body><div class="container"><div style="display: flex; justify-content: space-between;"><div><h1 class="header-title">White Connections</h1><h3 class="header-subtitle">Factura de Venta</h3><p style="font-size: 13px; color: #555;">NIT: 900.123.456-1<br>Dirección: Calle Principal #10-20</p></div><div style="text-align: center;"><img src="data:image/png;base64,{img_str}" width="130"><p style="font-size: 10px; font-weight: bold; color: #555;">ESCANEA PARA PAGAR</p></div></div><div class="red-line"></div><p><strong>Cliente:</strong> {cliente['nombre']}<br><strong>ID:</strong> {cliente['id']}</p><table><thead><tr><th>Descripción</th><th style="text-align: right;">Valor</th></tr></thead><tbody><tr><td>Meses en Mora ({cliente['meses_deuda']})</td><td style="text-align: right;">${deuda:,}</td></tr></tbody></table><div class="total-box"><span style="font-size: 18px; font-weight: 700;">TOTAL A PAGAR</span><span class="total-value">${deuda:,}</span></div></div></body></html>"""
    return html

# --- INICIALIZACIÓN ---
if 'db_inicializada' not in st.session_state:
    database.crear_tablas()
    database.inicializar_datos_prueba()
    st.session_state['db_inicializada'] = True
if 'nequi_flow' not in st.session_state:
    st.session_state['nequi_flow'] = False
if 'notificaciones' not in st.session_state:
    st.session_state['notificaciones'] = []
    
# ESTADO PARA MODALES/TABLAS
if 'vista_detalle' not in st.session_state:
    st.session_state['vista_detalle'] = None

# --- MENÚ LATERAL ---
st.sidebar.markdown("<h1 style='color:#1F4E79; font-size:22px; margin-bottom:20px;'>CORE ISP</h1>", unsafe_allow_html=True)
menu = st.sidebar.radio("MENÚ PRINCIPAL", ["Dashboard Financiero", "Portal Clientes", "Oficina y Caja", "Registro Usuarios"])
st.sidebar.markdown("---")
if st.sidebar.button("Restablecer Sistema"):
    database.reiniciar_sistema()
    st.session_state['notificaciones'] = []
    st.session_state['vista_detalle'] = None
    st.success("Datos reiniciados.")
    time.sleep(1)
    st.experimental_rerun()

# ==========================================
# MÓDULO 1: DASHBOARD FINANCIERO
# ==========================================
if menu == "Dashboard Financiero":
    st.markdown('<div class="main-header">Control Financiero</div>', unsafe_allow_html=True)
    st.markdown('<div class="main-divider"></div>', unsafe_allow_html=True)

    df_ingresos, df_cartera = database.obtener_datos_graficas()
    
    total_recaudado = df_ingresos['total'].sum() if not df_ingresos.empty else 0
    if not df_cartera.empty:
        mora_df = df_cartera[df_cartera['estado']=='En Mora']
        total_por_cobrar = mora_df['dinero_proyectado'].sum() if not mora_df.empty else 0
        clientes_mora = mora_df['cantidad'].sum() if not mora_df.empty else 0
        total_clientes = df_cartera['cantidad'].sum()
    else:
        total_por_cobrar, clientes_mora, total_clientes = 0, 0, 0
    
    mes_actual = datetime.now().strftime("%B")
    meses_es = {"January":"Enero", "February":"Febrero", "March":"Marzo", "April":"Abril", "May":"Mayo", "June":"Junio", "July":"Julio", "August":"Agosto", "September":"Septiembre", "October":"Octubre", "November":"Noviembre", "December":"Diciembre"}
    mes_actual_es = meses_es.get(mes_actual, mes_actual)
    
    # --- TARJETAS KPI ---
    st.markdown(f"""
    <div class="kpi-grid">
        <div class="kpi-card">
            <div class="kpi-label">INGRESOS TOTALES</div>
            <div class="kpi-value"><span class="kpi-currency">$</span>{total_recaudado:,.0f}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">CARTERA (DEUDA)</div>
            <div class="kpi-value" style="color:#C2312D;"><span class="kpi-currency">$</span>{total_por_cobrar:,.0f}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">SUSCRIPTORES</div>
            <div class="kpi-value">{total_clientes}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">EN MORA</div>
            <div class="kpi-value" style="color:#C2312D;">{clientes_mora}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">MES ACTUAL</div>
            <div class="kpi-value" style="color:#6F6F6F; font-size:20px;">{mes_actual_es}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # BOTONES DE ACCIÓN
    col_b1, col_b2, col_b3, col_b4, col_b5 = st.columns(5)
    with col_b3:
        st.markdown('<div class="small-btn">', unsafe_allow_html=True)
        if st.button("📋 Ver Lista", key="btn_suscriptores"):
            st.session_state['vista_detalle'] = 'todos' if st.session_state['vista_detalle'] != 'todos' else None
        st.markdown('</div>', unsafe_allow_html=True)
    with col_b4:
        st.markdown('<div class="small-btn">', unsafe_allow_html=True)
        if st.button("🚨 Ver Deudores", key="btn_mora"):
            st.session_state['vista_detalle'] = 'mora' if st.session_state['vista_detalle'] != 'mora' else None
        st.markdown('</div>', unsafe_allow_html=True)

    # --- ZONA DE DETALLE DESPLEGABLE ---
    if st.session_state['vista_detalle']:
        st.markdown("---")
        conn = database.get_read_connection()
        df_clientes = pd.read_sql_query("SELECT id, nombre, plan, estado, meses_deuda, valor_mensual FROM clientes", conn)
        df_clientes['Deuda Total'] = df_clientes['meses_deuda'] * df_clientes['valor_mensual']
        
        if st.session_state['vista_detalle'] == 'todos':
            st.subheader("📋 Listado Maestro de Suscriptores")
            st.dataframe(df_clientes[['id', 'nombre', 'plan', 'estado', 'Deuda Total']])
        elif st.session_state['vista_detalle'] == 'mora':
            st.subheader("🚨 Reporte de Cartera Vencida")
            df_mora = df_clientes[df_clientes['meses_deuda'] > 0]
            st.dataframe(df_mora[['id', 'nombre', 'plan', 'meses_deuda', 'Deuda Total']])
            
        if st.button("Cerrar Lista", key="btn_close_list"):
            st.session_state['vista_detalle'] = None
            st.experimental_rerun()
        st.markdown("---")

    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown('<div class="chart-box"><div class="chart-header">Flujo de Caja</div>', unsafe_allow_html=True)
        if not df_ingresos.empty:
            chart = alt.Chart(df_ingresos).mark_area(line={'color':'#1F4E79'}, color=alt.Gradient(gradient='linear', stops=[alt.GradientStop(color='#1F4E79', offset=0), alt.GradientStop(color='white', offset=1)], x1=1, x2=1, y1=1, y2=0)).encode(x=alt.X('fecha', axis=alt.Axis(grid=False)), y=alt.Y('total', axis=alt.Axis(grid=True))).properties(height=250)
            st.altair_chart(chart, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with col2:
        st.markdown('<div class="chart-box"><div class="chart-header">Estado Clientes</div>', unsafe_allow_html=True)
        if not df_cartera.empty:
            pie = alt.Chart(df_cartera).mark_arc(innerRadius=70).encode(
                theta="cantidad", color=alt.Color("estado", scale=alt.Scale(domain=['Al Día', 'En Mora'], range=['#3FB984', '#E98B2A']))
            )
            st.altair_chart(pie, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

# ==========================================
# MÓDULO 2: PORTAL CLIENTE
# ==========================================
elif menu == "Portal Clientes":
    st.markdown('<div class="main-header">Portal de Autogestión</div>', unsafe_allow_html=True)
    st.markdown('<div class="main-divider"></div>', unsafe_allow_html=True)
    tab1, tab2 = st.tabs(["💳 Pagar Servicio", "📄 Facturas"])
    with tab1:
        st.info("🔍 Escribe nombre, apellido o cédula:")
        query_busqueda = st.text_input("", placeholder="Ej: Robinson, 1101, Galvis...")
        cliente = None
        if query_busqueda:
            resultados = database.buscar_cliente_inteligente(query_busqueda)
            if not resultados:
                st.warning("No encontramos coincidencias.")
            else:
                opciones = [f"{r[1]} | ID: {r[0]}" for r in resultados]
                seleccion = st.selectbox("Resultados encontrados:", opciones)
                id_sel = seleccion.split("ID: ")[1]
                for r in resultados:
                    if r[0] == id_sel:
                        cliente = {'id': r[0], 'nombre': r[1], 'plan': r[2], 'valor': r[3], 'meses_deuda': r[4], 'estado': r[5]}
                        
        if cliente:
            st.markdown("---")
            deuda_total = cliente['valor'] * cliente['meses_deuda']
            col_info, col_pay = st.columns([1, 1])
            with col_info:
                st.subheader(f"Hola, {cliente['nombre']}")
                if cliente['meses_deuda'] > 0:
                    st.error(f"ESTADO: {cliente['meses_deuda']} Facturas Vencidas")
                    st.metric("Total a Pagar", f"${deuda_total:,}")
                else:
                    st.success("✅ Estás al día.")
            with col_pay:
                if cliente['meses_deuda'] > 0:
                    st.markdown("### Opciones de Pago")
                    if st.button("🟣 Pagar Online con Nequi"):
                        st.session_state['nequi_flow'] = True
                        st.session_state['cliente_pago'] = cliente
                    if st.session_state.get('nequi_flow', False):
                        st.markdown('<div style="background:#FAFAFA; border:1px solid #DA0081; padding:20px; border-radius:10px; margin-top:20px;"><h4 style="color:#DA0081; margin:0;">Pasarela Nequi</h4></div>', unsafe_allow_html=True)
                        celular_nequi = st.text_input("Celular Nequi:", placeholder="300 123 4567")
                        if st.button("CONFIRMAR PAGO"):
                            if celular_nequi:
                                with st.spinner("Procesando..."):
                                    time.sleep(2)
                                    conn = database.conectar_bd_escritura()
                                    cur = conn.cursor()
                                    cur.execute("UPDATE clientes SET estado='ACTIVO', meses_deuda=0 WHERE id=?", (cliente['id'],))
                                    cur.execute("INSERT INTO pagos (cliente_id, fecha, monto, metodo, tipo_pago) VALUES (?, ?, ?, ?, ?)", (cliente['id'], datetime.now().date(), deuda_total, 'NEQUI', 'ONLINE'))
                                    conn.commit()
                                    conn.close()
                                    
                                    hora_actual = datetime.now().strftime("%I:%M %p")
                                    mensaje_wa_texto = f"🔔 *NUEVO PAGO ONLINE*\n👤 Cliente: {cliente['nombre']}\n💰 Valor: ${deuda_total:,}\n📱 Medio: Nequi ({celular_nequi})\n✅ Estado: Aprobado"
                                    st.session_state['notificaciones'].insert(0, {"msg": mensaje_wa_texto, "hora": hora_actual})
                                    st.success("¡Aprobado!")
                                    st.session_state['nequi_flow'] = False
                                    time.sleep(1)
                                    st.experimental_rerun()
    with tab2:
        id_print = st.text_input("Generar Factura (ID o Nombre):", key="print_id")
        if id_print:
            resultados = database.buscar_cliente_inteligente(id_print)
            if resultados:
                data = resultados[0]
                cli_dict = {'id': data[0], 'nombre': data[1], 'plan': data[2], 'valor_mensual': data[3], 'meses_deuda': data[4]}
                html_factura = generar_html_impresion(cli_dict)
                st.download_button("🖨️ DESCARGAR FACTURA", data=html_factura, file_name=f"Factura.html", mime="text/html")

# ==========================================
# MÓDULO 3: OFICINA Y CAJA (CON BUZÓN WHATSAPP)
# ==========================================
elif menu == "Oficina y Caja":
    st.markdown('<div class="main-header">Gestión de Oficina</div>', unsafe_allow_html=True)
    st.markdown('<div class="main-divider"></div>', unsafe_allow_html=True)
    
    # 1. BÚSQUEDA CAJA
    st.subheader("🔍 Atención en Caja")
    filtro_usuario = st.text_input("Buscar Cliente:", placeholder="Escribe Nombre, Apellido o Cédula...", key="search_caja")
    seleccion_cliente = None
    
    if filtro_usuario:
        resultados = database.buscar_cliente_inteligente(filtro_usuario)
        if not resultados:
            st.warning("⚠️ No se encontraron clientes.")
        else:
            opciones_visuales = [f"{r[1]} | ID: {r[0]} | {r[5]}" for r in resultados]
            st.success(f"✅ Se encontraron {len(resultados)} coincidencias.")
            seleccion_texto = st.selectbox("Selecciona el cliente correcto:", opciones_visuales)
            id_real = seleccion_texto.split(" | ID: ")[1].split(" |")[0]
            
            conn = database.conectar_bd_escritura()
            c = conn.cursor()
            c.execute("SELECT * FROM clientes WHERE id=?", (id_real,))
            seleccion_cliente = c.fetchone()
            conn.close()
    
    if seleccion_cliente:
        cli_id, cli_nom, cli_plan, cli_val, cli_mora, cli_estado, cli_tel = seleccion_cliente
        deuda_total = cli_val * cli_mora
        st.markdown("---")
        col_ficha, col_cobro = st.columns([1, 1])
        with col_ficha:
            st.markdown(f"### 👤 {cli_nom}")
            st.caption(f"ID: {cli_id} | Plan: {cli_plan}")
            st.caption(f"Tel: {cli_tel}")
            if cli_estado == 'SUSPENDIDO': st.error("🔴 SERVICIO SUSPENDIDO")
            elif cli_mora > 0: st.warning(f"🟠 EN MORA ({cli_mora} meses)")
            else: st.success("🟢 AL DÍA")

        with col_cobro:
            st.metric("Deuda Total a Pagar", f"${deuda_total:,.0f}")
            if deuda_total > 0:
                if st.button("💵 REGISTRAR PAGO (EFECTIVO)"):
                    conn = database.conectar_bd_escritura()
                    cur = conn.cursor()
                    cur.execute("UPDATE clientes SET estado='ACTIVO', meses_deuda=0 WHERE id=?", (cli_id,))
                    cur.execute("INSERT INTO pagos (cliente_id, fecha, monto, metodo, tipo_pago) VALUES (?, ?, ?, ?, ?)", 
                                (cli_id, datetime.now().date(), deuda_total, 'EFECTIVO', 'TOTAL'))
                    conn.commit()
                    conn.close()
                    st.balloons()
                    st.success("✅ Pago registrado.")
                    time.sleep(2)
                    st.experimental_rerun()
            else:
                st.info("👍 Este cliente no tiene deuda pendiente.")

    # 2. BUZÓN DE WHATSAPP REAL (INTEGRACIÓN NUEVA)
    st.markdown("---")
    st.subheader("📲 Mensajes de WhatsApp (En Vivo)")
    
    col_wa1, col_wa2 = st.columns([3, 1])
    with col_wa1:
        st.caption("Conectado vía Webhook + Ngrok")
    with col_wa2:
        if st.button("🔄 Actualizar Buzón"):
            st.experimental_rerun()

    try:
        # LEEMOS LA TABLA REAL DE WHATSAPP
        conn_wa = database.conectar_bd_escritura()
        cursor_wa = conn_wa.cursor()
        
        # Verificamos si la tabla existe por si acaso
        try:
            cursor_wa.execute("SELECT fecha_recepcion, nombre_perfil, mensaje_texto, wa_id FROM pagos_pendientes_whatsapp ORDER BY id DESC LIMIT 10")
            mensajes_reales = cursor_wa.fetchall()
        except Exception:
            mensajes_reales = []
        
        conn_wa.close()

        if not mensajes_reales:
            st.info("📭 El buzón está vacío o no se ha creado la tabla aún.")
        else:
            for fecha, nombre, texto, telefono in mensajes_reales:
                st.markdown(f"""
                <div class="wa-bubble">
                    <div style="font-weight: bold; color: #075E54; font-size: 12px; margin-bottom: 4px;">
                        {nombre} <span style="color: #999; font-weight: normal;">({telefono})</span>
                    </div>
                    {texto}
                    <div style="font-size: 10px; color: #999; text-align: right; margin-top: 5px;">
                        {fecha}
                    </div>
                </div>
                """, unsafe_allow_html=True)

    except Exception as e:
        st.error(f"Error técnico leyendo buzón: {e}")

# ==========================================
# MÓDULO 4: REGISTRO
# ==========================================
elif menu == "Registro Usuarios":
    st.markdown('<div class="main-header">Registro</div>', unsafe_allow_html=True)
    with st.form("new_client"):
        c1, c2 = st.columns(2)
        with c1:
            nid = st.text_input("Cédula:")
            nom = st.text_input("Nombre:")
            tel = st.text_input("Teléfono:")
        with c2:
            plan = st.selectbox("Plan:", ["Plan Hogar 10 Mb", "Plan Hogar 20 Mb", "Plan Empresarial"])
            val = st.number_input("Valor:", step=1000)
        if st.form_submit_button("Guardar"):
            if nid and nom:
                ok, msg = database.registrar_nuevo_cliente(nid, nom, plan, val, tel)
                if ok: 
                    st.success(msg)
                else: 
                    st.error(msg)
            else:
                st.error("❌ Cédula y Nombre son obligatorios.")