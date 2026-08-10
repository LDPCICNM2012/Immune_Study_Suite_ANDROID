import flet as ft


def calculador_view(page: ft.Page, sesion: dict):
    filas = []
    col_filas = ft.Column(spacing=6)
    lbl_resultado = ft.Text("", size=22, weight=ft.FontWeight.BOLD, color="#da755b")

    def nueva_fila(e=None):
        nombre = ft.TextField(hint_text="Asignatura", expand=2, border_radius=8)
        nota   = ft.TextField(hint_text="Nota (0-10)", expand=1, border_radius=8,
                              keyboard_type=ft.KeyboardType.NUMBER)
        peso   = ft.TextField(hint_text="Peso (%)", expand=1, border_radius=8,
                              keyboard_type=ft.KeyboardType.NUMBER)

        def eliminar(e):
            filas.remove(fila_ref)
            col_filas.controls.remove(fila_ctrl)
            page.update()

        fila_ref  = (nombre, nota, peso)
        fila_ctrl = ft.Row([nombre, nota, peso,
                            ft.IconButton(ft.Icons.DELETE, on_click=eliminar,
                                         icon_color="#dc3545")], spacing=6)
        filas.append(fila_ref)
        col_filas.controls.append(fila_ctrl)
        page.update()

    def calcular(e):
        try:
            total_peso = 0.0
            total_nota = 0.0
            for nombre, nota, peso in filas:
                n = float(nota.value or 0)
                p = float(peso.value or 0)
                total_nota += n * p
                total_peso += p
            if total_peso == 0:
                lbl_resultado.value = "⚠️ Añade asignaturas primero"
            else:
                media = total_nota / total_peso
                color = "#2ecc71" if media >= 5 else "#e74c3c"
                lbl_resultado.value = f"Media ponderada: {media:.2f} / 10"
                lbl_resultado.color = color
        except ValueError:
            lbl_resultado.value = "⚠️ Introduce valores numéricos válidos"
        page.update()

    # Añadir 3 filas iniciales
    for _ in range(3):
        nueva_fila()

    return ft.Column([
        ft.Text("📊 Calculador de Medias", size=18, weight=ft.FontWeight.BOLD),
        ft.Text("Introduce tus asignaturas, notas y peso porcentual:",
                size=13, color="#888888"),
        ft.Divider(),
        ft.Row([
            ft.Text("Asignatura", expand=2, size=12, weight=ft.FontWeight.BOLD),
            ft.Text("Nota",       expand=1, size=12, weight=ft.FontWeight.BOLD),
            ft.Text("Peso %",     expand=1, size=12, weight=ft.FontWeight.BOLD),
            ft.Container(width=48),
        ]),
        col_filas,
        ft.Row([
            ft.ElevatedButton("＋ Añadir asignatura", on_click=nueva_fila,
                              style=ft.ButtonStyle(bgcolor="#1f3a5f")),
            ft.ElevatedButton("Calcular Media", on_click=calcular,
                              style=ft.ButtonStyle(bgcolor="#da755b")),
        ], spacing=8),
        lbl_resultado,
    ], expand=True, spacing=10, scroll=ft.ScrollMode.AUTO)