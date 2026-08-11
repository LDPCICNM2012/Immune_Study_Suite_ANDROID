import re
import flet as ft
from services import storage


def login_view(page: ft.Page, on_login_exitoso):
    entry_login_email = ft.TextField(label="Correo electrónico", hint_text="tu@correo.com")
    entry_login_pass  = ft.TextField(label="Contraseña", hint_text="••••••••",
                                     password=True, can_reveal_password=True)
    lbl_login_error   = ft.Text("", color="red", size=11)

    entry_reg_nombre = ft.TextField(label="Nombre completo", hint_text="Tu nombre")
    entry_reg_email  = ft.TextField(label="Correo electrónico", hint_text="tu@correo.com")
    entry_reg_pass   = ft.TextField(label="Contraseña", hint_text="Mínimo 6 caracteres",
                                    password=True, can_reveal_password=True)
    combo_rol        = ft.Dropdown(
        label="Rol",
        options=[ft.DropdownOption(key="Alumno", text="Alumno"),
                 ft.DropdownOption(key="Profesor", text="Profesor")],
        value="Alumno",
    )
    lbl_reg_error = ft.Text("", color="red", size=11)

    async def _login(e):
        email    = entry_login_email.value.strip().lower()
        password = entry_login_pass.value or ""
        if not email or not password:
            lbl_login_error.value = "Completa todos los campos."
            page.update(); return
        usuarios = await storage.cargar_usuarios(page)
        if email not in usuarios:
            lbl_login_error.value = "Correo no registrado."
            page.update(); return
        if usuarios[email]["password"] != storage.hash_password(password):
            lbl_login_error.value = "Contraseña incorrecta."
            page.update(); return
        sesion = {"email": email, "nombre": usuarios[email]["nombre"],
                  "rol": usuarios[email]["rol"]}
        await storage.guardar_sesion(page, sesion)
        lbl_login_error.value = ""
        await on_login_exitoso(sesion)

    async def _registrar(e):
        nombre   = entry_reg_nombre.value.strip()
        email    = entry_reg_email.value.strip().lower()
        password = entry_reg_pass.value or ""
        rol      = combo_rol.value
        if not nombre or not email or not password:
            lbl_reg_error.value = "Completa todos los campos."
            page.update(); return
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            lbl_reg_error.value = "Correo inválido."
            page.update(); return
        if len(password) < 6:
            lbl_reg_error.value = "La contraseña debe tener al menos 6 caracteres."
            page.update(); return
        usuarios = await storage.cargar_usuarios(page)
        if email in usuarios:
            lbl_reg_error.value = "Este correo ya está registrado."
            page.update(); return
        usuarios[email] = {"nombre": nombre,
                           "password": storage.hash_password(password), "rol": rol}
        await storage.guardar_usuarios(page, usuarios)
        sesion = {"email": email, "nombre": nombre, "rol": rol}
        await storage.guardar_sesion(page, sesion)
        lbl_reg_error.value = ""
        await on_login_exitoso(sesion)

    entry_login_pass.on_submit = _login

    tabs = ft.Container(
        height=420,
        content=ft.Tabs(
            selected_index=0, length=2,
            content=ft.Column(expand=True, controls=[
                ft.TabBar(tabs=[ft.Tab(label="Iniciar Sesión"), ft.Tab(label="Registrarse")]),
                ft.TabBarView(expand=True, controls=[
                    ft.Container(padding=15, content=ft.Column([
                        entry_login_email, entry_login_pass,
                        ft.Button("Iniciar Sesión", on_click=_login, width=400),
                        lbl_login_error,
                    ], spacing=10, scroll=ft.ScrollMode.AUTO)),
                    ft.Container(padding=15, content=ft.Column([
                        entry_reg_nombre, entry_reg_email, entry_reg_pass, combo_rol,
                        ft.Button("Crear Cuenta", on_click=_registrar, width=400),
                        lbl_reg_error,
                    ], spacing=10, scroll=ft.ScrollMode.AUTO)),
                ]),
            ]),
        ),
    )

    return ft.Column([
        ft.Container(height=50),
        ft.Text("Kernoss\nAI", size=36, weight=ft.FontWeight.BOLD,
                color="#1f6aa5", text_align=ft.TextAlign.CENTER),
        ft.Text("2026 Edition", size=14, color="#888888"),
        ft.Container(height=20),
        ft.Container(content=tabs, bgcolor="#1a1a2e", border_radius=16, padding=10, width=450),
        ft.Container(height=15),
        ft.Text("Tus datos se guardan localmente en tu dispositivo.", size=10, color="#555555"),
    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=5)