import flet as ft

MORADO_OSCURO = "#3B1A6E"
MORADO = "#6D3BD1"
LILA = "#B79CF0"
LILA_CLARO = "#E9E0FB"
FONDO = "#F5F1FD"
BLANCO = "#FFFFFF"
TEXTO = "#2A1745"
TEXTO_SUAVE = "#766A8C"
MENTA = "#1E9E74"
CORAL = "#D93A60"
AMBAR = "#FFB81C"


def titulo(texto, icono):
    return ft.Row(
        [ft.Icon(icono, color=MORADO, size=20), ft.Text(texto, size=15, weight=ft.FontWeight.BOLD, color=TEXTO)],
        spacing=8,
    )


def tarjeta(texto, icono, contenido, expand=None, alto=None):
    return ft.Container(
        content=ft.Column([titulo(texto, icono), contenido], spacing=12),
        bgcolor=BLANCO,
        border_radius=18,
        padding=18,
        expand=expand,
        height=alto,
        shadow=ft.BoxShadow(blur_radius=16, color="#1F3B1A6E", offset=ft.Offset(0, 4)),
    )


def boton(texto, icono, funcion, color=MORADO):
    return ft.Button(texto, icon=icono, bgcolor=color, color=BLANCO, on_click=funcion)


def texto_suave(texto="", tamano=13, expand=None):
    return ft.Text(texto, size=tamano, color=TEXTO_SUAVE, expand=expand)


def avisar(page, texto, color=MORADO):
    page.show_dialog(ft.SnackBar(ft.Text(texto, color=BLANCO), bgcolor=color, duration=3000))
