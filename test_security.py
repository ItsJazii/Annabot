import ast
import json
import os
import tempfile
import unittest
from pathlib import Path


class LocalStoreSecurityTest(unittest.TestCase):
    def test_atomic_json_store_is_owner_only(self):
        tree = ast.parse(Path(__file__).with_name("main.py").read_text())
        function = next(
            node
            for node in tree.body
            if isinstance(node, ast.FunctionDef) and node.name == "save_json"
        )
        errors = []
        namespace = {"json": json, "os": os, "logger": type("Logger", (), {"error": errors.append})()}
        exec(compile(ast.Module([function], []), "main.py", "exec"), namespace)

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "memory_db.json"
            namespace["save_json"](str(path), {"private": "medical appointment"})
            self.assertEqual(path.read_text(), '{\n  "private": "medical appointment"\n}')
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)


if __name__ == "__main__":
    unittest.main()
