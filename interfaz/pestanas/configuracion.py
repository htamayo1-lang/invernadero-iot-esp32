import time

import flet as ft

import conexion
import invernadero as inv
from estilo import CORAL, LILA, LILA_CLARO, MENTA, MORADO, TEXTO, boton, tarjeta, texto_suave


class AjusteUmbral:
    def __init__(self, nombre, icono, ayuda, minimo, maximo, guardar):
        self.nombre = nombre
        self.icono = icono
        self.ayuda = ayuda
        self.minimo = minimo
        self.maximo = maximo
        self.guardar = guardar
        self.valor_mostrado = None

    def crear(self):
        self.slider = ft.Slider(
            min=self.minimo,
            max=self.maximo,
            value=self.minimo,
            divisions=(self.maximo - self.minimo) * 2,
            active_color=MORADO,
            inactive_color=LILA_CLARO,
            on_change=self.mover_slider,
        )
        self.campo = ft.TextField(
            label="Valor",
            suffix="°C",
            width=130,
            dense=True,
            border_radius=12,
            border_color=LILA,
            focused_border_color=MORADO,
            on_submit=self.aplicar,
        )
        self.txt_mensaje = ft.Text("", size=13, expand=True)
        fila = ft.Row([self.campo, boton("Aplicar", ft.Icons.CHECK, self.aplicar), self.txt_mensaje], spacing=12)
        contenido = ft.Column([texto_suave(self.ayuda), self.slider, fila], spacing=10)
        return tarjeta(self.nombre, self.icono, contenido, expand=True)

    def mostrar(self, valor):
        if valor == self.valor_mostrado:
            return
        self.valor_mostrado = valor
        self.campo.value = str(valor)
        self.slider.value = max(self.minimo, min(valor, self.maximo))

    def mover_slider(self, evento):
        self.campo.value = str(round(self.slider.value, 1))
        self.campo.update()

    def aplicar(self, evento):
        try:
            valor = float(self.campo.value.replace(",", "."))
        except ValueError:
            self.mostrar_mensaje("Error: escribe un número", CORAL)
            return

        if not self.minimo <= valor <= self.maximo:
            self.mostrar_mensaje(f"Error: debe estar entre {self.minimo} y {self.maximo}", CORAL)
            return

        self.mostrar_mensaje(f"Guardado: {valor} °C", MENTA)
        self.guardar(valor)

    def mostrar_mensaje(self, texto, color):
        self.txt_mensaje.value = texto
        self.txt_mensaje.color = color
        self.txt_mensaje.update()


class PestanaConfiguracion:
    def __init__(self, invernadero, refrescar):
        self.invernadero = invernadero
        self.refrescar = refrescar

    def crear(self):
        self.ajuste_temp = AjusteUmbral(
            "Temperatura umbral de alarma",
            ft.Icons.THERMOSTAT,
            "Si la temperatura pasa este valor, suena la alarma y se abre la compuerta.",
            inv.UMBRAL_TEMP_MIN,
            inv.UMBRAL_TEMP_MAX,
            self.guardar_umbral_temp,
        )
        self.ajuste_bombillo = AjusteUmbral(
            "Temperatura umbral del bombillo",
            ft.Icons.LIGHTBULB,
            "En Automático el bombillo se prende al llegar a este valor.",
            inv.UMBRAL_BOMBILLO_MIN,
            inv.UMBRAL_BOMBILLO_MAX,
            self.guardar_umbral_bombillo,
        )
        ajustes = ft.Row([self.ajuste_temp.crear(), self.ajuste_bombillo.crear()], spacing=16)
        restaurar = boton("Restaurar valores iniciales", ft.Icons.RESTART_ALT, self.restaurar)
        return ft.Column(
            [ajustes, ft.Row([restaurar]), self.crear_conexion()],
            spacing=16,
            scroll=ft.ScrollMode.AUTO,
        )

    def crear_conexion(self):
        self.txt_broker = ft.Text("--", size=14, color=TEXTO)
        self.txt_esp32 = ft.Text("--", size=14, color=TEXTO)
        self.txt_ultimo = ft.Text("--", size=14, color=TEXTO)
        contenido = ft.Column(
            [
                self.crear_dato("Broker MQTT", ft.Text(conexion.BROKER, size=14, color=TEXTO)),
                self.crear_dato("Conexión al broker", self.txt_broker),
                self.crear_dato("ESP32", self.txt_esp32),
                self.crear_dato("Último dato", self.txt_ultimo),
                self.crear_dato("Recibe en", ft.Text(conexion.TOPIC_DATOS, size=14, color=TEXTO)),
                self.crear_dato("Envía a", ft.Text(conexion.TOPIC_COMANDOS, size=14, color=TEXTO)),
            ],
            spacing=8,
        )
        return tarjeta("Conexión", ft.Icons.WIFI, contenido)

    def crear_dato(self, nombre, valor):
        etiqueta = ft.Container(texto_suave(nombre, 14), width=170)
        return ft.Row([etiqueta, valor])

    def actualizar(self):
        enlace = self.invernadero.conexion
        self.ajuste_temp.mostrar(self.invernadero.umbral_temp)
        self.ajuste_bombillo.mostrar(self.invernadero.umbral_bombillo)

        self.txt_broker.value = "Conectado" if enlace.conectado else "Desconectado"
        self.txt_broker.color = MENTA if enlace.conectado else CORAL
        self.txt_esp32.value = "Enviando datos" if enlace.hay_datos() else "Sin datos (se usan datos simulados)"
        self.txt_esp32.color = MENTA if enlace.hay_datos() else CORAL

        if enlace.datos is None:
            self.txt_ultimo.value = "Ninguno"
        else:
            self.txt_ultimo.value = time.strftime("%H:%M:%S", time.localtime(enlace.hora_datos))

    def guardar_umbral_temp(self, valor):
        self.invernadero.cambiar_umbral_temp(valor)
        self.refrescar()

    def guardar_umbral_bombillo(self, valor):
        self.invernadero.cambiar_umbral_bombillo(valor)
        self.refrescar()

    def restaurar(self, evento):
        self.ajuste_temp.valor_mostrado = None
        self.ajuste_bombillo.valor_mostrado = None
        self.guardar_umbral_temp(inv.UMBRAL_TEMP_INICIAL)
        self.guardar_umbral_bombillo(inv.UMBRAL_BOMBILLO_INICIAL)
