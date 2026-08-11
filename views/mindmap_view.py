"""
Módulo de Mapas Mentales — KernosssAI
La IA genera un esquema en Markdown con jerarquía (#, ##, ###)
y markmap.js lo convierte en un mapa mental interactivo en tiempo real.
"""
import threading
import flet as ft
from services.ai_client import llamar_groq, llamar_gemini


MARKMAP_HTML = """<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  body { background:#0a0a0f; overflow:hidden; }
  #mm  { width:100vw; height:100vh; }
  .markmap-node circle { fill:#da755b; }
  .markmap-node text   { fill:#f0f0f5; font-size:14px; font-family:sans-serif; }
  .markmap-link        { stroke:#444; }
</style>
<script src="https://cdn.jsdelivr.net/npm/d3@7"></script>
<script src="https://cdn.jsdelivr.net/npm/markmap-view@0.17"></script>
<script src="https://cdn.jsdelivr.net/npm/markmap-lib@0.17"></script>
</head>
<body>
<svg id="mm"></svg>
<script>
const { Markmap, loadCSS, loadJS } = window.markmap;
const { Transformer } = window.markmapLib;
const transformer = new Transformer();

window.renderMarkmap = function(md) {
  const { root, features } = transformer.transform(md || "# KernosssIA\\n## Esperando tema...");
  const { styles, scripts } = transformer.getUsedAssets(features);
  if (styles) loadCSS(styles);
  if (scripts) loadJS(scripts, { getMarkmap: () => window.markmap });
  const svg = document.getElementById("mm");
  svg.innerHTML = "";
  Markmap.create(svg, {
    color: (node) => {
      const colors = ["#da755b","#5b8eda","#5bda8e","#da5b8e","#8eda5b"];
      return colors[node.depth % colors.length];
    },
    maxWidth: 300,
    initialExpandLevel: 3,
    duration: 500,
  }, root);
};

// Escuchar mensajes desde Flet
window.addEventListener("message", function(e) {
  if (e.data && e.data.type === "markdown") {
    window.renderMarkmap(e.data.content);
  }
});

// Render inicial vacío
window.renderMarkmap("# KernosssIA\\n## Escribe un tema y pulsa Generar");
</script>
</body>
</html>"""


def mindmap_view(page: ft.Page, sesion: dict):
    modelo_actual = {"v": "groq"}

    lbl_limite = ft.Text("Groq (Básico)  •  ~1.000 msgs/día",
                         size=10, color="#555555", italic=True)
    lbl_estado = ft.Text("", size=12, color="#2ecc71")

    def set_modelo(v):
        modelo_actual["v"] = v
        if v == "groq":
            lbl_limite.value = "Groq (Básico)  •  ~1.000 msgs/día"
            btn_groq.style = ft.ButtonStyle(bgcolor="#1565c0")
            btn_gem.style  = ft.ButtonStyle(bgcolor="#333333")
        else:
            lbl_limite.value = "Gemini (Avanzado)  •  15 msgs/minuto"
            btn_gem.style  = ft.ButtonStyle(bgcolor="#7b1fa2")
            btn_groq.style = ft.ButtonStyle(bgcolor="#333333")
        page.update()

    btn_groq = ft.ElevatedButton("🔵 Básico (Groq)",
                                  style=ft.ButtonStyle(bgcolor="#1565c0"),
                                  on_click=lambda e: set_modelo("groq"))
    btn_gem  = ft.ElevatedButton("🟣 Avanzado (Gemini)",
                                  style=ft.ButtonStyle(bgcolor="#333333"),
                                  on_click=lambda e: set_modelo("gemini"))

    entry_tema = ft.TextField(hint_text="Ej: La fotosíntesis, Revolución Francesa...",
                              expand=True, border_radius=12)

    webview = ft.WebView(
        url="about:blank",
        expand=True,
        javascript_enabled=True,
        on_page_started=lambda e: None,
    )
    # Cargamos el HTML inline usando data URI
    webview.url = "data:text/html;charset=utf-8," + MARKMAP_HTML.replace("\n","")

    def generar(e):
        tema = entry_tema.value.strip()
        if not tema: return

        lbl_estado.value = "⏳ Generando mapa mental..."
        page.update()

        instrucciones = (
            "Eres un experto en crear mapas mentales educativos. "
            "Dado un tema, genera un esquema en formato Markdown con jerarquía usando #, ##, ###. "
            "Máximo 4 niveles de profundidad. No escribas nada más, solo el Markdown del mapa mental. "
            "Empieza siempre con # Tema principal"
        )

        def hilo():
            try:
                if modelo_actual["v"] == "groq":
                    md = llamar_groq(instrucciones, tema)
                else:
                    md = llamar_gemini(instrucciones, tema)

                # Enviar el markdown al WebView via JavaScript
                md_escaped = md.replace("\\", "\\\\").replace("`", "\\`").replace("${", "\\${")
                js = f"window.renderMarkmap(`{md_escaped}`);"
                page.run_javascript(js) if hasattr(page, "run_javascript") else None

                # Alternativa: recargar con el contenido nuevo
                webview.url = ("data:text/html;charset=utf-8," +
                               MARKMAP_HTML.replace("# KernosssIA\\n## Escribe un tema y pulsa Generar",
                                                    md.replace("\n", "\\n").replace('"', '\\"')).replace("\n",""))
                lbl_estado.value = "✅ Mapa generado"
                page.update()
            except Exception as ex:
                lbl_estado.value = f"❌ Error: {ex}"
                page.update()

        threading.Thread(target=hilo, daemon=True).start()

    btn_generar = ft.ElevatedButton(
        "⚡ Generar Mapa Mental",
        style=ft.ButtonStyle(bgcolor="#da755b"),
        on_click=generar,
    )

    return ft.Column([
        ft.Text("🧠 Mapa Mental con IA", size=18, weight=ft.FontWeight.BOLD),
        ft.Row([btn_groq, btn_gem], spacing=8),
        lbl_limite,
        ft.Row([entry_tema, btn_generar], spacing=8),
        lbl_estado,
        ft.Divider(),
        ft.Container(content=webview, expand=True, border_radius=12, clip_behavior=ft.ClipBehavior.HARD_EDGE),
    ], expand=True, spacing=8)