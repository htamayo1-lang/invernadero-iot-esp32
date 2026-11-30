import flet as ft

from estilo import AMBAR, CORAL, FONDO, LILA, LILA_CLARO, MENTA, MORADO, TEXTO, tarjeta, texto_suave

TEMP_MAX = 50
BARRAS = 30
ALTO_BARRAS = 110
EVENTOS_RECIENTES = 12


class PestanaPanel:
    def __init__(self, invernadero):
        self.invernadero = invernadero

    def crear(self):
        medidores = ft.Row([self.crear_temperatura(), self.crear_humedad(), self.crear_barras()], spacing=16)
        inferior = ft.Row(
            [self.crear_estado(), self.crear_eventos()],
            spacing=16,
            expand=True,
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
        )
        return ft.Column([medidores, inferior], spacing=16)

    def crear_medidor(self, color):
        anillo = ft.ProgressRing(value=0, width=120, height=120, stroke_width=12, color=color, bgcolor=LILA_CLARO)
        texto = ft.Text("--", size=24, weight=ft.FontWeight.BOLD, color=TEXTO)
        medidor = ft.Stack([anillo, ft.Container(texto, width=120, height=120, alignment=ft.Alignment.CENTER)])
        return anillo, texto, ft.Row([medidor], alignment=ft.MainAxisAlignment.CENTER)

    def crear_temperatura(self):
        self.anillo_temp, self.txt_temp, medidor = self.crear_medidor(MORADO)
        return tarjeta("Temperatura", ft.Icons.THERMOSTAT, medidor, expand=2, alto=200)

    def crear_humedad(self):
        self.anillo_hum, self.txt_hum, medidor = self.crear_medidor(LILA)
        return tarjeta("Humedad", ft.Icons.WATER_DROP, medidor, expand=2, alto=200)

    def crear_barras(self):
        self.barras = [ft.Container(height=4, expand=True, bgcolor=LILA_CLARO, border_radius=4) for _ in range(BARRAS)]
        fila = ft.Row(
            self.barras,
            spacing=4,
            height=ALTO_BARRAS + 10,
            vertical_alignment=ft.CrossAxisAlignment.END,
        )
        return tarjeta("Último minuto", ft.Icons.BAR_CHART, fila, expand=4, alto=200)

    def crear_estado(self):
        self.icono_modo, self.txt_modo, caja_modo = self.crear_caja("Modo", ft.Icons.AUTO_MODE)
        self.icono_compuerta, self.txt_compuerta, caja_compuerta = self.crear_caja("Compuerta", ft.Icons.SENSOR_DOOR)
        self.icono_bombillo, self.txt_bombillo, caja_bombillo = self.crear_caja("Bombillo", ft.Icons.LIGHTBULB)
        self.icono_pitido, self.txt_pitido, caja_pitido = self.crear_caja("Pitido", ft.Icons.VOLUME_UP)

        estirar = ft.CrossAxisAlignment.STRETCH
        cajas = ft.Column(
            [
                ft.Row([caja_modo, caja_compuerta], spacing=12, expand=True, vertical_alignment=estirar),
                ft.Row([caja_bombillo, caja_pitido], spacing=12, expand=True, vertical_alignment=estirar),
            ],
            spacing=12,
            expand=True,
        )
        return tarjeta("Estado", ft.Icons.DASHBOARD, cajas, expand=3)

    def crear_caja(self, nombre, icono):
        imagen = ft.Icon(icono, size=30, color=MORADO)
        valor = texto_suave("--", 14)
        nombre_caja = ft.Text(nombre, size=14, weight=ft.FontWeight.BOLD, color=TEXTO)
        textos = ft.Column([nombre_caja, valor], spacing=0, tight=True)
        caja = ft.Container(
            content=ft.Row([imagen, textos], spacing=12),
            bgcolor=FONDO,
            border_radius=14,
            padding=14,
            expand=True,
        )
        return imagen, valor, caja

    def crear_eventos(self):
        self.lista_eventos = ft.ListView(expand=True, spacing=6)
        return tarjeta("Eventos recientes", ft.Icons.NOTIFICATIONS, self.lista_eventos, expand=2)

    def actualizar(self):
        inv = self.invernadero
        alarma = inv.hay_alarma()

        self.txt_temp.value = f"{inv.temperatura:.1f} °C"
        self.anillo_temp.value = inv.temperatura / TEMP_MAX
        self.anillo_temp.color = CORAL if alarma else MORADO
        self.txt_hum.value = f"{inv.humedad:.0f} %"
        self.anillo_hum.value = inv.humedad / 100

        self.txt_modo.value = "Manual" if inv.es_manual() else "Automático"
        self.txt_compuerta.value = self.texto_compuerta()
        self.icono_compuerta.color = MORADO if inv.apertura() > 0 else LILA
        self.txt_bombillo.value = "Prendido" if inv.bombillo else "Apagado"
        self.icono_bombillo.color = AMBAR if inv.bombillo else LILA
        self.actualizar_pitido(alarma)

        self.actualizar_barras()
        self.actualizar_eventos()

    def texto_compuerta(self):
        apertura = self.invernadero.apertura()
        if apertura == 0:
            return "Cerrada"
        if apertura == 100:
            return "Abierta"
        return f"Abierta al {apertura} %"

    def actualizar_pitido(self, alarma):
        if self.invernadero.silenciado:
            self.txt_pitido.value = "Silenciado"
            self.icono_pitido.icon = ft.Icons.VOLUME_OFF
            self.icono_pitido.color = LILA
        else:
            self.txt_pitido.value = "Sonando" if alarma else "Activado"
            self.icono_pitido.icon = ft.Icons.VOLUME_UP
            self.icono_pitido.color = CORAL if alarma else MENTA

    def actualizar_barras(self):
        ultimas = self.invernadero.mediciones[-BARRAS:]
        vacias = BARRAS - len(ultimas)

        for barra in self.barras[:vacias]:
            barra.height = 4
            barra.bgcolor = LILA_CLARO
            barra.tooltip = None

        for barra, medicion in zip(self.barras[vacias:], ultimas):
            barra.height = max(4, medicion["temperatura"] / TEMP_MAX * ALTO_BARRAS)
            barra.bgcolor = CORAL if medicion["alarma"] == "Alta" else MORADO
            barra.tooltip = f"{medicion['hora']}   {medicion['temperatura']:.1f} °C"

    def actualizar_eventos(self):
        recientes = self.invernadero.eventos[-EVENTOS_RECIENTES:]
        self.lista_eventos.controls = [
            ft.Row([texto_suave(hora, 12), ft.Text(texto, size=13, color=TEXTO, expand=True)], spacing=10)
            for fecha, hora, texto in reversed(recientes)
        ]
