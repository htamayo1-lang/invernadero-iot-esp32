import json
import time

import paho.mqtt.client as mqtt

BROKER = "broker.hivemq.com"
PUERTO = 1883
TOPIC_DATOS = "invernadero/telemetria"
TOPIC_COMANDOS = "invernadero/comandos"
SEGUNDOS_SIN_DATOS = 6


class ConexionMQTT:
    def __init__(self):
        self.conectado = False
        self.datos = None
        self.hora_datos = 0
        self.hora_comando = 0

        self.cliente = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        self.cliente.on_connect = self.al_conectar
        self.cliente.on_disconnect = self.al_desconectar
        self.cliente.on_message = self.al_recibir

    def iniciar(self):
        self.cliente.connect_async(BROKER, PUERTO)
        self.cliente.loop_start()

    def al_conectar(self, cliente, userdata, flags, codigo, propiedades):
        self.conectado = True
        cliente.subscribe(TOPIC_DATOS)

    def al_desconectar(self, cliente, userdata, flags, codigo, propiedades):
        self.conectado = False

    def al_recibir(self, cliente, userdata, mensaje):
        try:
            datos = json.loads(mensaje.payload)
        except ValueError:
            return

        if isinstance(datos, dict):
            self.datos = datos
            self.hora_datos = time.time()

    def enviar(self, comando):
        self.hora_comando = time.time()
        self.cliente.publish(TOPIC_COMANDOS, json.dumps(comando))

    def hay_datos(self):
        return self.datos is not None and time.time() - self.hora_datos < SEGUNDOS_SIN_DATOS

    def comando_ya_aplicado(self):
        return self.hora_datos > self.hora_comando + 1
