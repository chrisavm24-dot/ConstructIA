"""Obtiene el checkpoint de ResNet50 desde Google Drive en entornos de despliegue.

No cambia permisos del archivo: el propietario debe autorizar acceso de lectura.
"""
from __future__ import annotations

import logging
import os
from pathlib import Path
import re
import tempfile

LOGGER = logging.getLogger(__name__)


def preparar_modelo() -> bool:
    """Recupera el checkpoint si no está en disco. No lo descarga durante la inferencia."""
    from avance_final.inferencia import ruta_modelo

    destino = ruta_modelo()
    if destino.is_file() and destino.stat().st_size > 10_000_000:
        LOGGER.info("Checkpoint visual ya presente.")
        return True

    identificador = os.getenv("CONSTRUCTIA_DRIVE_FILE_ID", "").strip()
    if not identificador:
        LOGGER.warning(
            "CONSTRUCTIA_DRIVE_FILE_ID no configurado: API disponible en modo texto; "
            "la clasificación de imágenes responderá HTTP 503."
        )
        return False

    if not re.fullmatch(r"[A-Za-z0-9_-]{15,120}", identificador):
        LOGGER.error("Identificador del modelo inválido.")
        return False

    try:
        import gdown
        destino.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="constructia_", dir=destino.parent) as carpeta:
            temporal = Path(carpeta) / "modelo_descargado.pt"
            resultado = gdown.download(
                id=identificador, output=str(temporal), quiet=True
            )
            if resultado is None or not temporal.is_file():
                raise RuntimeError(
                    "Drive no permitió descargar el checkpoint. "
                    "Comprueba que se haya autorizado acceso de lectura mediante enlace."
                )
            tamano = temporal.stat().st_size
            if not 10_000_000 < tamano < 250_000_000:
                raise RuntimeError("El archivo descargado no tiene el tamaño esperado.")
            with temporal.open("rb") as stream:
                if stream.read(2) != b"PK":
                    raise RuntimeError("La descarga no parece un checkpoint de PyTorch válido.")
            os.replace(temporal, destino)
        LOGGER.info("Checkpoint disponible (%s MB).", round(destino.stat().st_size / 1e6, 1))
        return True
    except Exception as error:
        LOGGER.warning("No se pudo preparar ResNet50: %s", error)
        return False


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    if preparar_modelo():
        print("ConstructIA: checkpoint listo para inferencia visual.")
    else:
        print("ConstructIA: continúa en modo texto. Revisar configuración del modelo.")
