import csv
import random
import time

from conexion import ConexionMQTT

VENTANA_ABIERTA = 0
VENTANA_CERRADA = 145

UMBRAL_TEMP_INICIAL = 30.0
UMBRAL_TEMP_MIN = 20
UMBRAL_TEMP_MAX = 45

UMBRAL_BOMBILLO_INICIAL = 25.0
UMBRAL_BOMBILLO_MIN = 10
UMBRAL_BOMBILLO_MAX = 45
HISTERESIS_BOMBILLO = 0.5
HISTERESIS_COMPUERTA = 2

MAX_MEDICIONES = 5000
MAX_EVENTOS = 500

COLUMNAS_MEDICIONES = [
    "Fecha", "Hora", "Temperatura (°C)", "Humedad (%)", "Umbral (°C)",
    "Modo", "Apertura (%)", "Bombillo", "Alarma", "Fuente",
]
COLUMNAS_EVENTOS = ["Fecha", "Hora", "Evento"]


class Invernadero:
    def __init__(self):
        self.temperatura = 25.0
        self.humedad = 60.0
        self.umbral_temp = UMBRAL_TEMP_INICIAL
        self.umbral_bombillo = UMBRAL_BOMBILLO_INICIAL
        self.modo = "AUTO"
        self.angulo = VENTANA_CERRADA
        self.bombillo = False
        self.silenciado = False

        self.fuente = ""
        self.habia_alarma = False
        self.mediciones = []
        self.eventos = []

        self.conexion = ConexionMQTT()

    def apertura(self):
        return round((VENTANA_CERRADA - self.angulo) / VENTANA_CERRADA * 100)

    def es_manual(self):
        return self.modo == "MANUAL"

    def sensor_fallando(self):
        return self.temperatura == 0 and self.humedad == 0

    def hay_alarma(self):
        return self.temperatura > self.umbral_temp

    def actualizar(self):
        if self.conexion.hay_datos():
            self.leer_esp32()
            fuente = "ESP32"
        else:
            self.simular()
            fuente = "Simulado"

        if fuente != self.fuente:
            self.fuente = fuente
            self.registrar_evento("Usando datos del ESP32" if fuente == "ESP32" else "Usando datos simulados")

        if not self.sensor_fallando():
            self.revisar_alarma()
            self.registrar_medicion()

    def leer_esp32(self):
        datos = self.conexion.datos
        self.temperatura = datos.get("temp_promedio", self.temperatura)
        self.humedad = datos.get("humedad", self.humedad)

        if self.conexion.comando_ya_aplicado():
            self.modo = datos.get("modo", self.modo)
            self.umbral_temp = datos.get("umbral_temp", self.umbral_temp)
            self.umbral_bombillo = datos.get("umbral_bombillo", self.umbral_bombillo)
            self.angulo = datos.get("angulo_ventana", self.angulo)
            self.bombillo = datos.get("bombillo", self.bombillo)
            self.silenciado = datos.get("silenciado", self.silenciado)

    def simular(self):
        if self.sensor_fallando():
            self.temperatura = 25.0

        self.temperatura += random.uniform(-0.1, 0.4)
        self.temperatura -= 0.6 * self.apertura() / 100
        self.temperatura = max(15, min(self.temperatura, 40))
        self.humedad = max(40, min(self.humedad + random.uniform(-2, 2), 80))

        if not self.es_manual():
            self.simular_compuerta()
            self.simular_bombillo()

    def simular_compuerta(self):
        if self.hay_alarma():
            self.angulo = VENTANA_ABIERTA
        elif self.temperatura < self.umbral_temp - HISTERESIS_COMPUERTA:
            self.angulo = VENTANA_CERRADA

    def simular_bombillo(self):
        if self.temperatura >= self.umbral_bombillo:
            self.bombillo = True
        elif self.temperatura < self.umbral_bombillo - HISTERESIS_BOMBILLO:
            self.bombillo = False

    def revisar_alarma(self):
        alarma = self.hay_alarma()
        if alarma and not self.habia_alarma:
            self.registrar_evento(f"ALARMA: {self.temperatura:.1f} °C supera el umbral")
        if not alarma and self.habia_alarma:
            self.registrar_evento("La temperatura volvió a la normalidad")
        self.habia_alarma = alarma

    def cambiar_modo(self, modo):
        self.modo = modo
        if modo == "AUTO":
            self.silenciado = False
        self.conexion.enviar({"modo": modo})
        self.registrar_evento(f"Modo cambiado a {modo}")

    def mover_compuerta(self, apertura):
        self.angulo = round(VENTANA_CERRADA * (1 - apertura / 100))
        self.conexion.enviar({"angulo_forzado": self.angulo})
        self.registrar_evento(f"Compuerta movida al {apertura:.0f} %")

    def cambiar_bombillo(self, prender):
        self.bombillo = prender
        self.conexion.enviar({"bombillo": prender})
        self.registrar_evento("Bombillo prendido" if prender else "Bombillo apagado")

    def cambiar_silencio(self, silenciar):
        self.silenciado = silenciar
        self.conexion.enviar({"silenciar": silenciar})
        self.registrar_evento("Pitido silenciado" if silenciar else "Pitido activado")

    def cambiar_umbral_temp(self, valor):
        self.umbral_temp = valor
        self.conexion.enviar({"umbral_temp": valor})
        self.registrar_evento(f"Umbral de alarma cambiado a {valor} °C")

    def cambiar_umbral_bombillo(self, valor):
        self.umbral_bombillo = valor
        self.conexion.enviar({"umbral_bombillo": valor})
        self.registrar_evento(f"Umbral del bombillo cambiado a {valor} °C")

    def registrar_evento(self, texto):
        self.eventos.append([time.strftime("%Y-%m-%d"), time.strftime("%H:%M:%S"), texto])
        del self.eventos[:-MAX_EVENTOS]

    def registrar_medicion(self):
        self.mediciones.append({
            "fecha": time.strftime("%Y-%m-%d"),
            "hora": time.strftime("%H:%M:%S"),
            "temperatura": self.temperatura,
            "humedad": self.humedad,
            "umbral": self.umbral_temp,
            "modo": self.modo,
            "apertura": self.apertura(),
            "bombillo": "Prendido" if self.bombillo else "Apagado",
            "alarma": "Alta" if self.hay_alarma() else "Normal",
            "fuente": self.fuente,
        })
        del self.mediciones[:-MAX_MEDICIONES]

    def borrar_historial(self):
        self.mediciones.clear()
        self.eventos.clear()
        self.registrar_evento("Historial borrado")

    def guardar_mediciones(self, ruta):
        filas = []
        for medicion in self.mediciones:
            fila = list(medicion.values())
            filas.append([self.numero_para_excel(valor) for valor in fila])
        self.guardar_csv(ruta, COLUMNAS_MEDICIONES, filas)

    def guardar_eventos(self, ruta):
        self.guardar_csv(ruta, COLUMNAS_EVENTOS, self.eventos)

    def numero_para_excel(self, valor):
        if isinstance(valor, float):
            return f"{valor:.1f}".replace(".", ",")
        return valor

    def guardar_csv(self, ruta, columnas, filas):
        with open(ruta, "w", newline="", encoding="utf-8-sig") as archivo:
            escritor = csv.writer(archivo, delimiter=";")
            escritor.writerow(columnas)
            escritor.writerows(filas)
