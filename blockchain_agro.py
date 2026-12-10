
import hashlib
import json
from datetime import datetime


class BloqueTelemetria:
    """Representa un bloque inmutable de telemetría agroindustrial."""

    def __init__(self, indice, datos_lectura, hash_anterior):
        self.indice = indice
        self.marca_tiempo = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.datos_lectura = datos_lectura
        self.hash_anterior = hash_anterior
        self.hash_actual = self.calcular_hash()

    def calcular_hash(self):
        contenido = json.dumps({
            "indice": self.indice,
            "marca_tiempo": self.marca_tiempo,
            "datos": self.datos_lectura,
            "hash_anterior": self.hash_anterior
        }, sort_keys=True)

        return hashlib.sha256(contenido.encode("utf-8")).hexdigest()


class CadenaTrazabilidad:
    """Gestiona la cadena de bloques y valida su integridad."""

    def __init__(self):
        self.cadena = [self._crear_bloque_genesis()]

    def _crear_bloque_genesis(self):
        return BloqueTelemetria(
            0,
            {"mensaje": "Bloque Genesis AgroClima Lambayeque"},
            "0" * 64
        )

    def registrar_bloque(self, datos_lectura):
        ultimo_bloque = self.cadena[-1]

        nuevo_bloque = BloqueTelemetria(
            indice=len(self.cadena),
            datos_lectura=datos_lectura,
            hash_anterior=ultimo_bloque.hash_actual
        )

        self.cadena.append(nuevo_bloque)

        return nuevo_bloque

    def verificar_integridad(self):
        for i in range(1, len(self.cadena)):
            actual = self.cadena[i]
            anterior = self.cadena[i - 1]

            if actual.hash_actual != actual.calcular_hash():
                return False, f"Alteración detectada en el bloque #{actual.indice}"

            if actual.hash_anterior != anterior.hash_actual:
                return False, f"Cadena rota entre bloque #{anterior.indice} y #{actual.indice}"

        return True, "Cadena íntegra: Ningún registro ha sido alterado."


# Ejemplo rápido de ejecución
if __name__ == "__main__":
    agro_cadena = CadenaTrazabilidad()

    agro_cadena.registrar_bloque({
        "sensor": "S1",
        "temperatura": 26.5,
        "humedad": 68
    })

    agro_cadena.registrar_bloque({
        "sensor": "S2",
        "temperatura": 27.1,
        "humedad": 65
    })

    es_valida, mensaje = agro_cadena.verificar_integridad()

    print(f"Estado: {mensaje}")
