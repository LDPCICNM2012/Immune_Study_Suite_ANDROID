import threading
import flet as ft
from services.ai_client import llamar_groq_stream


def examen_view(page: ft.Page, sesion: dict):
    historial = []
    instrucciones = (
        "Eres un evaluador académico profesional. Crea exámenes con preguntas de opción múltiple "
        "y preguntas de desarrollo. NO des las respuestas hasta que el usuario responda. "
        "Cuando el usuario responda, evalúa y da una calificación final."
    )

    txt_tema   = ft.TextField(label="Tema del examen", multiline=True,
                               min_lines=3, border_radius=12)
    output     = ft.TextField(multiline=True, min_lines=10, read_only=True,
                               border_radius=12, bgcolor="#1a1a2e", expand=True)
    entry_resp = ft.TextField(hint_text="Escribe tus respuestas aquí...",
                               expand=True, border_radius=12)
    lbl_estado = ft.Text("", size=12, color="#2ecc71")

    def _append(texto):
        output.value = (output.value or "") + texto
        page.update()

    def generar(e):
        tema = txt_tema.value.strip()
        if not tema: return
        output.value = ""
        historial.clear()
        lbl_estado.value = "⏳ Generando examen..."
        page.update()

        def hilo():
            try:
                historial.append({"role": "system", "content": instrucciones})
                historial.append({"role": "user", "content": f"Hazme un examen sobre: {tema}"})
                resultado = ""
                for chunk in llamar_groq_stream("", historial[1:], system=instrucciones):
                    resultado += chunk
                    _append(chunk)
                historial.append({"role": "assistant", "content": resultado})
                lbl_estado.value = "✅ Examen generado — responde abajo"
            except Exception as ex:
                lbl_estado.value = f"❌ {ex}"
            page.update()

        threading.Thread(target=hilo, daemon=True).start()

    def enviar_respuesta(e):
        resp = entry_resp.value.strip()
        if not resp: return
        historial.append({"role": "user", "content": resp})
        entry_resp.value = ""
        output.value += f"\n\n👤 TÚ:\n{resp}\n\n🤖 IA:\n"
        lbl_estado.value = "⏳ Corrigiendo..."
        page.update()

        def hilo():
            try:
                resultado = ""
                for chunk in llamar_groq_stream("", historial, system=instrucciones):
                    resultado += chunk
                    _append(chunk)
                historial.append({"role": "assistant", "content": resultado})
                lbl_estado.value = "✅ Listo"
            except Exception as ex:
                lbl_estado.value = f"❌ {ex}"
            page.update()

        threading.Thread(target=hilo, daemon=True).start()

    return ft.Column([
        ft.Text("🎯 Generador de Exámenes IA", size=18, weight=ft.FontWeight.BOLD),
        txt_tema,
        ft.ElevatedButton("Generar Examen", on_click=generar,
                          style=ft.ButtonStyle(bgcolor="#1565c0")),
        lbl_estado,
        output,
        ft.Row([entry_resp,
                ft.ElevatedButton("Enviar", on_click=enviar_respuesta,
                                  style=ft.ButtonStyle(bgcolor="#da755b"))], spacing=8),
    ], expand=True, spacing=10, scroll=ft.ScrollMode.AUTO)