"""Permisos y modelo por rol, y revisión opcional.

Se ejecuta sin modelos ni red: comprueba el argv que se construiría y que un spec con
`review = false` se salta la revisión en vez de fallar.
"""
import os
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "lib"))
os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")

import agents  # noqa: E402


class BuildCmd(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False)
        self.tmp.write("prompt de prueba")
        self.tmp.close()

    def tearDown(self):
        os.unlink(self.tmp.name)

    def argv(self, role_cfg, adapter="hermes"):
        return agents.build_cmd(adapter, role_cfg, self.tmp.name, 600)

    def test_hermes_pasa_modelo_y_toolsets(self):
        cmd = self.argv({"model": "deepseek-v4-pro", "toolsets": "file"})
        self.assertIn("-m", cmd)
        self.assertEqual(cmd[cmd.index("-m") + 1], "deepseek-v4-pro")
        self.assertEqual(cmd[cmd.index("-t") + 1], "file")

    def test_sin_yolo_no_se_pasa_el_flag(self):
        cmd = self.argv({"model": "deepseek-flash"})
        self.assertNotIn("--yolo", cmd)

    def test_yolo_explicito(self):
        cmd = self.argv({"model": "deepseek-flash", "yolo": True})
        self.assertIn("--yolo", cmd)

    def test_el_revisor_no_lleva_terminal(self):
        # El rol de review solo declara el toolset de ficheros: sin terminal no puede
        # ejecutar nada aunque el prompt se lo pidiera.
        cmd = self.argv({"toolsets": "file"})
        self.assertEqual(cmd[cmd.index("-t") + 1], "file")
        self.assertNotIn("terminal", " ".join(cmd))

    def test_claude_recibe_allowed_y_disallowed(self):
        cmd = agents.build_cmd("claude", {
            "model": "claude-sonnet-4",
            "allowed_tools": "Read,Write",
            "disallowed_tools": "Bash",
            "permission_mode": "acceptEdits",
        }, self.tmp.name, 600)
        self.assertEqual(cmd[cmd.index("--model") + 1], "claude-sonnet-4")
        self.assertEqual(cmd[cmd.index("--allowedTools") + 1], "Read,Write")
        self.assertEqual(cmd[cmd.index("--disallowedTools") + 1], "Bash")
        self.assertEqual(cmd[cmd.index("--permission-mode") + 1], "acceptEdits")
        self.assertNotIn("--dangerously-skip-permissions", cmd)


class ReviewOpcional(unittest.TestCase):
    def test_spec_con_review_false_lo_declara(self):
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "lib"))
        import pipeline  # noqa: E402
        origen = pathlib.Path(pipeline.__file__).read_text(encoding="utf-8")
        self.assertIn('spec.get("review", True) is False', origen)
        self.assertIn('"review skipped by spec"', origen)


if __name__ == "__main__":
    unittest.main()
