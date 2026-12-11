"""El guardián de escritura revierte en el acto lo que se sale de files_owned."""
import os
import pathlib
import subprocess
import sys
import tempfile
import time
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "lib"))
os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")

import guard  # noqa: E402


class GuardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = pathlib.Path(self.tmp.name)
        self.git("init", "-q")
        self.git("config", "user.email", "t@t.t")
        self.git("config", "user.name", "t")
        (self.repo / "owned.txt").write_text("original\n")
        (self.repo / "other.txt").write_text("original\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "base")

    def tearDown(self):
        self.tmp.cleanup()

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.repo, check=True, capture_output=True)

    def test_revierte_fichero_ajeno_modificado(self):
        g = guard.FileGuard(self.repo, ["owned.txt"], interval=0.2)
        g.start()
        (self.repo / "other.txt").write_text("destruido\n")
        time.sleep(1.0)
        incidentes = g.stop()
        self.assertEqual((self.repo / "other.txt").read_text(), "original\n")
        self.assertTrue(any(i["file"] == "other.txt" for i in incidentes))

    def test_borra_fichero_nuevo_fuera_de_propiedad(self):
        g = guard.FileGuard(self.repo, ["owned.txt"], interval=0.2)
        g.start()
        (self.repo / "intruso.txt").write_text("hola\n")
        time.sleep(1.0)
        g.stop()
        self.assertFalse((self.repo / "intruso.txt").exists())

    def test_tocar_lo_propio_no_genera_incidente(self):
        g = guard.FileGuard(self.repo, ["owned.txt"], interval=0.2)
        g.start()
        (self.repo / "owned.txt").write_text("nueva versión\n")
        time.sleep(1.0)
        incidentes = g.stop()
        self.assertEqual(incidentes, [])
        self.assertEqual((self.repo / "owned.txt").read_text(), "nueva versión\n")


if __name__ == "__main__":
    unittest.main()
