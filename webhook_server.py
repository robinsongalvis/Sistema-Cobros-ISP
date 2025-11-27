from flask import Flask, request, jsonify
import sqlite3
import logging

app = Flask(__name__)

# CONFIGURACIÓN
DB_NAME = "sistema_white_connections.db"
TOKEN_VERIFICACION = "HOLA_ROBINSON_CORE_ISP"  # <--- COPIA ESTO, LO NECESITARÁS LUEGO

logging.basicConfig(level=logging.INFO)

def guardar_mensaje(wa_id, nombre, tipo, texto=None, media_id=None):
    """Función ciega: solo guarda, no pregunta."""
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO pagos_pendientes_whatsapp 
            (wa_id, nombre_perfil, tipo_mensaje, mensaje_texto, media_id)
            VALUES (?, ?, ?, ?, ?)
        """, (wa_id, nombre, tipo, texto, media_id))
        conn.commit()
        conn.close()
        print(f"📥 Nuevo mensaje guardado de: {nombre}")
    except Exception as e:
        print(f"❌ Error guardando: {e}")

@app.route("/webhook", methods=["GET"])
def verificar():
    """El saludo inicial con Meta (Handshake)"""
    token_recibido = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")
    
    if token_recibido == TOKEN_VERIFICACION:
        return challenge, 200
    return "Token Incorrecto", 403

@app.route("/webhook", methods=["POST"])
def recibir():
    """Recepción de mensajes reales"""
    try:
        body = request.json
        # Navegamos el JSON complejo de Meta
        if body.get("entry") and body["entry"][0].get("changes"):
            value = body["entry"][0]["changes"][0]["value"]
            
            if "messages" in value:
                msg = value["messages"][0]
                wa_id = msg["from"]
                nombre = value["contacts"][0]["profile"]["name"]
                tipo = msg["type"]
                
                texto = None
                media_id = None
                
                if tipo == "text":
                    texto = msg["text"]["body"]
                elif tipo == "image":
                    media_id = msg["image"]["id"]
                    texto = "[IMAGEN ADJUNTA]"
                elif tipo == "document":
                    media_id = msg["document"]["id"]
                    texto = "[DOCUMENTO ADJUNTO]"
                
                # Guardamos en tu tabla aislada
                guardar_mensaje(wa_id, nombre, tipo, texto, media_id)
                
        return jsonify(status="OK"), 200
    except Exception as e:
        print(f"Error: {e}")
        return jsonify(status="ERROR"), 200

if __name__ == "__main__":
    # Corremos en puerto 5000 (Streamlit usa el 8501, así que no chocan)
    app.run(port=4000, debug=True)