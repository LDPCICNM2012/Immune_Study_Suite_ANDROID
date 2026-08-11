import hashlib
import json


async def cargar_sesion(page):
    raw = await page.shared_preferences.get("kernoss.sesion")
    return json.loads(raw) if raw else None


async def guardar_sesion(page, sesion: dict):
    await page.shared_preferences.set("kernoss.sesion", json.dumps(sesion))


async def cerrar_sesion(page):
    await page.shared_preferences.remove("kernoss.sesion")


async def cargar_usuarios(page) -> dict:
    raw = await page.shared_preferences.get("kernoss.usuarios")
    return json.loads(raw) if raw else {}


async def guardar_usuarios(page, usuarios: dict):
    await page.shared_preferences.set("kernoss.usuarios", json.dumps(usuarios))


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()