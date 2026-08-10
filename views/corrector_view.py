import threading
import flet as ft
from services.ai_client import llamar_groq_stream


def corrector_view(page: ft.Page, sesion: dict):
    instrucciones = (
        "Eres un corrector académico experto. Se te proporciona el texto de un examen "
        "con preguntas y respuestas del alumno. Evalúa cada respuesta, indica si es correcta "
        "o incorrecta, y da una nota final sobre 10 con justificación."
    )

    txt_examen   = ft.TextField(label="Pega aquí el examen con las respuestas del alumno",
                                 multiline=True, min_lines=8, border_radius=12, expand=True)
    txt_criterios = ft.TextField(label="Criterios adicionales (opcional)",
                                  hint_text="Ej: penalizar respuestas en blanco, rúbrica...",
                                  multiline=True, min_lines=2, border_radius=12)
    output       = ft.TextField(multiline=True, min_lines=10, read_only=True,
                                 border_radius=12, bgcolor="#1a1a2e", expand=True,
                                 label="Corrección generada por IA")
    lbl_estado   = ft.Text("", size=12, color="#2ecc71")

    def corregir(e):
        texto = txt_examen.value.strip()
        if not texto: return
        criterios = txt_criterios.value.strip()
        output.value = ""
        lbl_estado.value = "⏳ Corrigiendo examen..."
        page.update()

        prompt = f"Corrige este examen:\n\n{texto}"
        if criterios:
            prompt += f"\n\nCriterios adicionales: {criterios}"

        def hilo():
            resultado = ""
            try:
                for chunk in llamar_groq_stream(instrucciones,
                                                [{"role":"user","content":prompt}]):
                    resultado += chunk
                    output.value = resultado
                    page.update()
                lbl_estado.value = "✅ Corrección completada"
            except Exception as ex:
                lbl_estado.value = f"❌ {ex}"
            page.update()

        threading.Thread(target=hilo, daemon=True).start()

    def limpiar(e):
        txt_examen.value = ""
        txt_criterios.value = ""
        output.value = ""
        lbl_estado.value = ""
        page.update()

    return ft.Column([
        ft.Text("📋 Corrector de Exámenes", size=18, weight=ft.FontWeight.BOLD),
        ft.Text("Pega el texto del examen respondido por el alumno:",
                size=13, color="#888888"),
        txt_examen,
        txt_criterios,
        ft.Row([
            ft.ElevatedButton("🔍 Corregir con IA", on_click=corregir,
                              style=ft.ButtonStyle(bgcolor="#6a1b9a")),
            ft.ElevatedButton("🧹 Limpiar", on_click=limpiar,
                              style=ft.ButtonStyle(bgcolor="#333333")),
        ], spacing=8),
        lbl_estado,
        output,
    ], expand=True, spacing=10, scroll=ft.ScrollMode.AUTO)