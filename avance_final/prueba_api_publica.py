"""Prueba reproducible de extremo a extremo de la API pública de ConstructIA.

Ejecutar con: pip install requests && python avance_final/prueba_api_publica.py
Utiliza una fotografía CC0 de Raysonho (Wikimedia Commons), sin datos de clientes.
"""
from __future__ import annotations
import os
import sys
import time
import requests

BASE = os.environ.get("CONSTRUCTIA_API_URL", "https://constructia-api.onrender.com").rstrip("/")
PHOTO_URL = "https://commons.wikimedia.org/wiki/Special:FilePath/BackhoeLoader.jpg?width=330"
CLASES = {"retroexcavadora", "plataforma_elevadora", "minicargador"}


def main() -> int:
    sesion = requests.Session()
    sesion.headers.update({"User-Agent": "ConstructIA-Academic-SmokeTest/1.0 (GitHub Actions)"})
    print("API de prueba:", BASE, flush=True)

    inicio = time.monotonic()
    salud = sesion.get(BASE + "/health", timeout=180)
    print("GET /health:", salud.status_code, salud.text[:400],
          "segundos:", round(time.monotonic() - inicio, 2), flush=True)
    salud.raise_for_status()
    if salud.json().get("vision") != "disponible":
        raise RuntimeError("El endpoint /health no confirma pesos visuales.")

    texto = sesion.post(BASE + "/api/interactuar", json={
        "texto": "Necesito rentar una plataforma elevadora en Monterrey.", "estado": {}
    }, timeout=180)
    print("POST /api/interactuar (texto):", texto.status_code, texto.text[:600], flush=True)
    texto.raise_for_status()
    if not texto.json().get("respuesta"):
        raise RuntimeError("La prueba de texto no devolvió respuesta.")

    fotografia = sesion.get(PHOTO_URL, timeout=60)
    fotografia.raise_for_status()
    contenido = fotografia.content
    if not 1000 < len(contenido) < 8 * 1024 * 1024:
        raise RuntimeError("Fotografía de prueba inesperada: " + str(len(contenido)) + " bytes.")
    if not contenido.startswith(b"\xff\xd8"):
        raise RuntimeError("La fotografía descargada no es JPEG.")
    print("Fotografía CC0 descargada:", len(contenido), "bytes", flush=True)

    inicio = time.monotonic()
    resultado = sesion.post(BASE + "/api/interactuar",
        data={"texto": "Necesito cotizar una retroexcavadora en Monterrey", "estado": "{}"},
        files={"imagen": ("retroexcavadora_prueba.jpg", contenido, "image/jpeg")},
        timeout=240)
    print("POST /api/interactuar (foto):", resultado.status_code,
          "segundos:", round(time.monotonic() - inicio, 2), flush=True)
    print("Respuesta:", resultado.text[:1200], flush=True)
    resultado.raise_for_status()
    etiqueta = resultado.json().get("clase_visual")
    if etiqueta not in CLASES:
        raise RuntimeError("La API no devolvió una categoría del modelo: " + repr(etiqueta))
    print("INFERENCIA EN RENDER: EXITO; clase_visual:", etiqueta, flush=True)
    if etiqueta != "retroexcavadora":
        print("ADVERTENCIA: clasificación equivocada. Ground truth: retroexcavadora.",
              "Predicción:", etiqueta, flush=True)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:
        print("PRUEBA NO SUPERADA:", type(error).__name__ + ": " + str(error), file=sys.stderr)
        sys.exit(1)
