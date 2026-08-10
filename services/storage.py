# services/storage.py
#
# Traducción de las funciones de sesión/usuarios que hoy tienes sueltas
# al principio de main.py (cargar_sesion, guardar_sesion, cargar_usuarios,
# guardar_usuarios). Mismo propósito exacto, cambia solo el "dónde se guarda".

import hashlib
import json


async def cargar_sesion(page):
    """Antes: leía RUTA_SESION con open()+json.load(). Ahora: se lo pide al
    almacenamiento propio del sistema operativo, vía Flet."""
    raw = await page.shared_preferences.get("immune.sesion")
    return json.loads(raw) if raw else None


async def guardar_sesion(page, sesion: dict):
    await page.shared_preferences.set("immune.sesion", json.dumps(sesion))


async def cerrar_sesion(page):
    await page.shared_preferences.remove("immune.sesion")


async def cargar_usuarios(page) -> dict:
    raw = await page.shared_preferences.get("immune.usuarios")
    return json.loads(raw) if raw else {}


async def guardar_usuarios(page, usuarios: dict):
    await page.shared_preferences.set("immune.usuarios", json.dumps(usuarios))


def hash_password(password: str) -> str:
    # Esta no cambia ni una letra respecto a tu main.py: es Python puro,
    # no toca la interfaz para nada.
    return hashlib.sha256(password.encode()).hexdigest()