import importlib.util
import os
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "inventory.py"
spec = importlib.util.spec_from_file_location("inventory", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class InventoryTests(unittest.TestCase):
    def test_filters_secrets_build_and_symlinks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            (root / "src" / "app.py").write_text("raise RuntimeError('never execute')")
            (root / ".env").write_text("private")
            (root / "credentials.json").write_text("private")
            (root / "node_modules").mkdir()
            (root / "node_modules" / "vendor.js").write_text("private")
            os.symlink(root / "src" / "app.py", root / "linked.py")
            result = module.inventory(root)
            self.assertEqual(result["files"], ["src/app.py"])
            self.assertFalse(result["truncated"])

    def test_limits_and_invalid_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ["a.py", "b.py", "c.py"]:
                (root / name).write_text("")
            result = module.inventory(root, max_files=2)
            self.assertEqual(len(result["files"]), 2)
            self.assertTrue(result["truncated"])
            with self.assertRaises(ValueError):
                module.inventory(root, max_depth=0)
            with self.assertRaises(ValueError):
                module.inventory(root / "missing")

    def test_launchers_and_extensionless_entry_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ["Start.command", "README", "Makefile", "Dockerfile", "run.sh"]:
                (root / name).write_text("")
            self.assertEqual(module.inventory(root)["files"],
                             ["Dockerfile", "Makefile", "README", "run.sh", "Start.command"])

    def test_depth_is_bounded(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            (root / "src" / "app.js").write_text("")
            (root / "README.md").write_text("")
            self.assertEqual(module.inventory(root, max_depth=1)["files"], ["README.md"])

if __name__ == "__main__":
    unittest.main()
