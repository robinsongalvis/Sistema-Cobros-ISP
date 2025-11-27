import sqlite3

# Nombre exacto de tu base de datos actual
DB_NAME = "sistema_white_connections.db"

def crear_tabla():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Creamos la tabla staging (aislada)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pagos_pendientes_whatsapp (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            wa_id TEXT NOT NULL,         -- Teléfono del que envía
            nombre_perfil TEXT,          -- Nombre en WhatsApp
            mensaje_texto TEXT,          -- Lo que escribió
            tipo_mensaje TEXT,           -- 'text', 'image', 'document'
            media_id TEXT,               -- Código para descargar fotos/pdf
            fecha_recepcion DATETIME DEFAULT CURRENT_TIMESTAMP,
            estado_procesamiento TEXT DEFAULT 'PENDIENTE'
        )
    """)
    
    conn.commit()
    conn.close()
    print("✅ Tabla 'pagos_pendientes_whatsapp' lista y aislada.")

if __name__ == "__main__":
    crear_tabla()