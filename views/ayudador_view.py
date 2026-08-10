import threading
import flet as ft
from services.ai_client import llamar_groq_stream, llamar_gemini_stream


def ayudador_view(page: ft.Page, sesion: dict):
    nombre = sesion.get("nombre", "Tú")
    modelo_actual = {"v": "groq"}  # mutable ref

    # ── Chat display ──
    chat = ft.ListView(expand=True, spacing=8, padding=12, auto_scroll=True)

    def burbuja(texto, es_ia=False):
        return ft.Container(
            content=ft.Text(texto, size=13, selectable=True,
                            color="white" if es_ia else "#e0e0e0"),
            bgcolor="#1a1a2e" if es_ia else "#1f3a5f",
            border_radius=ft.BorderRadius(12,12,0,12) if es_ia else ft.BorderRadius(12,12,12,0),
            padding=ft.Padding(12,8,12,8),
            margin=ft.Margin(0,0,40,0) if es_ia else ft.Margin(40,0,0,0),
        )

    # ── Banner límites ──
    lbl_limite = ft.Text("Groq (Básico)  •  ~1.000 msgs/día",
                         size=10, color="#555555", italic=True)

    def set_modelo(v):
        modelo_actual["v"] = v
        if v == "groq":
            lbl_limite.value = "Groq (Básico)  •  ~1.000 msgs/día"
            btn_groq.style   = ft.ButtonStyle(bgcolor="#1565c0")
            btn_gem.style    = ft.ButtonStyle(bgcolor="#333333")
        else:
            lbl_limite.value = "Gemini (Avanzado)  •  15 msgs/minuto"
            btn_gem.style    = ft.ButtonStyle(bgcolor="#7b1fa2")
            btn_groq.style   = ft.ButtonStyle(bgcolor="#333333")
        page.update()

    btn_groq = ft.ElevatedButton("🔵 Básico (Groq)",
                                  style=ft.ButtonStyle(bgcolor="#1565c0"),
                                  on_click=lambda e: set_modelo("groq"))
    btn_gem  = ft.ElevatedButton("🟣 Avanzado (Gemini)",
                                  style=ft.ButtonStyle(bgcolor="#333333"),
                                  on_click=lambda e: set_modelo("gemini"))

    historial = []
    instrucciones = (
        "Eres un Solucionador de Problemas de alto rendimiento. "
        "Analiza el problema → Identifica la causa → Da solución técnica/práctica → Consejos para evitarlo."
    )

    entry = ft.TextField(hint_text="Describe el problema...", expand=True, multiline=False,
                         border_radius=12, on_submit=lambda e: enviar(e))
    btn_enviar = ft.IconButton(ft.Icons.SEND, on_click=lambda e: enviar(e))

    respuesta_actual = {"ctrl": None}

    def enviar(e):
        texto = entry.value.strip()
        if not texto: return
        entry.value = ""
        page.update()

        chat.controls.append(
            ft.Row([ft.Container(expand=True), burbuja(texto, es_ia=False)])
        )
        historial.append({"role": "user", "content": texto})

        # Burbuja IA vacía que iremos rellenando
        ctrl_ia = ft.Text("...", size=13, color="white", selectable=True)
        contenedor_ia = ft.Container(
            content=ctrl_ia, bgcolor="#1a1a2e",
            border_radius=ft.BorderRadius(12,12,0,12),
            padding=ft.Padding(12,8,12,8),
            margin=ft.Margin(0,0,40,0),
        )
        chat.controls.append(ft.Row([contenedor_ia, ft.Container(expand=True)]))
        respuesta_actual["ctrl"] = ctrl_ia
        page.update()

        def hilo():
            texto_completo = ""
            respuesta_actual["ctrl"].value = ""
            try:
                if modelo_actual["v"] == "groq":
                    for chunk in llamar_groq_stream(instrucciones, historial):
                        texto_completo += chunk
                        respuesta_actual["ctrl"].value = texto_completo
                        page.update()
                else:
                    for chunk in llamar_gemini_stream(instrucciones, historial):
                        texto_completo += chunk
                        respuesta_actual["ctrl"].value = texto_completo
                        page.update()
                historial.append({"role": "assistant", "content": texto_completo})
            except Exception as ex:
                respuesta_actual["ctrl"].value = f"❌ Error: {ex}"
                page.update()

        threading.Thread(target=hilo, daemon=True).start()

    return ft.Column([
        ft.Row([btn_groq, btn_gem], spacing=8),
        lbl_limite,
        ft.Divider(),
        ft.Container(content=chat, expand=True, bgcolor="#0d0d1a", border_radius=12),
        ft.Row([entry, btn_enviar], spacing=8),
    ], expand=True, spacing=8)