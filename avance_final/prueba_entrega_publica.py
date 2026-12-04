"""Pruebas publicas reproducibles del proyecto ConstructIA V4.

No realiza reservas ni carga datos reales de clientes.
Genera evidencias/validacion_publica.json y .md para la entrega academica.
La clasificacion visual se informa por separado del funcionamiento HTTP.
"""
from __future__ import annotations

import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

API = os.environ.get("CONSTRUCTIA_API_URL", "https://constructia-api.onrender.com").rstrip("/")
WEB = os.environ.get("CONSTRUCTIA_WEB_URL", "https://constructia-v4.streamlit.app").rstrip("/")
PHOTO = "https://commons.wikimedia.org/wiki/Special:FilePath/BackhoeLoader.jpg?width=330"
OUT = Path("evidencias")
RESULTADOS = []
SESION = requests.Session()
SESION.headers.update({"User-Agent": "ConstructIA-V4-Evaluacion-Academica/1.0"})


def registrar(nombre: str, ok: bool, detalle: str, segundos: float = 0, **otros):
    linea = {"prueba": nombre, "resultado": "APROBADA" if ok else "FALLIDA",
             "detalle": detalle, "segundos": round(segundos, 2), **otros}
    RESULTADOS.append(linea)
    print(("OK " if ok else "FALLA ") + nombre + " — " + detalle, flush=True)
    return ok


def peticion(nombre: str, metodo: str, url: str, **kwargs) -> requests.Response | None:
    inicio = time.monotonic()
    try:
        r = SESION.request(metodo, url, timeout=(15, 180), **kwargs)
        return r
    except requests.RequestException as e:
        registrar(nombre, False, type(e).__name__, time.monotonic() - inicio)
        return None


def json_api(nombre: str, mensaje: str, estado: dict | None = None):
    inicio = time.monotonic()
    r = peticion(nombre, "POST", API + "/api/interactuar",
                 json={"texto": mensaje, "estado": estado if estado is not None else {}})
    if r is None:
        return None
    try:
        dato = r.json()
    except ValueError:
        registrar(nombre, False, "Respuesta HTTP sin JSON", time.monotonic() - inicio)
        return None
    registrar(nombre, r.status_code == 200 and bool(dato.get("respuesta")),
             f"HTTP {r.status_code}; intención={dato.get('intencion_final')}; paso={dato.get('estado', {}).get('paso')}",
             time.monotonic() - inicio)
    return dato if r.status_code == 200 else None


def validar(caso: str, condicion: bool, detalle: str):
    registrar(caso, bool(condicion), detalle)


def main():
    inicio_total = time.monotonic()
    salud = peticion("Salud HTTP", "GET", API + "/health")
    if salud is not None:
        try:
            dato = salud.json()
            validar("Flask /health + pesos", salud.status_code == 200
                    and dato.get("servicio") == "ConstructIA"
                    and dato.get("vision") == "disponible", str(dato))
        except ValueError:
            registrar("Flask /health + pesos", False, "JSON inválido")

    pagina = peticion("Página Streamlit", "GET", WEB)
    if pagina is not None:
        validar("Streamlit publicado (HTML)", pagina.status_code == 200
                and "<html" in pagina.text.lower(), f"HTTP {pagina.status_code}; acceso web público")
    primero = json_api("Cotización desde cero", "Quiero cotizar una retroexcavadora en Monterrey")
    if primero:
        e = primero.get("estado", {})
        datos = e.get("datos", {})
        validar("Equipo y ciudad conservados",
                e.get("paso") == "fecha" and datos.get("equipo") == "retroexcavadora"
                and datos.get("municipio") == "Monterrey"
                and "fecha" in primero["respuesta"].lower(),
                f"paso={e.get('paso')}; equipo={datos.get('equipo')}; municipio={datos.get('municipio')}")
        estado = e
        for nombre, mensaje, esperado in [
            ("Continuidad: fecha", "El 15 de diciembre", "duracion"),
            ("Continuidad: duración", "3 días", "operador"),
            ("Continuidad: operador", "Sin operador", "contacto"),
            ("Continuidad: cierre", "Cliente ficticio, demo@example.invalid", None),
        ]:
            r = json_api(nombre, mensaje, estado)
            if not r:
                break
            estado = r.get("estado", {})
            validar("Estado " + nombre, estado.get("paso") == esperado,
                    f"paso esperado={esperado}; recibido={estado.get('paso')}")
        else:
            validar("No se confirma reserva real",
                    "No se ha enviado ni reservado nada." in r.get("respuesta", ""),
                    "El cierre es únicamente una solicitud demo")

    r = json_api("Renta plataforma con ciudad", "Necesito rentar una plataforma elevadora en Monterrey")
    if r:
        validar("Plataforma detectada y ciudad guardada",
                r.get("informacion_detectada", {}).get("equipo") == "plataforma_elevadora"
                and r.get("estado", {}).get("datos", {}).get("municipio") == "Monterrey"
                and r.get("estado", {}).get("paso") == "fecha",
                "La pregunta siguiente es la fecha, no el municipio")

    r = json_api("Cotización sin equipo", "¿Cuánto cuesta el servicio?")
    if r:
        validar("No inventa tarifas", "no confirmo precios" in r["respuesta"].lower()
                and not r.get("estado", {}).get("paso"), "Solicita confirmación humana")

    for nombre, data, _ in [
        ("Texto vacío", {"json": {"texto": " ", "estado": {}}}, {}),
        ("Estado con lista", {"json": {"texto": "hola", "estado": []}}, {}),
        ("Texto demasiado largo", {"json": {"texto": "x" * 2001, "estado": {}}}, {}),
        ("JSON mal formado", {"data": "{", "headers": {"Content-Type": "application/json"}}, {}),
    ]:
        inicio = time.monotonic()
        resp = peticion(nombre, "POST", API + "/api/interactuar", **data)
        if resp is not None:
            validar("Entrada inválida: " + nombre,
                    resp.status_code == 400 and resp.json().get("tipo") == "entrada_invalida",
                    f"HTTP {resp.status_code}; respuesta controlada")
    resp = peticion("Archivo falso", "POST", API + "/api/interactuar",
                   data={"texto": "Identifica esta foto", "estado": "{}"},
                   files={"imagen": ("prueba.jpg", b"NO_ES_UN_JPEG", "image/jpeg")})
    if resp is not None:
        validar("Imagen corrupta rechazada", resp.status_code == 400,
                f"HTTP {resp.status_code}; rechazo explícito")

    inicio_img = time.monotonic()
    try:
        foto = SESION.get(PHOTO, timeout=(15, 90))
        foto.raise_for_status()
        assert foto.content.startswith(b"\xff\xd8") and len(foto.content) > 1000
        registrar("Foto independiente disponible", True, f"JPEG {len(foto.content)} bytes")
        r = peticion("Clasificación visual", "POST", API + "/api/interactuar",
                    data={"texto": "Quiero cotizar una retroexcavadora en Monterrey", "estado": "{}"},
                    files={"imagen": ("retroexcavadora_wikimedia.jpg", foto.content, "image/jpeg")})
        if r is not None:
            try:
                dato = r.json()
                etiqueta = dato.get("clase_visual")
                clasificacion_valida = r.status_code == 200 and etiqueta in {
                    "retroexcavadora", "plataforma_elevadora", "minicargador"}
                registrar("ResNet50 inferencia real", clasificacion_valida,
                         f"HTTP {r.status_code}; clase={etiqueta}; real=retroexcavadora",
                         time.monotonic() - inicio_img,
                         **{"etiqueta_predicha": etiqueta,
                            "etiqueta_real": "retroexcavadora",
                            "acierto": etiqueta == "retroexcavadora" if clasificacion_valida else False})
            except ValueError:
                registrar("ResNet50 inferencia real", False, "La respuesta no fue JSON")
    except (requests.RequestException, AssertionError) as e:
        registrar("Fotografía independiente", False, type(e).__name__)

    OUT.mkdir(parents=True, exist_ok=True)
    resumen = {
        "proyecto": "ConstructIA V4",
        "fecha_utc": datetime.now(timezone.utc).isoformat(),
        "api": API, "streamlit": WEB,
        "tests": RESULTADOS,
        "aprobadas": sum(r["resultado"] == "APROBADA" for r in RESULTADOS),
        "fallidas": sum(r["resultado"] == "FALLIDA" for r in RESULTADOS),
        "total_segundos": round(time.monotonic() - inicio_total, 2),
        "nota": "Pruebas puntuales, no equivalen a nuevas métricas de accuracy ni a garantía de disponibilidad continua."
    }
    (OUT / "validacion_publica.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8")
    filas = "\n".join(f"| {r['prueba']} | {r['resultado']} | {r['detalle'].replace('|', '/')[:120]} |"
                     for r in RESULTADOS)
    md = (f"# Validación pública — ConstructIA V4\n\n"
          f"Fecha UTC: {resumen['fecha_utc']}\n\n"
          f"URL de interfaz: {WEB}\n\nURL de API: {API}\n\n"
          f"**{resumen['aprobadas']} aprobadas / {len(RESULTADOS)} comprobaciones.**\n\n"
          f"| Prueba | Resultado | Observación |\n|---|---|---|\n{filas}\n\n"
          f"**Limitaciones:** foto Wikimedia es una observación, no un nuevo conjunto de validación. "
          f"El plan gratuito de Render tiene memoria limitada y puede suspenderse por inactividad.\n")
    (OUT / "validacion_publica.md").write_text(md, encoding="utf-8")
    resumen_gha = os.getenv("GITHUB_STEP_SUMMARY")
    if resumen_gha:
        with open(resumen_gha, "a", encoding="utf-8") as w:
            w.write(md)
    print(f"RESUMEN: {resumen['aprobadas']}/{len(RESULTADOS)} correctas; "
          f"duración {resumen['total_segundos']}s", flush=True)
    return 1 if resumen["fallidas"] else 0


if __name__ == "__main__":
    sys.exit(main())
