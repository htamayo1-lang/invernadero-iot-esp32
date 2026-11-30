import flet as ft

from estilo import AMBAR, CORAL, LILA, LILA_CLARO, MENTA, MORADO, TEXTO, boton, tarjeta, texto_suave


class PestanaControl:
    def __init__(self, invernadero, refrescar):
        self.invernadero = invernadero
        self.refrescar = refrescar
        self.moviendo_slider = False

    def crear(self):
        inferior = ft.Row([self.crear_bombillo(), self.crear_pitido()], spacing=16)
        return ft.Column([self.crear_modo(), self.crear_compuerta(), inferior], spacing=16, scroll=ft.ScrollMode.AUTO)

    def crear_modo(self):
        self.selector_modo = ft.SegmentedButton(
            segments=[
                ft.Segment(value="AUTO", label=ft.Text("Automático"), icon=ft.Icon(ft.Icons.AUTO_MODE)),
                ft.Segment(value="MANUAL", label=ft.Text("Manual"), icon=ft.Icon(ft.Icons.PAN_TOOL)),
            ],
            selected=["AUTO"],
            show_selected_icon=False,
            on_change=self.cambiar_modo,
        )
        self.txt_ayuda = texto_suave(expand=True)
        return tarjeta("Modo de trabajo", ft.Icons.TUNE, ft.Row([self.selector_modo, self.txt_ayuda], spacing=16))

    def crear_compuerta(self):
        self.txt_apertura = ft.Text("--", size=28, weight=ft.FontWeight.BOLD, color=TEXTO, width=100)
        self.slider = ft.Slider(
            min=0,
            max=100,
            divisions=20,
            label="{value} %",
            active_color=MORADO,
            inactive_color=LILA_CLARO,
            expand=True,
            on_change_start=self.empezar_slider,
            on_change=self.mover_slider,
            on_change_end=self.soltar_slider,
        )
        self.btn_abrir = boton("Abrir", ft.Icons.KEYBOARD_ARROW_UP, self.abrir_compuerta)
        self.btn_cerrar = boton("Cerrar", ft.Icons.KEYBOARD_ARROW_DOWN, self.cerrar_compuerta)
        contenido = ft.Row([self.txt_apertura, self.slider, self.btn_abrir, self.btn_cerrar], spacing=12)
        return tarjeta("Compuerta", ft.Icons.SENSOR_DOOR, contenido)

    def crear_bombillo(self):
        self.icono_bombillo = ft.Icon(ft.Icons.LIGHTBULB, size=56, color=LILA)
        self.txt_bombillo = ft.Text("--", size=20, weight=ft.FontWeight.BOLD, color=TEXTO, expand=True)
        self.switch_bombillo = ft.Switch(active_color=MORADO, on_change=self.cambiar_bombillo)
        contenido = ft.Row([self.icono_bombillo, self.txt_bombillo, self.switch_bombillo], spacing=16)
        return tarjeta("Bombillo", ft.Icons.LIGHT_MODE, contenido, expand=True)

    def crear_pitido(self):
        self.icono_pitido = ft.Icon(ft.Icons.VOLUME_UP, size=56, color=MENTA)
        self.txt_pitido = ft.Text("--", size=20, weight=ft.FontWeight.BOLD, color=TEXTO, expand=True)
        self.switch_pitido = ft.Switch(active_color=MORADO, on_change=self.cambiar_pitido)
        contenido = ft.Row([self.icono_pitido, self.txt_pitido, self.switch_pitido], spacing=16)
        return tarjeta("Pitido de la alarma", ft.Icons.NOTIFICATIONS_ACTIVE, contenido, expand=True)

    def actualizar(self):
        inv = self.invernadero
        manual = inv.es_manual()

        self.selector_modo.selected = [inv.modo]
        if manual:
            self.txt_ayuda.value = "Tú controlas la compuerta, el bombillo y el pitido."
        else:
            self.txt_ayuda.value = "El invernadero se controla solo. Pasa a Manual para usar los controles."

        for control in [self.slider, self.btn_abrir, self.btn_cerrar, self.switch_bombillo, self.switch_pitido]:
            control.disabled = not manual

        if not self.moviendo_slider:
            self.slider.value = inv.apertura()
            self.txt_apertura.value = f"{inv.apertura()} %"

        self.switch_bombillo.value = inv.bombillo
        self.txt_bombillo.value = "Prendido" if inv.bombillo else "Apagado"
        self.icono_bombillo.color = AMBAR if inv.bombillo else LILA

        self.switch_pitido.value = not inv.silenciado
        self.txt_pitido.value = "Silenciado" if inv.silenciado else "Activado"
        self.icono_pitido.icon = ft.Icons.VOLUME_OFF if inv.silenciado else ft.Icons.VOLUME_UP
        self.icono_pitido.color = CORAL if inv.silenciado else MENTA

    def cambiar_modo(self, evento):
        self.invernadero.cambiar_modo(self.selector_modo.selected[0])
        self.refrescar()

    def empezar_slider(self, evento):
        self.moviendo_slider = True

    def mover_slider(self, evento):
        self.txt_apertura.value = f"{self.slider.value:.0f} %"
        self.txt_apertura.update()

    def soltar_slider(self, evento):
        self.moviendo_slider = False
        self.mover_compuerta(self.slider.value)

    def abrir_compuerta(self, evento):
        self.mover_compuerta(100)

    def cerrar_compuerta(self, evento):
        self.mover_compuerta(0)

    def mover_compuerta(self, apertura):
        self.invernadero.mover_compuerta(apertura)
        self.refrescar()

    def cambiar_bombillo(self, evento):
        self.invernadero.cambiar_bombillo(self.switch_bombillo.value)
        self.refrescar()

    def cambiar_pitido(self, evento):
        self.invernadero.cambiar_silencio(not self.switch_pitido.value)
        self.refrescar()
