# main.py
#
# Punto de arranque, ahora con la animación de bienvenida al iniciar sesión.
#
# Concepto nuevo: ft.Stack. Column apila de arriba a abajo, Row en fila —
# Stack superpone controles unos ENCIMA de otros, como capas de Photoshop.
# Lo usamos para que el banner de "Bienvenido" flote sobre el contenido
# normal de la app sin empujarlo ni ocupar su propio espacio en el layout.

import asyncio
import flet as ft

from views.login_view import login_view


def main(page: ft.Page):
    page.title = "KernosAI"
    page.theme_mode = ft.ThemeMode.DARK
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.scroll = ft.ScrollMode.AUTO
    page.padding = 0

    ancho = page.width or 400
    alto = page.height or 800
    ancho_inicial_banner = 220

    # ── La capa de abajo: aquí vive lo que se ve normalmente (login, luego dashboard) ──
    contenido = ft.Column(horizontal_alignment=ft.CrossAxisAlignment.CENTER, expand=True)

    # ── La capa de arriba: el banner de bienvenida. Empieza invisible y
    # fuera de la pantalla, por debajo del borde inferior (top=alto). ──
    banner = ft.Container(
        content=ft.Text(
            "", size=24, weight=ft.FontWeight.BOLD, color="white", text_align=ft.TextAlign.CENTER
        ),
        alignment=ft.Alignment(0, 0),  # centro: x=0, y=0. Evito ft.Alignment.CENTER
                                        # porque el nombre de esa constante ha
                                        # cambiado varias veces entre versiones
                                        # de Flet 1.0 — esto es más a prueba de balas.
        bgcolor="#1f6aa5",
        padding=20,
        border_radius=12,
        opacity=0,
        width=ancho_inicial_banner,
        left=(ancho - ancho_inicial_banner) / 2,
        top=alto,
        # Estas tres líneas son las que convierten un cambio "de golpe" en
        # un movimiento fluido: cada vez que cambies top/left/width/opacity
        # más abajo en el código, Flet no salta directo al valor nuevo,
        # lo anima durante 700ms con esta curva.
        animate_position=ft.Animation(700, ft.AnimationCurve.EASE_OUT),
        animate_opacity=ft.Animation(700, ft.AnimationCurve.EASE_OUT),
        animate=ft.Animation(700, ft.AnimationCurve.EASE_OUT),
    )

    page.add(ft.Stack([contenido, banner], expand=True))

    async def mostrar_bienvenida(nombre: str):
        banner.content.value = f"Bienvenido, {nombre}"
        page.update()  # pinta el texto nuevo mientras el banner sigue invisible

        await asyncio.sleep(0.05)  # deja que Flet registre la posición de salida

        # Fase 1 — sube desde abajo y se ensancha hasta ocupar toda la pantalla
        banner.top = alto * 0.4
        banner.left = 0
        banner.width = ancho
        banner.opacity = 1
        page.update()

        await asyncio.sleep(2)  # se queda visible 2 segundos, ajusta a tu gusto

        # Fase 2 — se desvanece bajando de nuevo (mismo camino, al revés)
        banner.top = alto
        banner.opacity = 0
        page.update()

        await asyncio.sleep(0.8)  # espera a que termine la animación de salida

        # deja el banner "recogido" (estrecho y oculto) listo para la próxima vez
        banner.width = ancho_inicial_banner
        banner.left = (ancho - ancho_inicial_banner) / 2

    async def mostrar_dashboard(sesion):
        await mostrar_bienvenida(sesion["nombre"])
        contenido.controls = [
            ft.Text(f"Bienvenido, {sesion['nombre']} ({sesion['rol']})", size=20)
            # Aquí, cuando migremos DashboardEstudios, irá:
            # dashboard_view(page, sesion)
        ]
        page.update()

    contenido.controls = [login_view(page, on_login_exitoso=mostrar_dashboard)]
    page.update()


ft.run(main)