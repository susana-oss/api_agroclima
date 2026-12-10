
import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from modelo_sensor import LecturaSensor
from servicio_ia import generar_recomendacion_agronomica
from blockchain_agro import CadenaTrazabilidad


load_dotenv()


servidor_web = Flask(__name__)
CORS(servidor_web)

historial_lecturas = []

# Inicializar la cadena Blockchain
cadena_trazabilidad = CadenaTrazabilidad()


nombre_empresa = os.environ.get("NOMBRE_EMPRESA", "AgroClima Lambayeque")
modo_sistema = os.environ.get("MODO_SISTEMA", "PRODUCCION")


@servidor_web.route('/', methods=['GET'])
def ruta_principal():
    return jsonify({
        "servicio": nombre_empresa,
        "modo": modo_sistema
    }), 200


@servidor_web.route('/telemetria', methods=['GET'])
def consultar_telemetria():
    return jsonify(historial_lecturas), 200


@servidor_web.route('/telemetria', methods=['POST'])
def registrar_telemetria():

    datos_recibidos = request.get_json(silent=True)

    if not isinstance(datos_recibidos, dict) or 'temperatura' not in datos_recibidos or 'humedad' not in datos_recibidos:
        return jsonify({"error": "Datos incompletos"}), 400

    try:
        nueva_lectura = LecturaSensor(
            identificador_lote=datos_recibidos.get("lote", "LOTE-GENERAL-01"),
            valor_temperatura=datos_recibidos["temperatura"],
            valor_humedad=datos_recibidos["humedad"]
        )

        resultado_sensor = nueva_lectura.convertir_a_diccionario()

        # Consultar al servicio de Inteligencia Artificial
        consejo_ia = generar_recomendacion_agronomica(
            lote=resultado_sensor["identificador_lote"],
            temperatura=resultado_sensor["temperatura"],
            humedad=resultado_sensor["humedad"],
            estado_alerta=resultado_sensor["estado"]
        )

        # Incorporar la recomendacion generada por Gemini
        resultado_sensor["recomendacion_ia"] = consejo_ia

        # Registrar la lectura en Blockchain
        bloque = cadena_trazabilidad.registrar_bloque(
            resultado_sensor.copy()
        )

        # Incorporar el hash SHA-256 del bloque
        resultado_sensor["hash_bloque"] = bloque.hash_actual

        # Guardar la lectura junto con la recomendacion y el hash
        historial_lecturas.append(resultado_sensor)

        return jsonify({
            "mensaje": "Lectura procesada con IA y sellada en Blockchain",
            "datos_guardados": resultado_sensor
        }), 201

    except (ValueError, TypeError):
        return jsonify({"error": "Formato no valido"}), 400


# Endpoint para verificar la integridad de Blockchain
@servidor_web.route('/auditoria', methods=['GET'])
def auditar_blockchain():

    es_valida, detalle = cadena_trazabilidad.verificar_integridad()

    bloques_exportados = [
        {
            "indice": b.indice,
            "timestamp": b.marca_tiempo,
            "hash_anterior": b.hash_anterior,
            "hash_actual": b.hash_actual,
            "datos": b.datos_lectura
        }
        for b in cadena_trazabilidad.cadena
    ]

    return jsonify({
        "integridad_verificada": es_valida,
        "estado_auditoria": detalle,
        "total_bloques": len(bloques_exportados),
        "blockchain": bloques_exportados
    }), 200


if __name__ == '__main__':
    puerto = int(os.environ.get("PORT", os.environ.get("PUERTO_LOCAL", 5000)))
    servidor_web.run(host='0.0.0.0', port=puerto, debug=True)
