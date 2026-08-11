import json
import flet as ft


STORAGE_KEY = "kernoss.notas"


def apuntador_view(page: ft.Page, sesion: dict):
    email = sesion.get("email", "default").replace("@","_").replace(".","_")
    key   = f"kernoss.notas.{email}"

    notas = {}
    nota_actual = {"nombre": None}

    async def cargar():
        raw = await page.shared_preferences.get(key)
        return json.loads(raw) if raw else {}

    async def guardar_todas():
        await page.shared_preferences.set(key, json.dumps(notas))

    lista_ctrl = ft.Column(spacing=4, scroll=ft.ScrollMode.AUTO)
    editor     = ft.TextField(multiline=True, expand=True, min_lines=12,
                               border_radius=12, hint_text="Escribe aquí tu nota...")
    lbl_titulo = ft.Text("Selecciona o crea una nota", size=14,
                          weight=ft.FontWeight.BOLD, color="#888888")
    entry_nueva = ft.TextField(hint_text="Nombre de la nueva nota...",
                                expand=True, border_radius=10)

    def refrescar_lista():
        lista_ctrl.controls.clear()
        for nombre in notas:
            def abrir(e, n=nombre):
                nota_actual["nombre"] = n
                editor.value = notas[n]
                lbl_titulo.value = f"✏️ {n}"
                page.update()
            lista_ctrl.controls.append(ft.ListTile(
                title=ft.Text(nombre, size=13),
                leading=ft.Icon(ft.Icons.NOTE, color="#da755b"),
                on_click=abrir,
            ))
        page.update()

    async def init(e=None):
        nonlocal notas
        notas = await cargar()
        refrescar_lista()

    async def crear_nota(e):
        nombre = entry_nueva.value.strip()
        if not nombre or nombre in notas: return
        notas[nombre] = ""
        entry_nueva.value = ""
        await guardar_todas()
        refrescar_lista()
        nota_actual["nombre"] = nombre
        editor.value = ""
        lbl_titulo.value = f"✏️ {nombre}"
        page.update()

    async def guardar_nota(e):
        if not nota_actual["nombre"]: return
        notas[nota_actual["nombre"]] = editor.value
        await guardar_todas()
        page.snack_bar = ft.SnackBar(ft.Text("✅ Nota guardada"), open=True)
        page.update()

    async def eliminar_nota(e):
        n = nota_actual["nombre"]
        if not n: return
        del notas[n]
        nota_actual["nombre"] = None
        editor.value = ""
        lbl_titulo.value = "Selecciona o crea una nota"
        await guardar_todas()
        refrescar_lista()

    # Cargar al montar
    page.run_task(init)

    return ft.Row([
        # Panel izquierdo: lista
        ft.Container(
            content=ft.Column([
                ft.Text("Mis Notas", size=16, weight=ft.FontWeight.BOLD),
                ft.Row([entry_nueva,
                        ft.IconButton(ft.Icons.ADD, on_click=crear_nota)], spacing=4),
                ft.Divider(),
                lista_ctrl,
            ], spacing=6),
            width=220, bgcolor="#12121a", border_radius=12, padding=12,
        ),
        # Panel derecho: editor
        ft.Container(
            content=ft.Column([
                lbl_titulo,
                editor,
                ft.Row([
                    ft.ElevatedButton("💾 Guardar", on_click=guardar_nota,
                                      style=ft.ButtonStyle(bgcolor="#28a745")),
                    ft.ElevatedButton("🗑️ Eliminar", on_click=eliminar_nota,
                                      style=ft.ButtonStyle(bgcolor="#dc3545")),
                ], spacing=8),
            ], spacing=8, expand=True),
            expand=True, padding=12,
        ),
    ], expand=True, spacing=8)