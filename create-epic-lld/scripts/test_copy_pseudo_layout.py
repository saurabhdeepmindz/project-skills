"""
test_copy_pseudo_layout.py - tests of the --layout option of copy_pseudo.py (client-agnostic).

Run:  python -I test_copy_pseudo_layout.py
Makes a small LLD folder with pseudo-code in a temporary place, copies one story with each layout and checks the result.
"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("copy_pseudo.py")
HEADER = """/**
 * @file    {name}
 * @module  Demo
 *
 * @story          US-DEMO-001
 * @subtask        ST-DEMO-001-FE-01
 * @lld            LLD-EPIC-DEMO-01 v0.1 6.1
 * @lld-file       docs/modules/DEMO/lld/EPIC-DEMO-01/LLD-EPIC-DEMO-01-Demo-v0.1.md
 * @pseudo-source  docs/modules/DEMO/lld/EPIC-DEMO-01/pseudo-code/{path}
 * @lld-synced     v0.1
 * @status         pseudo
 */
"""


def make(root: Path, files: dict) -> None:
    lld = root / "docs/modules/DEMO/lld/EPIC-DEMO-01"
    lld.mkdir(parents=True)
    (lld / "LLD-EPIC-DEMO-01-Demo-v0.1.md").write_text("# LLD\nUS-DEMO-001 ST-DEMO-001-FE-01\n", encoding="utf-8")
    for rel, body in files.items():
        p = lld / "pseudo-code" / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(HEADER.format(name=p.name, path=rel) + body, encoding="utf-8")


def run(root: Path, target: Path, *extra: str):
    return subprocess.run([sys.executable, "-I", str(SCRIPT), "--docs-root", str(root), "--lld-dir", "docs/modules/DEMO/lld/EPIC-DEMO-01", "--story", "US-DEMO-001", "--target", str(target), *extra], capture_output=True, text=True, encoding="utf-8")


FILES = {
    "src/features/demo/components/DemoPage.tsx": "import { Part } from './Part';\nimport { useDemo } from '../hooks/useDemo';\nimport { x } from '@/lib/x';\nexport const DemoPage = () => null;\n",
    "src/features/demo/components/Part.tsx": "export const Part = () => null;\n",
    "src/features/demo/hooks/useDemo.ts": "export const useDemo = () => 1;\n",
    "src/components/ui/Chip.tsx": "import { cn } from '../../lib/utils';\nexport const Chip = () => null;\n",
    "apps/main-api/src/controllers/orders.controller.ts": "import { CreateOrderDto } from '../dtos/orders/create-order.dto';\nexport class OrdersController {}\n",
    "apps/main-api/src/controllers/order-import.controller.ts": "import { ImportDto } from '../dtos/orders/import.dto';\nexport class OrderImportController {}\n",
}


class Layout(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "docs-root"
        self.target = Path(self.tmp.name) / "target"
        make(self.root, FILES)

    def tearDown(self):
        self.tmp.cleanup()

    def test_flat_is_unchanged(self):
        r = run(self.root, self.target)
        self.assertIn("RESULT: PASS", r.stdout, r.stdout + r.stderr)
        self.assertTrue((self.target / "src/features/demo/components/DemoPage.tsx").exists())
        self.assertFalse((self.target / "src/features/demo/components/DemoPage").exists())

    def test_nested_makes_one_folder_per_component_with_index(self):
        r = run(self.root, self.target, "--layout", "nested", "--controller-module", "orders=orders", "--controller-module", "order-import=orders")
        self.assertIn("RESULT: PASS", r.stdout, r.stdout + r.stderr)
        page = self.target / "src/features/demo/components/DemoPage/DemoPage.tsx"
        self.assertTrue(page.exists(), r.stdout)
        text = page.read_text(encoding="utf-8")
        self.assertIn("from '../Part'", text)
        self.assertIn("from '../../hooks/useDemo'", text)
        self.assertIn("from '@/lib/x'", text)
        index = (self.target / "src/features/demo/components/DemoPage/index.ts").read_text(encoding="utf-8")
        self.assertIn("export * from './DemoPage';", index)
        for tag in ("@story", "@subtask", "@lld ", "@lld-file", "@pseudo-source", "@lld-synced", "@status"):
            self.assertIn(tag, index)
        self.assertIn("@pseudo-source  docs/modules/DEMO/lld/EPIC-DEMO-01/pseudo-code/src/features/demo/components/DemoPage.tsx", text)
        self.assertTrue((self.target / "src/features/demo/hooks/useDemo.ts").exists())
        chip = (self.target / "src/components/ui/Chip/Chip.tsx").read_text(encoding="utf-8")
        self.assertIn("from '../../../lib/utils'", chip)

    def test_nested_refuses_a_loose_file_in_a_feature_root(self):
        make(Path(self.tmp.name) / "second", {"src/features/demo/landing.map.ts": "export const a = 1;\n"})
        r = run(Path(self.tmp.name) / "second", self.target, "--layout", "nested")
        self.assertIn("F14", r.stdout)
        self.assertIn("RESULT: REVIEW", r.stdout)
        self.assertFalse((self.target / "src/features/demo/landing.map.ts").exists())

    def test_nested_groups_a_controller_by_module_and_fixes_its_imports(self):
        r = run(self.root, self.target, "--layout", "nested", "--controller-module", "orders=orders", "--controller-module", "order-import=orders")
        self.assertIn("RESULT: PASS", r.stdout, r.stdout + r.stderr)
        one = self.target / "apps/main-api/src/controllers/orders/orders.controller.ts"
        two = self.target / "apps/main-api/src/controllers/orders/order-import.controller.ts"
        self.assertTrue(one.exists() and two.exists(), r.stdout)
        self.assertIn("from '../../dtos/orders/create-order.dto'", one.read_text(encoding="utf-8"))
        self.assertFalse((self.target / "apps/main-api/src/controllers/orders.controller.ts").exists())

    def test_nested_refuses_a_controller_with_no_module(self):
        r = run(self.root, self.target, "--layout", "nested", "--controller-module", "orders=orders")
        self.assertIn("B15", r.stdout)
        self.assertIn("RESULT: REVIEW", r.stdout)
        self.assertFalse((self.target / "apps/main-api/src/controllers/order-import.controller.ts").exists())

    def test_flat_leaves_a_controller_where_it_is(self):
        r = run(self.root, self.target)
        self.assertIn("RESULT: PASS", r.stdout, r.stdout + r.stderr)
        self.assertTrue((self.target / "apps/main-api/src/controllers/orders.controller.ts").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
