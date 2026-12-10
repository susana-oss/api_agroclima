import os
from google import genai


def generar_recomendacion_agronomica(lote, temperatura, humedad, estado_alerta):
    """Consulta a Gemini para obtener una recomendacion agronomica."""

    clave_api = os.environ.get("GEMINI_API_KEY")

    if not clave_api:
        return "Modo sin IA: Configure GEMINI_API_KEY en el archivo .env."

    try:
        cliente_ia = genai.Client(api_key=clave_api)

        prompt = (
            "Actua como un ingeniero agronomo especialista "
            "en la conservacion de arandanos en Lambayeque, Peru. "

            "Reglas estrictas de planta (NO las cuestiones): "
            "<4.0°C es CONGELAMIENTO; "
            "4.0°C-6.0°C es OPTIMO; "
            ">6.0°C es DESCOMPOSICION. "

            "Datos reportados por el sistema: "
            f"Lote={lote}, "
            f"Temperatura={temperatura}°C, "
            f"Humedad={humedad}%, "
            f"Estado={estado_alerta}. "

            "Cumple obligatoriamente las siguientes instrucciones: "

            "1. Acepta el estado reportado por el sistema como valido. "
            "2. No contradigas ni modifiques las reglas de la planta. "
            "3. Si existe riesgo de congelamiento, indica verificar "
            "el sensor y aumentar la temperatura al rango de 4°C a 6°C. "
            "4. Si la temperatura es optima, indica mantener "
            "la temperatura actual y continuar el monitoreo. "
            "5. Si existe riesgo de descomposicion, indica verificar "
            "el sensor y reducir la temperatura al rango de 4°C a 6°C. "
            "6. No inventes limites de humedad ni datos adicionales. "
            "7. No autorices la exportacion ni el despacho del producto. "
            "8. Utiliza palabras sencillas y evita terminos ambiguos. "
            "9. Redacta un maximo de dos oraciones breves. "
            "10. Indica solamente la accion que debe realizar el operario, "
            "sujeta a la verificacion de las condiciones reales."
        )

        respuesta = cliente_ia.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        return respuesta.text.strip()

    except Exception:
        return "No se pudo conectar con el servicio de IA."