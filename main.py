import asyncio
import flet as ft

from views.login_view     import login_view
from views.dashboard_view import dashboard_view
from services             import storage


def main(page: ft.Page):
    page.title      = "KernosssAI"
    page.theme_mode = ft.ThemeMode.DARK
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.scroll  = ft.ScrollMode.AUTO
    page.padding = 0
    page.bgcolor = "#0a0a0f"

    ancho = page.width or 400
    alto  = page.height or 800

    contenido = ft.Column(horizontal_alignment=ft.CrossAxisAlignment.CENTER, expand=True)

    # ── Banner animado de bienvenida ──
    ancho_banner = 240
    banner = ft.Container(
        content=ft.Text("", size=22, weight=ft.FontWeight.BOLD,
                        color="white", text_align=ft.TextAlign.CENTER),
        alignment=ft.Alignment(0, 0),
        bgcolor="#1f6aa5", padding=20, border_radius=14,
        opacity=0, width=ancho_banner,
        left=(ancho - ancho_banner) / 2, top=alto,
        animate_position=ft.Animation(700, ft.AnimationCurve.EASE_OUT),
        animate_opacity=ft.Animation(700, ft.AnimationCurve.EASE_OUT),
        animate=ft.Animation(700, ft.AnimationCurve.EASE_OUT),
    )

    page.add(ft.Stack([contenido, banner], expand=True))

    async def mostrar_bienvenida(nombre: str):
        banner.content.value = f"¡Bienvenido, {nombre}! 👋"
        page.update()
        await asyncio.sleep(0.05)
        banner.top = alto * 0.4
        banner.left = 0
        banner.width = ancho
        banner.opacity = 1
        page.update()
        await asyncio.sleep(2)
        banner.top = alto
        banner.opacity = 0
        page.update()
        await asyncio.sleep(0.8)
        banner.width = ancho_banner
        banner.left = (ancho - ancho_banner) / 2

    async def ir_a_dashboard(sesion):
        await mostrar_bienvenida(sesion["nombre"])
        contenido.controls = [dashboard_view(page, sesion, on_logout=ir_a_login)]
        page.update()

    async def ir_a_login():
        contenido.controls = [login_view(page, on_login_exitoso=ir_a_dashboard)]
        page.update()

    # ── Comprobar sesión guardada al arrancar ──
    async def arrancar():
        sesion = await storage.cargar_sesion(page)
        if sesion:
            await ir_a_dashboard(sesion)
        else:
            await ir_a_login()

    page.run_task(arrancar)


ft.run(main)