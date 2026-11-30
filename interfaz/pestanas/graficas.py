import flet as ft
import flet_charts as fc

from estilo import AMBAR, CORAL, FONDO, LILA, LILA_CLARO, MORADO, TEXTO, tarjeta, texto_suave

SEGUNDOS_POR_MEDICION = 2
MAX_PUNTOS = 150
ETIQUETAS_HORA = 5


class PestanaGraficas:
    def __init__(self, invernadero, refrescar):
        self.invernadero = invernadero
        self.refrescar = refrescar

    def crear(self):
        self.selector_tiempo = ft.SegmentedButton(
            segments=[
                ft.Segment(value="1", label=ft.Text("1 min")),
                ft.Segment(value="5", label=ft.Text("5 min")),
                ft.Segment(value="30", label=ft.Text("30 min")),
                ft.Segment(value="0", label=ft.Text("Todo")),
            ],
            selected=["5"],
            show_selected_icon=False,
            on_change=self.cambiar_tiempo,
        )
        self.txt_resumen_temp = self.crear_resumen()
        self.txt_resumen_hum = self.crear_resumen()
        superior = ft.Row(
            [
                self.selector_tiempo,
                self.crear_leyenda("Umbral de alarma", CORAL),
                self.crear_leyenda("Umbral del bombillo", AMBAR),
            ],
            spacing=20,
        )

        self.grafica_temp = self.crear_grafica(minimo=10, maximo=50, paso=10)
        self.grafica_hum = self.crear_grafica(minimo=0, maximo=100, paso=25)
        return ft.Column(
            [
                superior,
                self.crear_tarjeta("Temperatura (°C)", ft.Icons.THERMOSTAT, self.txt_resumen_temp, self.grafica_temp),
                self.crear_tarjeta("Humedad (%)", ft.Icons.WATER_DROP, self.txt_resumen_hum, self.grafica_hum),
            ],
            spacing=12,
        )

    def crear_resumen(self):
        return ft.Text("--", size=13, color=TEXTO)

    def crear_leyenda(self, texto, color):
        linea = ft.Container(width=22, height=3, bgcolor=color, border_radius=2)
        return ft.Row([linea, texto_suave(texto)], spacing=8)

    def crear_tarjeta(self, nombre, icono, resumen, grafica):
        marco = ft.Container(grafica, padding=ft.Padding.only(right=24), expand=True)
        contenido = ft.Column([resumen, marco], spacing=8, expand=True)
        return tarjeta(nombre, icono, contenido, expand=True)

    def crear_grafica(self, minimo, maximo, paso):
        return fc.LineChart(
            min_y=minimo,
            max_y=maximo,
            expand=True,
            bgcolor=FONDO,
            left_axis=fc.ChartAxis(label_size=36, label_spacing=paso),
            horizontal_grid_lines=fc.ChartGridLines(color=LILA_CLARO, width=1, interval=paso),
        )

    def crear_linea(self, valores, color, color_fondo=None):
        puntos = [fc.LineChartDataPoint(i, round(valor, 1)) for i, valor in enumerate(valores)]
        return fc.LineChartData(
            points=puntos,
            color=color,
            stroke_width=3,
            rounded_stroke_cap=True,
            below_line_bgcolor=color_fondo,
        )

    def crear_linea_umbral(self, valor, cantidad, color):
        puntos = [
            fc.LineChartDataPoint(0, valor, show_tooltip=False),
            fc.LineChartDataPoint(cantidad - 1, valor, show_tooltip=False),
        ]
        return fc.LineChartData(points=puntos, color=color, stroke_width=2, dash_pattern=[6, 4])

    def elegir_mediciones(self):
        mediciones = self.invernadero.mediciones
        minutos = int(self.selector_tiempo.selected[0])
        if minutos > 0:
            mediciones = mediciones[-minutos * 60 // SEGUNDOS_POR_MEDICION:]

        salto = len(mediciones) // MAX_PUNTOS + 1
        return mediciones[::-salto][::-1]

    def actualizar(self):
        mediciones = self.elegir_mediciones()
        if len(mediciones) < 2:
            return

        inv = self.invernadero
        cantidad = len(mediciones)
        temperaturas = [medicion["temperatura"] for medicion in mediciones]
        humedades = [medicion["humedad"] for medicion in mediciones]

        self.grafica_temp.data_series = [
            self.crear_linea(temperaturas, MORADO, "#226D3BD1"),
            self.crear_linea_umbral(inv.umbral_temp, cantidad, CORAL),
            self.crear_linea_umbral(inv.umbral_bombillo, cantidad, AMBAR),
        ]
        self.grafica_hum.data_series = [self.crear_linea(humedades, LILA, "#33B79CF0")]

        self.grafica_temp.bottom_axis = self.crear_eje_horas(mediciones)
        self.grafica_hum.bottom_axis = self.crear_eje_horas(mediciones)
        self.txt_resumen_temp.value = self.texto_resumen(temperaturas, "°C")
        self.txt_resumen_hum.value = self.texto_resumen(humedades, "%")

    def crear_eje_horas(self, mediciones):
        ultimo = len(mediciones) - 1
        posiciones = {round(ultimo * i / (ETIQUETAS_HORA - 1)) for i in range(ETIQUETAS_HORA)}
        etiquetas = [self.crear_etiqueta(i, mediciones[i]["hora"]) for i in sorted(posiciones)]
        return fc.ChartAxis(labels=etiquetas, label_size=30, label_spacing=1)

    def crear_etiqueta(self, posicion, hora):
        texto = ft.Container(texto_suave(hora, 11), padding=ft.Padding.only(top=10))
        return fc.ChartAxisLabel(value=posicion, label=texto)

    def texto_resumen(self, valores, unidad):
        promedio = sum(valores) / len(valores)
        return (
            f"Mínima: {min(valores):.1f} {unidad}     "
            f"Promedio: {promedio:.1f} {unidad}     "
            f"Máxima: {max(valores):.1f} {unidad}"
        )

    def cambiar_tiempo(self, evento):
        self.refrescar()
