import threading
import flet as ft
from services.ai_client import llamar_groq_stream


def resumidor_view(page: ft.Page, sesion: dict):
    instrucciones = (
        "Eres un experto académico. Solo respondes a temas educativos, académicos, históricos o laborales. "
        "Si el tema no pertenece a esos ámbitos responde ÚNICAMENTE: "
        "'ERROR: La petición no pertenece al ámbito educativo o laboral.' "
        "Si es válido, redacta un texto extenso, preciso y bien estructurado."
    )

    txt_input  = ft.TextField(label="Pega tus apuntes o tema aquí",
                               multiline=True, min_lines=5, max_lines=10,
                               border_radius=12, expand=True)
    txt_output = ft.TextField(label="Resumen generado por IA", multiline=True,
                               min_lines=8, read_only=True, border_radius=12,
                               expand=True, bgcolor="#1a1a2e")
    lbl_estado = ft.Text("", size=12, color="#2ecc71")
    progress   = ft.ProgressBar(visible=False)

    def generar(e):
        texto = txt_input.value.strip()
        if not texto: return
        txt_output.value = ""
        progress.visible = True
        lbl_estado.value = "⏳ Generando resumen..."
        page.update()

        def hilo():
            try:
                resultado = ""
                for chunk in llamar_groq_stream(instrucciones,
                                                [{"role":"user","content":
                                                  f"Desarrolla o resume: {texto}"}]):
                    resultado += chunk
                    txt_output.value = resultado
                    page.update()
                lbl_estado.value = "✅ Resumen completado"
            except Exception as ex:
                lbl_estado.value = f"❌ Error: {ex}"
            finally:
                progress.visible = False
                page.update()

        threading.Thread(target=hilo, daemon=True).start()

    return ft.Column([
        ft.Text("🔍 Resumidor de Textos IA", size=18, weight=ft.FontWeight.BOLD),
        txt_input,
        ft.ElevatedButton("Generar Resumen", on_click=generar,
                          style=ft.ButtonStyle(bgcolor="#1565c0")),
        progress,
        lbl_estado,
        txt_output,
    ], expand=True, spacing=10, scroll=ft.ScrollMode.AUTO)