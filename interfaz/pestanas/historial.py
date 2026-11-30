import time

import flet as ft

from estilo import CORAL, FONDO, LILA_CLARO, MENTA, TEXTO, avisar, boton, tarjeta, texto_suave

FILAS_VISIBLES = 60
TITULOS_MEDICIONES = ["Hora", "Temperatura", "Humedad", "Modo", "Compuerta", "Bombillo", "Alarma", "Fuente"]


class PestanaHistorial:
    def __init__(self, page, invernadero, refrescar):
        self.page = page
        self.invernadero = invernadero
        self.refrescar = refrescar

    def crear(self):
        self.selector_lista = ft.SegmentedButton(
            segments=[
                ft.Segment(value="mediciones", label=ft.Text("Mediciones"), icon=ft.Icon(ft.Icons.SHOW_CHART)),
                ft.Segment(value="eventos", label=ft.Text("Eventos"), icon=ft.Icon(ft.Icons.NOTIFICATIONS)),
            ],
            selected=["mediciones"],
            show_selected_icon=False,
            on_change=self.cambiar_lista,
        )
        self.txt_cantidad = texto_suave(expand=True)
        superior = ft.Row(
            [
                self.selector_lista,
                self.txt_cantidad,
                boton("Descargar CSV", ft.Icons.DOWNLOAD, self.descargar_csv),
                boton("Borrar", ft.Icons.DELETE, self.preguntar_borrar, CORAL),
            ],
            spacing=12,
        )

        self.encabezado = ft.Row()
        self.lista = ft.ListView(expand=True, spacing=4)
        tabla = ft.Column(
            [ft.Container(self.encabezado, bgcolor=LILA_CLARO, border_radius=8, padding=10), self.lista],
            spacing=6,
            expand=True,
        )
        return ft.Column([superior, tarjeta("Historial", ft.Icons.HISTORY, tabla, expand=True)], spacing=16)

    def ver_mediciones(self):
        return self.selector_lista.selected[0] == "mediciones"

    def actualizar(self):
        if self.ver_mediciones():
            self.mostrar_mediciones()
        else:
            self.mostrar_eventos()

    def mostrar_mediciones(self):
        mediciones = self.invernadero.mediciones
        self.txt_cantidad.value = f"{len(mediciones)} mediciones guardadas"
        self.encabezado.controls = self.crear_celdas(TITULOS_MEDICIONES, negrita=True)
        self.lista.controls = [self.fila_medicion(medicion) for medicion in reversed(mediciones[-FILAS_VISIBLES:])]

    def fila_medicion(self, medicion):
        celdas = self.crear_celdas([
            medicion["hora"],
            f"{medicion['temperatura']:.1f} °C",
            f"{medicion['humedad']:.0f} %",
            medicion["modo"],
            f"{medicion['apertura']} %",
            medicion["bombillo"],
            medicion["alarma"],
            medicion["fuente"],
        ])
        celdas[6].color = CORAL if medicion["alarma"] == "Alta" else MENTA
        return self.crear_fila(celdas)

    def mostrar_eventos(self):
        eventos = self.invernadero.eventos
        self.txt_cantidad.value = f"{len(eventos)} eventos guardados"
        self.encabezado.controls = self.crear_celdas(["Fecha", "Hora", "Evento"], negrita=True)
        self.encabezado.controls[2].expand = 4

        self.lista.controls = []
        for evento in reversed(eventos[-FILAS_VISIBLES:]):
            celdas = self.crear_celdas(evento)
            celdas[2].expand = 4
            self.lista.controls.append(self.crear_fila(celdas))

    def crear_celdas(self, textos, negrita=False):
        peso = ft.FontWeight.BOLD if negrita else ft.FontWeight.NORMAL
        return [ft.Text(texto, size=13, color=TEXTO, weight=peso, expand=1) for texto in textos]

    def crear_fila(self, celdas):
        return ft.Container(ft.Row(celdas), bgcolor=FONDO, border_radius=8, padding=8)

    def cambiar_lista(self, evento):
        self.refrescar()

    async def descargar_csv(self, evento):
        nombre = "mediciones" if self.ver_mediciones() else "eventos"
        ruta = await ft.FilePicker().save_file(
            dialog_title="Guardar CSV",
            file_name=f"{nombre}_{time.strftime('%Y-%m-%d_%H-%M')}.csv",
            file_type=ft.FilePickerFileType.CUSTOM,
            allowed_extensions=["csv"],
        )
        if not ruta:
            return
        if not ruta.lower().endswith(".csv"):
            ruta += ".csv"

        try:
            if nombre == "mediciones":
                self.invernadero.guardar_mediciones(ruta)
            else:
                self.invernadero.guardar_eventos(ruta)
        except OSError:
            avisar(self.page, "No se pudo guardar. Cierra el archivo si está abierto en Excel.", CORAL)
            return
        avisar(self.page, f"Archivo guardado en {ruta}", MENTA)

    def preguntar_borrar(self, evento):
        self.dialogo = ft.AlertDialog(
            title=ft.Text("¿Borrar el historial?"),
            content=ft.Text("Se borran las mediciones y los eventos. Los CSV que ya descargaste no se borran."),
            actions=[
                ft.TextButton("Cancelar", on_click=self.cerrar_dialogo),
                ft.TextButton("Borrar", on_click=self.borrar),
            ],
        )
        self.page.show_dialog(self.dialogo)

    def cerrar_dialogo(self, evento):
        self.page.pop_dialog()

    def borrar(self, evento):
        self.page.pop_dialog()
        self.invernadero.borrar_historial()
        self.refrescar()
