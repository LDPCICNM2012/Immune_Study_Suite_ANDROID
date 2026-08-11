import flet as ft
from services import storage

from views.calculador_view  import calculador_view
from views.apuntador_view   import apuntador_view
from views.resumidor_view   import resumidor_view
from views.examen_view      import examen_view
from views.ayudador_view    import ayudador_view
from views.calendario_view  import calendario_view
from views.mindmap_view     import mindmap_view
from views.creador_view     import creador_view
from views.corrector_view   import corrector_view


def dashboard_view(page: ft.Page, sesion: dict, on_logout):
    nombre = sesion.get("nombre", "Usuario")
    rol    = sesion.get("rol", "Alumno")
    email  = sesion.get("email", "")

    # ── Panel de contenido principal (se reemplaza al seleccionar módulo) ──
    contenido = ft.Column(expand=True, scroll=ft.ScrollMode.AUTO)

    def mostrar_bienvenida():
        contenido.controls = [
            ft.Container(height=60),
            ft.Icon(ft.Icons.SCHOOL, size=64, color="#1f6aa5"),
            ft.Text("¡Bienvenido!", size=28, weight=ft.FontWeight.BOLD,
                    text_align=ft.TextAlign.CENTER),
            ft.Text(f"Hola, {nombre}. Selecciona un módulo del menú.",
                    size=14, color="#888888", text_align=ft.TextAlign.CENTER),
        ]
        page.update()

    def abrir(modulo_fn):
        contenido.controls = [modulo_fn(page, sesion)]
        page.update()

    # ── Botón de módulo ──
    def btn(icono, texto, fn, color="#1f3a5f"):
        return ft.ElevatedButton(
            content=ft.Row([ft.Icon(icono, color="white", size=18),
                            ft.Text(texto, color="white", size=13)], spacing=8),
            style=ft.ButtonStyle(bgcolor=color, shape=ft.RoundedRectangleBorder(radius=10)),
            on_click=lambda e: abrir(fn),
            expand=True, height=46,
        )

    # ── Botones alumno ──
    modulos_alumno = ft.Column([
        ft.Text("MÓDULOS ALUMNO", size=10, weight=ft.FontWeight.BOLD, color="#888888"),
        btn(ft.Icons.BAR_CHART,     "Calculador de Medias",  calculador_view),
        btn(ft.Icons.EDIT_NOTE,     "Apuntador de Notas",    apuntador_view),
        btn(ft.Icons.SUMMARIZE,     "Resumidor de Textos",   resumidor_view),
        btn(ft.Icons.QUIZ,          "Generador de Exámenes", examen_view),
        btn(ft.Icons.SMART_TOY,     "Ayudante de Problemas", ayudador_view),
        btn(ft.Icons.CALENDAR_MONTH,"Agenda de Estudios",    calendario_view),
        btn(ft.Icons.ACCOUNT_TREE,  "Mapa Mental IA",        mindmap_view),
    ], spacing=6)

    # ── Botones extra para profesor ──
    modulos_profesor = ft.Column([
        ft.Divider(color="#2a2a3a"),
        ft.Text("MÓDULOS PROFESOR", size=10, weight=ft.FontWeight.BOLD, color="#9c6fe0"),
        btn(ft.Icons.CREATE,        "Creador de Ejercicios", creador_view,  "#4a1a7a"),
        btn(ft.Icons.GRADING,       "Corrector de Exámenes", corrector_view, "#4a1a7a"),
    ], spacing=6, visible=(rol == "Profesor"))

    # ── Cabecera usuario ──
    icono_rol = ft.Icons.SCHOOL if rol == "Alumno" else ft.Icons.PERSON
    badge_color = "#1565c0" if rol == "Alumno" else "#6a1b9a"
    cabecera = ft.Container(
        content=ft.Column([
            ft.Row([ft.Icon(icono_rol, color="white", size=18),
                    ft.Text(nombre, weight=ft.FontWeight.BOLD, size=13, color="white")]),
            ft.Text(email, size=10, color="#888888"),
            ft.Container(
                content=ft.Text(f"  {rol}  ", size=10, weight=ft.FontWeight.BOLD, color="white"),
                bgcolor=badge_color, border_radius=8, padding=ft.Padding(6,2,6,2)
            ),
        ], spacing=3),
        bgcolor="#1a1a2e", border_radius=10, padding=12,
    )

    async def _logout(e):
        await storage.cerrar_sesion(page)
        await on_logout()

    # ── NavigationDrawer (menú lateral) ──
    drawer = ft.NavigationDrawer(
        controls=[
            ft.Container(
                content=ft.Column([
                    ft.Container(height=10),
                    ft.Text("Kernosss AI", size=22, weight=ft.FontWeight.BOLD, color="#1f6aa5"),
                    ft.Text("2026 Edition", size=11, color="#555555"),
                    ft.Container(height=8),
                    cabecera,
                    ft.Text("🟢 Servidores IA Conectados", size=11,
                            color="#2ecc71", italic=True),
                    ft.Divider(color="#2a2a3a"),
                    modulos_alumno,
                    modulos_profesor,
                    ft.Container(expand=True),
                    ft.OutlinedButton(
                        "🚪 Cerrar Sesión",
                        on_click=_logout,
                        style=ft.ButtonStyle(color="#aaaaaa"),
                    ),
                    ft.Container(height=20),
                ], spacing=8, scroll=ft.ScrollMode.AUTO),
                padding=16,
            )
        ],
    )
    page.drawer = drawer

    def abrir_menu(e):
        page.drawer.open = True
        page.update()

    mostrar_bienvenida()

    return ft.Column([
        ft.AppBar(
            title=ft.Text("KernosssAI", weight=ft.FontWeight.BOLD),
            bgcolor="#0f0f1a",
            leading=ft.IconButton(ft.Icons.MENU, on_click=abrir_menu),
        ),
        ft.Container(content=contenido, expand=True, padding=12),
    ], expand=True)