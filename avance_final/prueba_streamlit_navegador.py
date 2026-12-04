"""Evidencia E2E desde navegador real (Playwright) para Streamlit.

Ejecutado por GitHub Actions en navegador Chromium sin datos privados.
Los archivos PNG/JSON se conservan como artefactos del job.
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

import requests
from playwright.sync_api import sync_playwright

URL = os.environ.get("CONSTRUCTIA_WEB_URL", "https://constructia-v4.streamlit.app")
FOTO = "https://commons.wikimedia.org/wiki/Special:FilePath/BackhoeLoader.jpg?width=330"
DIR = Path("evidencias")
DIR.mkdir(exist_ok=True, parents=True)
pasos = []


def registrar(nombre: str, ok: bool, nota: str):
    pasos.append({"paso": nombre, "aprobado": bool(ok), "observacion": nota})
    print(("OK: " if ok else "FALLA: ") + nombre + " / " + nota, flush=True)


def main():
    foto = requests.get(FOTO, timeout=60, headers={"User-Agent": "ConstructIA-Academic-Test/1.0"})
    foto.raise_for_status()
    (DIR / "retroexcavadora_wikimedia.jpg").write_bytes(foto.content)

    with sync_playwright() as p:
        navegador = p.chromium.launch(headless=True, args=["--no-sandbox"])
        page = navegador.new_page(viewport={"width": 1380, "height": 1000}, device_scale_factor=1)
        page.set_default_timeout(120000)
        try:
            page.goto(URL, wait_until="domcontentloaded", timeout=150000)
            # Streamlit Community Cloud puede incrustar la app dentro de un iframe.
            objetivo = None
            limite = time.monotonic() + 155
            while time.monotonic() < limite:
                for frame in page.frames:
                    if frame.locator("textarea").count() > 0 and frame.get_by_text(
                        "API Flask conectada", exact=True
                    ).count() > 0:
                        objetivo = frame
                        break
                if objetivo:
                    break
                page.wait_for_timeout(1000)
            if objetivo is None:
                print("Diagnóstico frames:", [(f.name, f.url[:160]) for f in page.frames], flush=True)
                raise RuntimeError("No hay formulario y API conectada dentro de los frames.")
            registrar("Carga Streamlit y Flask", True, "La interfaz reconoció el backend")

            objetivo.locator("textarea").first.fill("Quiero cotizar una retroexcavadora en Monterrey")
            objetivo.get_by_role("button", name="Enviar solicitud").click()
            objetivo.get_by_text("¿Para qué fecha necesitas la maquinaria?", exact=False).first.wait_for(timeout=180000)
            page.screenshot(path=str(DIR / "streamlit_cotizacion.png"), full_page=True, animations="disabled")
            registrar("Cotización por navegador", True, "Se detectó municipio y se solicitó fecha")

            objetivo.get_by_role("button", name="Reiniciar conversación").click()
            objetivo.get_by_text("¿Para qué fecha necesitas la maquinaria?", exact=False).wait_for(state="detached", timeout=60000)
            registrar("Reinicio conversación", True, "El historial visible desapareció")

            objetivo.locator("textarea").first.fill("Quiero cotizar una retroexcavadora en Monterrey")
            # Seleccionar el archivo usando el control visible equivale al clic del usuario
            # y evita pulsar Enviar mientras Streamlit procesa el cambio del uploader.
            with page.expect_file_chooser(timeout=30000) as chooser_info:
                objetivo.get_by_role("button", name="Upload").last.click()
            chooser_info.value.set_files(str(DIR / "retroexcavadora_wikimedia.jpg"))
            objetivo.get_by_text("retroexcavadora_wikimedia.jpg", exact=False).first.wait_for(timeout=45000)
            registrar("Imagen adjuntada en navegador", True, "El uploader confirma el nombre del JPG")
            page.screenshot(path=str(DIR / "streamlit_foto_adjunta.png"), full_page=True, animations="disabled")
            objetivo.get_by_role("button", name="Enviar solicitud").click()
            objetivo.get_by_text("Se adjuntó una fotografía.", exact=False).first.wait_for(timeout=150000)
            objetivo.get_by_text("Ver interpretación técnica", exact=True).first.click()
            objetivo.get_by_text("clase_visual", exact=False).first.wait_for(timeout=60000)
            page.screenshot(path=str(DIR / "streamlit_vision.png"), full_page=True, animations="disabled")
            registrar("Fotografía real en Streamlit", True,
                     "Se adjuntó y recibió clasificación visual; consultar etiqueta en captura")
        except Exception as e:
            registrar("Navegador", False, type(e).__name__ + ": " + str(e)[:500])
            page.screenshot(path=str(DIR / "streamlit_fallo.png"), full_page=True, animations="disabled")
        finally:
            navegador.close()

    (DIR / "ui_resultados.json").write_text(
        json.dumps({"url": URL, "pasos": pasos}, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    if not pasos or any(not x["aprobado"] for x in pasos):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
