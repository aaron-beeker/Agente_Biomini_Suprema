from flask import Flask, jsonify, request
from flask_cors import CORS
from biomini import Biomini, match_enrolls
from biomini.enroll import Enroll
import binascii

app = Flask(__name__)
CORS(app)  # Permite que tu web en Vercel se comunique con este servidor local

bm = Biomini()

@app.route('/scan', methods=['GET'])
def scan():
    """Captura una huella y la devuelve en formato Base64 para guardarla en Firebase."""
    try:
        bm.detect_scanners()
        if not bm.scanners():
            return jsonify({"status": "error", "message": "Lector no conectado"}), 404
        
        bm.current_scanner = bm.scanners()[0]
        enroll = bm.enroll()
        
        if enroll.success:
            # Convertimos la huella a Base64 para enviarla a la web
            template_base64 = binascii.b2a_base64(enroll.template).decode('utf-8').strip()
            return jsonify({
                "status": "success",
                "template": template_base64
            })
        return jsonify({"status": "error", "message": "No se pudo capturar la huella"}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/verify', methods=['POST'])
def verify():
    """
    Recibe una huella (Base64) de la base de datos y la compara con el dedo puesto en el lector.
    Body JSON: { "saved_template": "..." }
    """
    try:
        data = request.json
        if not data or 'saved_template' not in data:
            return jsonify({"status": "error", "message": "Falta la huella guardada en el cuerpo de la petición"}), 400

        # 1. Convertir la huella recibida de Base64 a bytes
        saved_template_bytes = binascii.a2b_base64(data['saved_template'])
        
        # Crear un objeto Enroll para la huella guardada
        saved_enroll = Enroll()
        saved_enroll.template = saved_template_bytes
        saved_enroll._status = 0 # Simular éxito para el objeto
        saved_enroll.template_type = 2002 # ISO19794 (Default en la librería)

        # 2. Capturar la huella actual del lector
        bm.detect_scanners()
        if not bm.scanners():
            return jsonify({"status": "error", "message": "Lector no conectado"}), 404
        
        bm.current_scanner = bm.scanners()[0]
        print("Esperando huella para verificación...")
        current_enroll = bm.enroll()
        
        if not current_enroll.success:
            return jsonify({"status": "error", "message": "No se pudo capturar la huella actual"}), 400

        # 3. Comparar las huellas usando la DLL
        is_matched = match_enrolls(saved_enroll, current_enroll)

        if is_matched:
            return jsonify({"status": "success", "match": True, "message": "Acceso concedido"})
        else:
            return jsonify({"status": "success", "match": False, "message": "La huella no coincide"})

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route('/match_offline', methods=['POST'])
def match_offline():
    """Compara dos huellas en Base64 sin activar el lector."""
    try:
        data = request.json
        if not data or 'template1' not in data or 'template2' not in data:
            return jsonify({"status": "error", "message": "Faltan huellas"}), 400

        # Convertir ambas de Base64 a bytes
        t1_bytes = binascii.a2b_base64(data['template1'])
        t2_bytes = binascii.a2b_base64(data['template2'])

        # Crear objetos Enroll para la comparación
        enroll1 = Enroll()
        enroll1.template = t1_bytes
        enroll1._status = 0
        enroll1.template_type = 2002 # ISO

        enroll2 = Enroll()
        enroll2.template = t2_bytes
        enroll2._status = 0
        enroll2.template_type = 2002 # ISO

        # Comparar digitalmente (sin luz)
        is_matched = match_enrolls(enroll1, enroll2)
        return jsonify({"status": "success", "match": is_matched})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/identify', methods=['POST'])
def identify():
    """Compara una huella contra una lista (1:N) en una sola llamada."""
    try:
        data = request.json
        if not data or 'template' not in data or 'templates' not in data:
            return jsonify({"status": "error", "message": "Faltan datos"}), 400

        # Preparar la huella capturada
        captured_bytes = binascii.a2b_base64(data['template'])
        captured_enroll = Enroll()
        captured_enroll.template = captured_bytes
        captured_enroll._status = 0
        captured_enroll.template_type = 2002

        # Recorrer la lista enviada desde la web
        for index, saved_template_base64 in enumerate(data['templates']):
            if not saved_template_base64: continue

            try:
                saved_bytes = binascii.a2b_base64(saved_template_base64)
                saved_enroll = Enroll()
                saved_enroll.template = saved_bytes
                saved_enroll._status = 0
                saved_enroll.template_type = 2002

                if match_enrolls(saved_enroll, captured_enroll):
                    return jsonify({"status": "success", "match": True, "index": index})
            except:
                continue

        return jsonify({"status": "success", "match": False})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/ping', methods=['GET'])
def ping():
    """Revisa si el lector USB está conectado sin encender la luz."""
    try:
        bm.detect_scanners()
        connected = len(bm.scanners()) > 0
        return jsonify({
            "status": "success", 
            "connected": connected
        })
    except:
        return jsonify({
            "status": "error", 
            "connected": False
        })

if __name__ == '__main__':
    print("--- Agente BioMini para Web ---")
    print("Corriendo en http://localhost:5000")
    print("Rutas disponibles:")
    print(" - GET  /ping   : Revisa conexión sin luz")
    print(" - GET  /scan   : Captura nueva huella")
    print(" - POST /verify : Compara dedo vs huella guardada")
    app.run(port=5000)
