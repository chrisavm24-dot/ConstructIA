"""El despliegue nunca debe afirmar que los pesos existen sin descargarlos."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from avance_final.modelo_remoto import preparar_modelo


class ModeloRemotoTests(unittest.TestCase):
    def test_sin_id_no_inventa_pesos(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(os.environ, {
            "CONSTRUCTIA_MODEL_PATH": str(Path(td) / "pesos.pt"),
            "CONSTRUCTIA_DRIVE_FILE_ID": "",
        }):
            self.assertFalse(preparar_modelo())

    def test_checkpoint_existente_no_descarga(self):
        with tempfile.TemporaryDirectory() as td:
            destino = Path(td) / "pesos.pt"
            with destino.open("wb") as archivo:
                archivo.truncate(10_000_100)
            with patch.dict(os.environ, {"CONSTRUCTIA_MODEL_PATH": str(destino)}):
                self.assertTrue(preparar_modelo())

    def test_id_malformado_no_descarga(self):
        with tempfile.TemporaryDirectory() as td, patch.dict(os.environ, {
            "CONSTRUCTIA_MODEL_PATH": str(Path(td) / "pesos.pt"),
            "CONSTRUCTIA_DRIVE_FILE_ID": "https://ejemplo.test/archivo",
        }):
            self.assertFalse(preparar_modelo())


if __name__ == "__main__":
    unittest.main()
