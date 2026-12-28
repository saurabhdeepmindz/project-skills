"""Tests of check_stack.py. Run: python -I scripts/test_check_stack.py"""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("check_stack", HERE / "check_stack.py")
cs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cs)
EXAMPLE = (HERE.parent / "templates" / "stack-map.example.json").read_text(encoding="utf-8")


def project(files):
    root = Path(tempfile.mkdtemp())
    for path, text in {"docs/foundation/stack-map.json": EXAMPLE, **files}.items():
        f = root / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
    return root


def run(root, *extra):
    return cs.main(["--root", str(root), "--files", "code", *extra])


class CheckStack(unittest.TestCase):
    def test_hand_made_hook_fails(self):
        self.assertEqual(run(project({"code/src/features/a/hooks/useA.ts": "import { A } from '../services/a';\n"})), 1)

    def test_hook_with_library_passes(self):
        code = "import { useQuery } from '@tanstack/react-query';\nimport { A } from '../services/a';\n"
        self.assertEqual(run(project({"code/src/features/a/hooks/useA.ts": code})), 0)

    def test_comment_does_not_satisfy_a_rule(self):
        code = "// from 'zustand'\n/**\n * from 'zustand'\n */\nexport class S {}\n"
        self.assertEqual(run(project({"code/src/store/a.store.ts": code})), 1)

    def test_fake_without_database_repository_fails(self):
        root = project({"code/libs/x/src/repositories/thing/in-memory.fakes.ts": "export class F {}\n"})
        self.assertEqual(run(root), 1)
        (root / "code/libs/x/src/repositories/thing/database.ts").write_text("export class D {}\n", encoding="utf-8")
        self.assertEqual(run(root), 0)

    def test_empty_main_fails(self):
        self.assertEqual(run(project({"code/apps/api/src/main.ts": "export {};\n"})), 1)

    def test_missing_package_fails(self):
        root = project({"code/x.txt": "", "source-code/frontend/package.json": json.dumps({"dependencies": {}}),
                        "source-code/backend/package.json": "{}"})
        self.assertEqual(run(root, "--manifests"), 1)

    def test_lld_must_name_the_library(self):
        root = project({"code/src/store/a.store.ts": "import { create } from 'zustand';\n", "lld.md": "# LLD\n"})
        self.assertEqual(run(root, "--lld", "lld.md"), 1)
        (root / "lld.md").write_text("## 3a. Libraries from the HLD\n| client state | zustand |\n", encoding="utf-8")
        self.assertEqual(run(root, "--lld", "lld.md"), 0)


if __name__ == "__main__":
    unittest.main()
