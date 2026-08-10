"""
services/ai_client.py
Clientes para Groq (Llama 3.3 70B) y Gemini 1.5 Flash.
Centraliza todas las llamadas a IA para que los views solo importen funciones simples.
"""
from openai import OpenAI
import google.generativeai as genai

GROQ_API_KEY   = ""   # ← pega tu gsk_... de console.groq.com
GEMINI_API_KEY = ""   # ← pega tu clave de aistudio.google.com

_groq_client = None


def _groq():
    global _groq_client
    if _groq_client is None:
        _groq_client = OpenAI(base_url="https://api.groq.com/openai/v1", api_key=GROQ_API_KEY)
    return _groq_client


def llamar_groq_stream(system: str, mensajes: list, **kwargs):
    """
    Generador que hace streaming de Groq.
    mensajes = lista de dicts {"role": "user"/"assistant", "content": "..."}
    Yields: str (fragmentos de texto)
    """
    msgs = []
    if system:
        msgs.append({"role": "system", "content": system})
    msgs.extend(mensajes)

    response = _groq().chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=msgs,
        stream=True,
        temperature=0.3,
    )
    for chunk in response:
        if chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content


def llamar_groq(system: str, user_msg: str) -> str:
    """Llamada síncrona a Groq (para módulos que no necesitan streaming)."""
    return "".join(llamar_groq_stream(system, [{"role": "user", "content": user_msg}]))


def llamar_gemini_stream(system: str, mensajes: list, **kwargs):
    """
    Generador que hace streaming de Gemini 1.5 Flash.
    Yields: str
    """
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel("gemini-1.5-flash", system_instruction=system or None)

    # Convertir historial al formato Gemini
    historial_gemini = []
    for msg in mensajes[:-1]:
        role = "user" if msg["role"] == "user" else "model"
        historial_gemini.append({"role": role, "parts": [msg["content"]]})

    ultima = mensajes[-1]["content"] if mensajes else ""
    chat   = model.start_chat(history=historial_gemini)

    response = chat.send_message(ultima, stream=True)
    for chunk in response:
        if chunk.text:
            yield chunk.text


def llamar_gemini(system: str, user_msg: str) -> str:
    """Llamada síncrona a Gemini."""
    return "".join(llamar_gemini_stream(system, [{"role": "user", "content": user_msg}]))