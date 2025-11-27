import sqlite3
import pandas as pd
import streamlit as st
from datetime import datetime, timedelta

# Nombre del archivo físico de la base de datos
DB_NAME = "sistema_white_connections.db"

# ==========================================
# 🔌 GESTIÓN DE CONEXIONES (COMPATIBLE)
# ==========================================

# 1. CONEXIÓN RÁPIDA (SOLO LECTURA)
# Usamos 'experimental_singleton' que funciona en versiones anteriores de Streamlit
@st.experimental_singleton
def get_read_connection():
    """
    Crea una conexión única para LEER datos (Dashboard, Buscador).
    check_same_thread=False es vital para que Streamlit no bloquee la BD.
    """
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    return conn

# 2. CONEXIÓN SEGURA (ESCRITURA)
def conectar_bd_escritura():
    """
    Crea una conexión nueva para GUARDAR datos.
    Se usa en pagos y registros para asegurar que los datos se guarden bien.
    """
    conn = sqlite3.connect(DB_NAME)
    return conn

def crear_tablas():
    """Crea la estructura de tablas si no existen"""
    conn = conectar_bd_escritura()
    cursor = conn.cursor()
    
    # 1. TABLA CLIENTES
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clientes (
            id TEXT PRIMARY KEY,
            nombre TEXT NOT NULL,
            plan TEXT,
            valor_mensual INTEGER,
            meses_deuda INTEGER DEFAULT 0,
            estado TEXT DEFAULT 'ACTIVO',
            telefono TEXT
        )
    """)
    
    # 2. TABLA PAGOS
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pagos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id TEXT,
            fecha DATE,
            monto INTEGER,
            metodo TEXT,
            tipo_pago TEXT,
            FOREIGN KEY(cliente_id) REFERENCES clientes(id)
        )
    """)
    
    conn.commit()
    conn.close()

def inicializar_datos_prueba():
    """Rellena la BD con datos iniciales si está vacía"""
    conn = conectar_bd_escritura()
    cursor = conn.cursor()
    
    # Verificamos si la tabla clientes existe antes de contar
    try:
        cursor.execute("SELECT count(*) FROM clientes")
        cantidad = cursor.fetchone()[0]
    except sqlite3.OperationalError:
        cantidad = 0
    
    if cantidad == 0:
        clientes = [
            ("101", "Juan Pérez", "Plan Hogar 10 Mb", 40000, 0, "ACTIVO", "3001111111"),
            ("102", "María Castillo", "Plan Hogar 20 Mb", 60000, 2, "SUSPENDIDO", "3002222222"),
            ("1101321220", "JEFERSON FLORES", "Plan Gamer 200Mb", 120000, 0, "ACTIVO", "3001112220"),
            ("1101321226", "ROBINSON GALVIS", "Plan Empresarial", 150000, 0, "ACTIVO", "3001112226"),
            ("1101321221", "ANDRES ROBLES", "Plan Hogar 50 Mb", 90000, 2, "SUSPENDIDO", "3001112221"),
            ("1101321222", "SERGIO RANGEL", "Plan Hogar 30 Mb", 80000, 0, "ACTIVO", "3001112222"),
            ("1101321223", "JAVIER GALVIS", "Plan Básico", 30000, 1, "SUSPENDIDO", "3001112223"),
            ("1101321224", "ANGELA QUINTERO", "Plan Hogar 100 Mb", 110000, 0, "ACTIVO", "3001112224"),
            ("1101321225", "ANDREA GALVIS", "Plan Hogar 50 Mb", 90000, 3, "SUSPENDIDO", "3001112225"),
            ("1101321227", "CAMILO MONTAÑO", "Plan Hogar 30 Mb", 80000, 0, "ACTIVO", "3001112227"),
            ("1101321228", "MARIANA VARGAS", "Plan Básico", 30000, 0, "ACTIVO", "3001112228"),
            ("1101321229", "KARLA ISABELLA VARGAS", "Plan Hogar 20 Mb", 60000, 4, "SUSPENDIDO", "3001112229")
        ]
        cursor.executemany("INSERT INTO clientes VALUES (?,?,?,?,?,?,?)", clientes)
        
        hoy = datetime.now().date()
        pagos_fake = [
            (None, "1101321226", hoy - timedelta(days=1), 150000, "Nequi", "MENSUAL"),
            (None, "1101321220", hoy - timedelta(days=2), 120000, "Efectivo", "MENSUAL"),
            (None, "1101321222", hoy - timedelta(days=3), 80000, "Bancolombia", "MENSUAL"),
            (None, "1101321227", hoy - timedelta(days=1), 80000, "Transferencia", "MENSUAL"),
            (None, "1101321224", hoy, 110000, "Efectivo", "MENSUAL"),
        ]
        cursor.executemany("INSERT INTO pagos VALUES (?,?,?,?,?,?)", pagos_fake)
        conn.commit()
    
    conn.close()

# --- FUNCIONES DE LECTURA (USAN CACHÉ SINGLETON) ---

def obtener_datos_graficas():
    """Obtiene datos para dashboard usando la conexión persistente"""
    conn = get_read_connection() 
    
    # No cerramos la conexión aquí porque es compartida
    df_ingresos = pd.read_sql_query("SELECT fecha, sum(monto) as total FROM pagos GROUP BY fecha ORDER BY fecha", conn)
    
    query_cartera = """
        SELECT 
            CASE WHEN meses_deuda > 0 THEN 'En Mora' ELSE 'Al Día' END as estado,
            COUNT(*) as cantidad,
            SUM(valor_mensual * CASE WHEN meses_deuda = 0 THEN 1 ELSE meses_deuda END) as dinero_proyectado
        FROM clientes
        GROUP BY estado
    """
    df_cartera = pd.read_sql_query(query_cartera, conn)
    
    return df_ingresos, df_cartera

def buscar_cliente_inteligente(termino):
    """Buscador Fuzzy usando conexión persistente"""
    conn = get_read_connection()
    
    tokens = termino.split()
    query_parts = []
    params = []
    for token in tokens:
        query_parts.append("(nombre LIKE ? OR id LIKE ?)")
        params.extend([f"%{token}%", f"%{token}%"])
        
    full_query = f"SELECT * FROM clientes WHERE {' AND '.join(query_parts)}"
    
    cursor = conn.cursor()
    cursor.execute(full_query, params)
    resultados = cursor.fetchall()
    
    return resultados

def obtener_todas_facturas():
    """Para impresión masiva"""
    conn = get_read_connection()
    df = pd.read_sql_query("SELECT * FROM clientes WHERE meses_deuda > 0", conn)
    return df

# --- FUNCIONES DE ESCRITURA (SIN CACHÉ POR SEGURIDAD) ---

def conectar_bd():
    """Mantenemos esta función por compatibilidad con app.py si la llama directamente"""
    return conectar_bd_escritura()

def reiniciar_sistema():
    conn = conectar_bd_escritura()
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS clientes")
    cursor.execute("DROP TABLE IF EXISTS pagos")
    conn.commit()
    conn.close()
    crear_tablas()
    inicializar_datos_prueba()

def registrar_nuevo_cliente(id_cliente, nombre, plan, valor, telefono):
    """Escritura: Usa conexión desechable para evitar bloqueos"""
    conn = conectar_bd_escritura()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM clientes WHERE id=?", (id_cliente,))
    if cursor.fetchone():
        conn.close()
        return False, "❌ Ya existe un cliente con esa Cédula/ID."
    try:
        cursor.execute(
            "INSERT INTO clientes (id, nombre, plan, valor_mensual, meses_deuda, estado, telefono) VALUES (?, ?, ?, ?, 0, 'ACTIVO', ?)",
            (id_cliente, nombre.upper(), plan, valor, telefono)
        )
        conn.commit()
        conn.close()
        return True, "✅ Cliente registrado exitosamente."
    except Exception as e:
        conn.close()
        return False, f"Error: {e}"