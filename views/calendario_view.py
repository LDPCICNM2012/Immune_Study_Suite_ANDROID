import json
import calendar
from datetime import datetime
import flet as ft


def calendario_view(page: ft.Page, sesion: dict):
    email = sesion.get("email","default").replace("@","_").replace(".","_")
    key   = f"kernoss.agenda.{email}"

    eventos = {}
    hoy     = datetime.now()
    estado  = {"año": hoy.year, "mes": hoy.month, "dia": hoy.day}
    MESES   = ["","Enero","Febrero","Marzo","Abril","Mayo","Junio",
                "Julio","Agosto","Septiembre","Octubre","Noviembre","Diciembre"]

    grid_dias  = ft.GridView(runs_count=7, max_extent=52, spacing=4, expand=False)
    lbl_mes    = ft.Text("", size=16, weight=ft.FontWeight.BOLD)
    txt_tareas = ft.TextField(multiline=True, min_lines=6, border_radius=12,
                               hint_text="Tareas del día seleccionado...")
    lbl_fecha  = ft.Text("", size=13, color="#888888")

    async def cargar():
        raw = await page.shared_preferences.get(key)
        return json.loads(raw) if raw else {}

    async def guardar():
        await page.shared_preferences.set(key, json.dumps(eventos))

    def clave():
        return f"{estado['año']}-{estado['mes']:02d}-{estado['dia']:02d}"

    def dibujar_calendario():
        grid_dias.controls.clear()
        for d in ["L","M","X","J","V","S","D"]:
            grid_dias.controls.append(
                ft.Container(content=ft.Text(d, size=11, text_align=ft.TextAlign.CENTER,
                                             color="#888888"), alignment=ft.Alignment(0,0))
            )
        primer_dia, dias_en_mes = calendar.monthrange(estado["año"], estado["mes"])
        for _ in range(primer_dia):
            grid_dias.controls.append(ft.Container())
        for dia in range(1, dias_en_mes + 1):
            f   = f"{estado['año']}-{estado['mes']:02d}-{dia:02d}"
            sel = (dia == estado["dia"])
            tiene = f in eventos and eventos[f].strip()
            color = "#1565c0" if sel else ("#1e4620" if tiene else "#1a1a2e")
            def click(e, d=dia):
                estado["dia"] = d
                txt_tareas.value = eventos.get(clave(), "")
                lbl_fecha.value  = f"{d} de {MESES[estado['mes']]} de {estado['año']}"
                dibujar_calendario()
                page.update()
            grid_dias.controls.append(ft.Container(
                content=ft.Text(str(dia), size=12, text_align=ft.TextAlign.CENTER,
                                weight=ft.FontWeight.BOLD if sel else ft.FontWeight.NORMAL),
                bgcolor=color, border_radius=8, alignment=ft.Alignment(0,0),
                on_click=click,
            ))
        lbl_mes.value = f"{MESES[estado['mes']]} {estado['año']}"
        page.update()

    def mes_anterior(e):
        if estado["mes"] == 1: estado["mes"]=12; estado["año"]-=1
        else: estado["mes"]-=1
        dibujar_calendario()

    def mes_siguiente(e):
        if estado["mes"] == 12: estado["mes"]=1; estado["año"]+=1
        else: estado["mes"]+=1
        dibujar_calendario()

    async def guardar_dia(e):
        contenido = txt_tareas.value.strip()
        if contenido: eventos[clave()] = contenido
        elif clave() in eventos: del eventos[clave()]
        await guardar()
        dibujar_calendario()
        page.snack_bar = ft.SnackBar(ft.Text("✅ Agenda guardada"), open=True)
        page.update()

    async def init(e=None):
        nonlocal eventos
        eventos = await cargar()
        txt_tareas.value = eventos.get(clave(), "")
        lbl_fecha.value  = f"{estado['dia']} de {MESES[estado['mes']]} de {estado['año']}"
        dibujar_calendario()

    page.run_task(init)

    return ft.Column([
        ft.Text("📅 Agenda de Estudios", size=18, weight=ft.FontWeight.BOLD),
        ft.Row([ft.IconButton(ft.Icons.CHEVRON_LEFT, on_click=mes_anterior),
                lbl_mes,
                ft.IconButton(ft.Icons.CHEVRON_RIGHT, on_click=mes_siguiente)],
               alignment=ft.MainAxisAlignment.CENTER),
        grid_dias,
        ft.Divider(),
        lbl_fecha,
        txt_tareas,
        ft.ElevatedButton("💾 Guardar Tareas", on_click=guardar_dia,
                          style=ft.ButtonStyle(bgcolor="#28a745")),
    ], expand=True, spacing=10, scroll=ft.ScrollMode.AUTO)