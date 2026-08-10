import threading
import flet as ft
from services.ai_client import llamar_groq_stream, llamar_gemini_stream


def creador_view(page: ft.Page, sesion: dict):
    modelo_actual = {"v": "groq"}
    ejercicio_actual = {"texto": ""}

    lbl_limite = ft.Text("Groq (Básico)  •  ~1.000 msgs/día", size=10, color="#555", italic=True)

    def set_modelo(v):
        modelo_actual["v"] = v
        lbl_limite.value = ("Groq (Básico)  •  ~1.000 msgs/día" if v == "groq"
                            else "Gemini (Avanzado)  •  15 msgs/minuto")
        btn_groq.style = ft.ButtonStyle(bgcolor="#1565c0" if v=="groq" else "#333")
        btn_gem.style  = ft.ButtonStyle(bgcolor="#7b1fa2" if v=="gemini" else "#333")
        page.update()

    btn_groq = ft.ElevatedButton("🔵 Groq", style=ft.ButtonStyle(bgcolor="#1565c0"),
                                  on_click=lambda e: set_modelo("groq"))
    btn_gem  = ft.ElevatedButton("🟣 Gemini", style=ft.ButtonStyle(bgcolor="#333"),
                                  on_click=lambda e: set_modelo("gemini"))

    txt_tema  = ft.TextField(label="Tema del ejercicio", multiline=True, min_lines=3, border_radius=12)
    dd_tipo   = ft.Dropdown(label="Tipo", border_radius=10, options=[
        ft.DropdownOption(key=t, text=t) for t in
        ["Opción múltiple","Verdadero/Falso","Preguntas abiertas","Completar huecos","Mixto"]
    ], value="Mixto")
    dd_nivel  = ft.Dropdown(label="Nivel", border_radius=10, options=[
        ft.DropdownOption(key=n, text=n) for n in ["Básico","Intermedio","Avanzado","Universitario"]
    ], value="Intermedio")
    entry_num = ft.TextField(label="Nº preguntas", value="10", width=120,
                              keyboard_type=ft.KeyboardType.NUMBER, border_radius=10)
    output    = ft.TextField(multiline=True, min_lines=12, read_only=True,
                              border_radius=12, bgcolor="#1a1a2e", expand=True)
    entry_ajuste = ft.TextField(hint_text="Ajuste manual: 'añade 2 preguntas más difíciles'...",
                                 expand=True, border_radius=10)
    lbl_estado   = ft.Text("", size=12, color="#2ecc71")

    system = ("Eres un experto pedagogo. Crea ejercicios bien estructurados con título, "
              "instrucciones, ejercicios numerados y al final '---' seguido de SOLUCIONES.")

    def _stream(user_msg):
        output.value = ""
        lbl_estado.value = "⏳ Generando..."
        page.update()
        def hilo():
            resultado = ""
            try:
                fn = llamar_groq_stream if modelo_actual["v"]=="groq" else llamar_gemini_stream
                for chunk in fn(system, [{"role":"user","content":user_msg}]):
                    resultado += chunk
                    output.value = resultado
                    page.update()
                ejercicio_actual["texto"] = resultado
                lbl_estado.value = "✅ Ejercicio generado"
            except Exception as ex:
                lbl_estado.value = f"❌ {ex}"
            page.update()
        threading.Thread(target=hilo, daemon=True).start()

    def generar(e):
        tema = txt_tema.value.strip()
        if not tema: return
        msg = (f"Crea un ejercicio sobre: {tema}\n"
               f"Tipo: {dd_tipo.value}\nNivel: {dd_nivel.value}\n"
               f"Número de preguntas: {entry_num.value}")
        _stream(msg)

    def ajustar(e):
        instruccion = entry_ajuste.value.strip()
        if not instruccion or not ejercicio_actual["texto"]: return
        entry_ajuste.value = ""
        msg = (f"Modifica el ejercicio con esta instrucción: {instruccion}\n"
               f"Ejercicio actual:\n{ejercicio_actual['texto']}")
        _stream(msg)

    return ft.Column([
        ft.Text("✏️ Creador de Ejercicios", size=18, weight=ft.FontWeight.BOLD),
        ft.Row([btn_groq, btn_gem], spacing=8),
        lbl_limite,
        txt_tema,
        ft.Row([dd_tipo, dd_nivel, entry_num], spacing=8),
        ft.Row([
            ft.ElevatedButton("⚡ Generar", on_click=generar,
                              style=ft.ButtonStyle(bgcolor="#6a1b9a")),
            ft.ElevatedButton("🔄 Regenerar", on_click=generar,
                              style=ft.ButtonStyle(bgcolor="#1a237e")),
        ], spacing=8),
        lbl_estado,
        output,
        ft.Row([entry_ajuste,
                ft.ElevatedButton("Ajustar", on_click=ajustar,
                                  style=ft.ButtonStyle(bgcolor="#da755b"))], spacing=8),
    ], expand=True, spacing=10, scroll=ft.ScrollMode.AUTO)