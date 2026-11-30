import asyncio

import flet as ft

from estilo import AMBAR, BLANCO, CORAL, FONDO, LILA, LILA_CLARO, MENTA, MORADO, MORADO_OSCURO, TEXTO_SUAVE
from invernadero import Invernadero
from pestanas.configuracion import PestanaConfiguracion
from pestanas.control import PestanaControl
from pestanas.graficas import PestanaGraficas
from pestanas.historial import PestanaHistorial
from pestanas.panel import PestanaPanel

SEGUNDOS_ACTUALIZAR = 2


class AppInvernadero:
    def __init__(self, page):
        self.page = page
        self.abierta = True
        self.invernadero = Invernadero()

        self.pestanas = [
            PestanaPanel(self.invernadero),
            PestanaControl(self.invernadero, self.refrescar),
            PestanaGraficas(self.invernadero, self.refrescar),
            PestanaConfiguracion(self.invernadero, self.refrescar),
            PestanaHistorial(page, self.invernadero, self.refrescar),
        ]

        self.configurar_pagina()
        self.page.add(ft.Column([self.crear_encabezado(), self.crear_pestanas()], spacing=10, expand=True))

        self.invernadero.conexion.iniciar()
        self.page.run_task(self.repetir)

    def configurar_pagina(self):
        self.page.title = "Invernadero IoT"
        self.page.theme_mode = ft.ThemeMode.LIGHT
        self.page.theme = ft.Theme(color_scheme_seed=MORADO)
        self.page.bgcolor = FONDO
        self.page.padding = 20
        self.page.window.width = 1120
        self.page.window.height = 780
        self.page.window.min_width = 980
        self.page.window.min_height = 700
        self.page.on_close = self.cerrar

    def crear_encabezado(self):
        self.txt_fuente = ft.Text("--", size=14, color=LILA_CLARO)
        self.icono_alarma = ft.Icon(ft.Icons.CHECK_CIRCLE, color=BLANCO, size=22)
        self.txt_alarma = ft.Text("--", size=16, weight=ft.FontWeight.BOLD, color=BLANCO)
        self.caja_alarma = ft.Container(
            content=ft.Row([self.icono_alarma, self.txt_alarma], spacing=8, tight=True),
            bgcolor=MENTA,
            border_radius=30,
            padding=ft.Padding.symmetric(horizontal=20, vertical=12),
            animate=ft.Animation(400),
        )
        titulo = ft.Column(
            [ft.Text("Invernadero IoT", size=26, weight=ft.FontWeight.BOLD, color=BLANCO), self.txt_fuente],
            spacing=2,
            expand=True,
        )
        return ft.Container(
            content=ft.Row([ft.Icon(ft.Icons.ECO, color=AMBAR, size=44), titulo, self.caja_alarma], spacing=16),
            gradient=ft.LinearGradient(colors=[MORADO_OSCURO, MORADO]),
            border_radius=22,
            padding=18,
        )

    def crear_pestanas(self):
        nombres = ft.TabBar(
            tabs=[
                ft.Tab(label="Panel", icon=ft.Icons.DASHBOARD),
                ft.Tab(label="Control", icon=ft.Icons.TUNE),
                ft.Tab(label="Gráficas", icon=ft.Icons.SHOW_CHART),
                ft.Tab(label="Configuración", icon=ft.Icons.SETTINGS),
                ft.Tab(label="Historial", icon=ft.Icons.HISTORY),
            ],
            label_color=MORADO,
            unselected_label_color=TEXTO_SUAVE,
            indicator_color=MORADO,
            divider_color=LILA_CLARO,
        )
        contenidos = ft.TabBarView(
            controls=[ft.Container(pestana.crear(), padding=12) for pestana in self.pestanas],
            expand=True,
        )
        self.tabs = ft.Tabs(
            content=ft.Column([nombres, contenidos], spacing=0, expand=True),
            length=len(self.pestanas),
            expand=True,
            on_change=self.cambiar_pestana,
        )
        return self.tabs

    async def repetir(self):
        while self.abierta:
            self.invernadero.actualizar()
            self.refrescar()
            await asyncio.sleep(SEGUNDOS_ACTUALIZAR)

    def refrescar(self):
        self.mostrar_encabezado()
        self.pestanas[self.tabs.selected_index].actualizar()
        self.page.update()

    def mostrar_encabezado(self):
        if self.invernadero.fuente == "ESP32":
            self.txt_fuente.value = "Datos reales del ESP32 (maqueta)"
        else:
            self.txt_fuente.value = "Datos simulados (sin ESP32)"

        if self.invernadero.sensor_fallando():
            self.mostrar_alarma("Sensor sin lectura", ft.Icons.SENSORS_OFF, LILA)
        elif self.invernadero.hay_alarma():
            self.mostrar_alarma("Temperatura alta", ft.Icons.WARNING, CORAL)
        else:
            self.mostrar_alarma("Temperatura normal", ft.Icons.CHECK_CIRCLE, MENTA)

    def mostrar_alarma(self, texto, icono, color):
        self.txt_alarma.value = texto
        self.icono_alarma.icon = icono
        self.caja_alarma.bgcolor = color

    def cambiar_pestana(self, evento):
        self.refrescar()

    def cerrar(self, evento):
        self.abierta = False


if __name__ == "__main__":
    ft.run(AppInvernadero)
