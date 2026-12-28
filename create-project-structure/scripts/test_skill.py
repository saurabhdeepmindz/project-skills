"""
test_skill.py - tests of the generic skill create-project-structure.

Run:  python -I test_skill.py
Optional, on a real project:  python -I test_skill.py --project <folder that holds the frontend and backend folders>
      (read-only: runs the two checkers with the project's own configuration and expects 0 violations)

v1.5 cases (class Shapes): back end first with no front end, front end added later, runtime presets (vision, documents, llm), v1.4 runtime keys still work, root scaffold.
v1.4 cases: a second router in a module, app kinds, libraries not listed twice, component areas option.
Cases (Python profile in BlankPython: init, items, refused requests, every back-end rule named, cycles, allow-list): (1) no client name inside the skill; (2) a blank sample project gets the checkers, the configuration and the npm scripts, and items
made by the skill pass the checkers; (3) a request that breaks a rule is refused with the rule number and nothing is written; (4) the checkers
name a broken rule; (5) nothing that exists is overwritten.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
INIT = SKILL / "scripts" / "init_structure.py"
NEW = SKILL / "scripts" / "new_item.py"
PROJECT = None


def py(script: Path, *args: str):
    if script == INIT and "--source-root" not in args:        # the older tests build the pre-v1.7 layout (code at the project root)
        args = (*args, "--source-root", ".")
    return subprocess.run([sys.executable, "-I", str(script), *args], capture_output=True, text=True, encoding="utf-8")


def blank_project(root: Path) -> None:
    (root / "frontend/src/features").mkdir(parents=True)
    (root / "backend/libs/common/src").mkdir(parents=True)
    (root / "backend/libs/common/src/index.ts").write_text("export {};\n", encoding="utf-8")
    (root / "backend/libs/common/src/module.ts").write_text("export {};\n", encoding="utf-8")
    (root / "backend/apps/main-api/src/controllers").mkdir(parents=True)
    (root / "frontend/package.json").write_text(json.dumps({"scripts": {"lint": "eslint ."}}, indent=2), encoding="utf-8")
    (root / "backend/package.json").write_text(json.dumps({"scripts": {"lint": "eslint ."}}, indent=2), encoding="utf-8")
    (root / ".gitignore").write_text("node_modules/\ndist/\n.next/\n.env\n.env.*\n*.tsbuildinfo\n__pycache__/\n.pytest_cache/\nstorybook-static/\ntest-results/\n", encoding="utf-8")


class NoClientName(unittest.TestCase):
    def test_the_skill_names_no_client_or_project(self):
        import re

        banned = [r"\b" + "I" + "PL" + r"\b", "Deep" + "mindz", "Indian " + "Potash", r"\b" + "A" + "MS" + r"\b", "ams-" + "apis", "saur" + "abh"]
        hits = []
        for f in SKILL.rglob("*"):
            if f.is_file() and f.suffix in {".py", ".md", ".json", ".mjs", ".js", ".mts"} and "archive" not in f.parts and f.name != "test_skill.py":
                text = f.read_text(encoding="utf-8", errors="ignore")
                hits += [f"{f.relative_to(SKILL)}: {b}" for b in banned if re.search(b, text, flags=re.I if b[0] != "\\" else 0)]
        self.assertEqual(hits, [])


class Blank(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "proj"
        blank_project(self.root)
        self.init = py(INIT, "--root", str(self.root))

    def tearDown(self):
        self.tmp.cleanup()

    def test_init_installs_checkers_config_and_scripts(self):
        self.assertIn("RESULT: PASS", self.init.stdout, self.init.stdout + self.init.stderr)
        for rel in ["frontend/scripts/check-structure.mjs", "frontend/structure.config.json", "frontend/structure-allowlist.json", "backend/scripts/check-structure.cjs", "backend/structure.config.json", "backend/structure-allowlist.json", "structure.profile.json"]:
            self.assertTrue((self.root / rel).exists(), rel)
        fe = json.loads((self.root / "frontend/package.json").read_text(encoding="utf-8"))
        self.assertIn("lint:structure", fe["scripts"])
        self.assertIn("check-structure", fe["scripts"]["lint"])

    def test_init_never_overwrites_an_edited_config(self):
        cfg = self.root / "frontend/structure.config.json"
        cfg.write_text('{"edited": true}\n', encoding="utf-8")
        again = py(INIT, "--root", str(self.root))
        self.assertIn("kept", again.stdout)
        self.assertIn("edited", cfg.read_text(encoding="utf-8"))

    def test_items_made_by_the_skill_pass_the_checkers(self):
        for args in [("feature", "orders"), ("component", "OrderForm", "--feature", "orders"), ("component", "Chip", "--area", "ui"), ("lib", "billing", "--layer", "2"), ("controller", "invoices", "--app", "main-api", "--module", "billing")]:
            r = py(NEW, "--root", str(self.root), *args)
            self.assertIn("RESULT: PASS", r.stdout, " ".join(args) + "\n" + r.stdout + r.stderr)
        self.assertTrue((self.root / "frontend/src/features/orders/components/OrderForm/index.ts").exists())
        self.assertTrue((self.root / "backend/libs/billing/src/index.ts").exists())
        self.assertIn("billing", (self.root / "backend/structure.config.json").read_text(encoding="utf-8"))

    def test_a_request_that_breaks_a_rule_is_refused_with_the_rule(self):
        py(NEW, "--root", str(self.root), "feature", "orders")
        r = py(NEW, "--root", str(self.root), "component", "order-form", "--feature", "orders")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("F4", r.stdout + r.stderr)
        self.assertFalse((self.root / "frontend/src/features/orders/components/order-form").exists())
        r = py(NEW, "--root", str(self.root), "lib", "billing")
        self.assertIn("B3", r.stdout + r.stderr)

    def test_nothing_that_exists_is_overwritten(self):
        py(NEW, "--root", str(self.root), "feature", "orders")
        r = py(NEW, "--root", str(self.root), "feature", "orders")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("exists", (r.stdout + r.stderr).lower())

    def test_the_checkers_name_a_broken_rule(self):
        py(NEW, "--root", str(self.root), "feature", "orders")
        (self.root / "frontend/src/features/orders/components/Loose.tsx").write_text("export const L = 1;\n", encoding="utf-8")
        (self.root / "backend/apps/main-api/src/controllers/helper.ts").write_text("export {};\n", encoding="utf-8")
        fe = subprocess.run(["node", str(self.root / "frontend/scripts/check-structure.mjs"), str(self.root / "frontend")], capture_output=True, text=True, encoding="utf-8")
        be = subprocess.run(["node", str(self.root / "backend/scripts/check-structure.cjs"), str(self.root / "backend")], capture_output=True, text=True, encoding="utf-8")
        self.assertNotEqual(fe.returncode, 0)
        self.assertIn("F2", fe.stderr)
        self.assertNotEqual(be.returncode, 0)
        self.assertIn("B9", be.stderr)

    def test_f12_storybook_is_set_up_and_a_shared_component_needs_a_story(self):
        fe = self.root / "frontend"
        self.assertTrue((fe / ".storybook/main.ts").exists())
        self.assertIn("build-storybook", json.loads((fe / "package.json").read_text(encoding="utf-8"))["scripts"])
        def check():
            return subprocess.run(["node", "scripts/check-structure.mjs", "."], cwd=fe, capture_output=True, text=True, encoding="utf-8")
        made = py(NEW, "--root", str(self.root), "component", "Chip", "--area", "ui")
        self.assertIn("RESULT: PASS", made.stdout, made.stdout + made.stderr)
        story = fe / "stories/ui/Chip.stories.tsx"
        self.assertTrue(story.exists())
        self.assertEqual(check().returncode, 0, check().stderr)
        story.unlink()
        self.assertIn("F12  src/components/ui/Chip", check().stderr)
        (fe / ".storybook/main.ts").unlink()
        self.assertIn("F12  .storybook/main.ts", check().stderr)

    def test_f20_a_screen_with_a_mock_up_needs_a_comparison_and_a_story(self):
        fe = self.root / "frontend"
        def write(rel, text):
            (fe / rel).parent.mkdir(parents=True, exist_ok=True)
            (fe / rel).write_text(text, encoding="utf-8")
        def check():
            return subprocess.run(["node", "scripts/check-structure.mjs", "."], cwd=fe, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(check().returncode, 0, check().stderr)  # no page names a mock-up yet: the rule is silent
        page = "src/app/orders/page.tsx"
        write(page, "/**\n * @hf HF-ORD-01-orders.html\n */\nimport { OrdersPage } from '@/features/orders';\nexport default function P() { return <OrdersPage />; }\n")
        out = check().stderr
        self.assertIn("F20  " + page, out)
        self.assertIn("no screen comparison", out)
        self.assertIn("no story", out)
        for other in (fe / "src/app").rglob("page.tsx"):  # the other pages of the new project say that they have no mock-up
            if other != fe / page:
                other.write_text("// @hf none\n" + other.read_text(encoding="utf-8"), encoding="utf-8")
        write("tests/ux/hf-screens.ux.ts", "screen('UX-ORD-01-main', 'HF-ORD-01-orders.html', '/orders');\n")
        write("stories/screens/Orders.stories.tsx", "import { OrdersView } from '@/features/orders/components/OrdersPage';\n")
        self.assertEqual(check().returncode, 0, check().stderr)
        write("src/app/help/page.tsx", "export default function H() { return null; }\n")
        self.assertIn("F20  src/app/help/page.tsx", check().stderr)  # a page that does not say is named

    def test_f18_a_typed_page_address_is_named_when_routemap_is_set(self):
        import json
        py(NEW, "--root", str(self.root), "feature", "orders")
        cfg_path = self.root / "frontend/structure.config.json"
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        cfg["routeMap"] = {"file": "src/constants/addressMap.ts", "prefixes": ["/orders"]}
        cfg_path.write_text(json.dumps(cfg), encoding="utf-8")
        (self.root / "frontend/src/constants").mkdir(parents=True, exist_ok=True)
        (self.root / "frontend/src/constants/addressMap.ts").write_text("export const ROUTES = { orderList: '/orders/ordermanagement' };\n", encoding="utf-8")
        (self.root / "frontend/src/features/orders/hooks").mkdir(parents=True, exist_ok=True)
        (self.root / "frontend/src/features/orders/hooks/.gitkeep").unlink(missing_ok=True)
        (self.root / "frontend/src/features/orders/hooks/useGo.ts").write_text("export const go = (router: { push: (p: string) => void }) => router.push('/orders');\n", encoding="utf-8")
        fe = subprocess.run(["node", str(self.root / "frontend/scripts/check-structure.mjs"), str(self.root / "frontend")], capture_output=True, text=True, encoding="utf-8")
        self.assertNotEqual(fe.returncode, 0)
        self.assertIn("F18", fe.stderr)
        self.assertNotIn("F18  src/constants/addressMap.ts", fe.stderr)


def blank_python_project(root: Path) -> None:
    (root / "frontend/src/features").mkdir(parents=True)
    (root / "frontend/package.json").write_text(json.dumps({"scripts": {"lint": "eslint ."}}, indent=2), encoding="utf-8")
    (root / "backend/libs/common").mkdir(parents=True)
    (root / "backend/libs/common/__init__.py").write_text("", encoding="utf-8")
    (root / "backend/apps").mkdir(parents=True)
    (root / ".gitignore").write_text("node_modules/\n.next/\n.env\n.env.*\n__pycache__/\n.pytest_cache/\n.venv/\n.mypy_cache/\n.ruff_cache/\n", encoding="utf-8")


class BlankPython(unittest.TestCase):
    """Profile nextjs-fastapi: Next.js front end, Python (FastAPI) back end with apps/ and libs/ in layers."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "proj"
        blank_python_project(self.root)
        self.init = py(INIT, "--root", str(self.root), "--profile", "nextjs-fastapi", "--runtime", "vision,documents")
        self.be = self.root / "backend"

    def tearDown(self):
        self.tmp.cleanup()

    def check(self):
        return subprocess.run([sys.executable, "-I", str(self.be / "scripts/check_structure.py"), str(self.be)], capture_output=True, text=True, encoding="utf-8")

    def put(self, rel, text):
        p = self.be / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def test_init_installs_the_python_checker_and_config(self):
        self.assertIn("RESULT: PASS", self.init.stdout, self.init.stdout + self.init.stderr)
        for rel in ["backend/scripts/check_structure.py", "backend/structure.config.json", "backend/structure-allowlist.json", "backend/Makefile", "frontend/scripts/check-structure.mjs", "structure.profile.json"]:
            self.assertTrue((self.root / rel).exists(), rel)
        self.assertIn("nextjs-fastapi", (self.root / "structure.profile.json").read_text(encoding="utf-8"))

    def test_python_items_pass_the_checker(self):
        for args in [("lib", "billing", "--layer", "2"), ("app", "main_api"), ("router", "invoices", "--app", "main_api", "--module", "billing")]:
            r = py(NEW, "--root", str(self.root), *args)
            self.assertIn("RESULT: PASS", r.stdout, " ".join(args) + "\n" + r.stdout + r.stderr)
        self.assertTrue((self.be / "libs/billing/__init__.py").exists())
        self.assertTrue((self.be / "apps/main_api/routers/billing/invoices_router.py").exists())

    # ---- v1.4 ------------------------------------------------------------------------------------------------
    def test_a_second_router_in_a_module_that_has_one_is_made(self):
        py(NEW, "--root", str(self.root), "app", "main_api")
        for name in ("verify", "identify"):
            r = py(NEW, "--root", str(self.root), "router", name, "--app", "main_api", "--module", "recognition")
            self.assertIn("RESULT: PASS", r.stdout, r.stdout + r.stderr)
        self.assertTrue((self.be / "apps/main_api/routers/recognition/identify_router.py").exists())
        again = py(NEW, "--root", str(self.root), "router", "identify", "--app", "main_api", "--module", "recognition")
        self.assertIn("REFUSED", again.stdout + again.stderr)          # the same router twice is still refused

    def test_app_kinds_get_only_their_own_folders(self):
        for kind, name, folder in (("worker", "jobs_worker", "tasks"), ("scheduler", "clock", "tasks"), ("control_panel", "tools", "commands")):
            r = py(NEW, "--root", str(self.root), "app", name, "--kind", kind)
            self.assertIn("RESULT: PASS", r.stdout, r.stdout + r.stderr)
            base = self.be / "apps" / name
            self.assertTrue((base / folder).is_dir(), name)
            self.assertFalse((base / "routers").exists(), name + " must not get web folders")
        rest = py(NEW, "--root", str(self.root), "app", "web_api")
        self.assertTrue((self.be / "apps/web_api/routers").is_dir(), rest.stdout)
        bad = py(NEW, "--root", str(self.root), "app", "other", "--kind", "banana")
        self.assertIn("REFUSED", bad.stdout + bad.stderr)

    def test_libraries_listed_by_the_profile_are_not_listed_twice_and_the_top_layer_has_no_placeholder(self):
        cfg = json.loads((self.be / "structure.config.json").read_text(encoding="utf-8"))
        self.assertNotIn("core", cfg["layers"][-1])
        py(NEW, "--root", str(self.root), "lib", "cache", "--layer", "1")
        py(NEW, "--root", str(self.root), "lib", "pipeline", "--layer", "3")
        cfg = json.loads((self.be / "structure.config.json").read_text(encoding="utf-8"))
        self.assertEqual(cfg["layers"][1].count("cache"), 1)
        self.assertEqual(cfg["layers"][3], ["pipeline"])
        wrong = py(NEW, "--root", str(self.root), "lib", "database", "--layer", "2")        # listed in layer 1 by the profile
        self.assertIn("B3", wrong.stdout + wrong.stderr)
        self.assertFalse((self.be / "libs/database").exists())

    def test_component_areas_follow_the_option(self):
        tmp = tempfile.TemporaryDirectory()
        root = Path(tmp.name) / "proj2"
        blank_python_project(root)
        r = py(INIT, "--root", str(root), "--profile", "nextjs-fastapi", "--component-areas", "ui,layout,console")
        self.assertIn("RESULT: PASS", r.stdout, r.stdout + r.stderr)
        cfg = json.loads((root / "frontend/structure.config.json").read_text(encoding="utf-8"))
        self.assertEqual(cfg["componentAreas"], ["src/components/ui", "src/components/layout", "src/components/console"])
        tmp.cleanup()

    def test_a_request_that_breaks_a_rule_is_refused(self):
        r = py(NEW, "--root", str(self.root), "lib", "Billing", "--layer", "2")
        self.assertIn("B9", r.stdout + r.stderr)
        r = py(NEW, "--root", str(self.root), "lib", "billing")
        self.assertIn("B3", r.stdout + r.stderr)

    def test_the_checker_names_each_broken_rule(self):
        py(NEW, "--root", str(self.root), "lib", "billing", "--layer", "2")
        py(NEW, "--root", str(self.root), "lib", "orders", "--layer", "2")
        py(NEW, "--root", str(self.root), "app", "main_api")
        py(NEW, "--root", str(self.root), "router", "invoices", "--app", "main_api", "--module", "billing")
        self.put("libs/billing/services/pricing_service.py", "from libs.orders.services.x_service import X\nimport os\nK = os.environ['K']\n")   # B17, B12
        self.put("libs/common/up.py", "from libs.billing import Y\n")                                                                             # B3 higher layer
        self.put("libs/billing/repositories/invoice.py", "x = 1\n")                                                                                # B5 loose repository
        self.put("libs/orders/db.py", "import sqlalchemy\n")                                                                                       # B5 database tool
        self.put("libs/orders/vision.py", "import cv2\n")                                                                                          # B16
        self.put("apps/main_api/routers/billing/bad_router.py", "from libs.billing.repositories import r\nimport sqlalchemy\n")                   # B4
        self.put("apps/main_api/routers/billing/misnamed.py", "x = 1\n")                                                                           # B9
        self.put("apps/main_api/schemas/loose_schema.py", "x = 1\n")                                                                               # B8
        self.put("libs/nolayer/__init__.py", "")                                                                                                   # B3 no layer
        r = self.check()
        self.assertNotEqual(r.returncode, 0)
        for rule in ["B17", "B12", "B3", "B5", "B16", "B4", "B9", "B8"]:
            self.assertIn(rule, r.stderr, rule + "\n" + r.stderr)

    def test_a_cycle_between_libraries_is_named(self):
        py(NEW, "--root", str(self.root), "lib", "alpha", "--layer", "2")
        py(NEW, "--root", str(self.root), "lib", "beta", "--layer", "2")
        self.put("libs/alpha/a.py", "from libs.beta import X\n")
        self.put("libs/beta/b.py", "from libs.alpha import Y\n")
        self.assertIn("B3-cycle", self.check().stderr)

    def test_the_allow_list_hides_a_finding_and_a_stale_entry_fails(self):
        py(NEW, "--root", str(self.root), "lib", "billing", "--layer", "2")
        self.put("libs/billing/vision.py", "import cv2\n")
        self.put("structure-allowlist.json", json.dumps([{"rule": "B16", "key": "libs/billing/vision.py", "owner": "team", "reason": "temporary"}]))
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.put("libs/billing/vision.py", "x = 1\n")
        self.assertIn("stale", self.check().stderr)

    def test_nothing_that_exists_is_overwritten(self):
        py(NEW, "--root", str(self.root), "lib", "billing", "--layer", "2")
        r = py(NEW, "--root", str(self.root), "lib", "billing", "--layer", "2")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("exists", (r.stdout + r.stderr).lower())


def blank_backend_only(root: Path) -> None:
    (root / "backend/libs/common").mkdir(parents=True)
    (root / "backend/libs/common/__init__.py").write_text("", encoding="utf-8")
    (root / "backend/apps").mkdir(parents=True)
    (root / ".gitignore").write_text(".env\n.env.*\n__pycache__/\n.pytest_cache/\n.venv/\n.mypy_cache/\n.ruff_cache/\nnode_modules/\n", encoding="utf-8")


class Shapes(unittest.TestCase):
    """v1.5: back end and SDK first, front end later, runtime presets, root scaffold. Python profile."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "proj"
        blank_backend_only(self.root)
        self.be = self.root / "backend"

    def tearDown(self):
        self.tmp.cleanup()

    def init(self, *extra):
        return py(INIT, "--root", str(self.root), "--profile", "nextjs-fastapi", "--frontend", "none", *extra)

    def check(self):
        return subprocess.run([sys.executable, "-I", str(self.be / "scripts/check_structure.py"), str(self.be)], capture_output=True, text=True, encoding="utf-8")

    def test_back_end_first_project_has_no_front_end_files(self):
        r = self.init()
        self.assertIn("RESULT: PASS", r.stdout, r.stdout + r.stderr)
        self.assertFalse((self.root / "frontend").exists())
        prof = json.loads((self.root / "structure.profile.json").read_text(encoding="utf-8"))
        self.assertIsNone(prof["frontend"])
        self.assertEqual(prof["backend"], "backend")
        ok = py(NEW, "--root", str(self.root), "lib", "billing", "--layer", "2")
        self.assertIn("RESULT: PASS", ok.stdout, ok.stdout + ok.stderr)
        no = py(NEW, "--root", str(self.root), "feature", "orders")
        self.assertIn("REFUSED", no.stdout + no.stderr)
        self.assertIn("no front end", no.stdout + no.stderr)

    def test_the_front_end_can_be_added_later_without_touching_the_back_end(self):
        self.init("--runtime", "documents")
        cfg_before = (self.be / "structure.config.json").read_text(encoding="utf-8")
        (self.root / "frontend/src/features").mkdir(parents=True)
        (self.root / "frontend/package.json").write_text(json.dumps({"scripts": {"lint": "eslint ."}}), encoding="utf-8")
        with open(self.root / ".gitignore", "a", encoding="utf-8") as f:      # rule G4: adding a front end means ignoring its machine-made folders
            f.write(".next/\nstorybook-static/\ntest-results/\n*.tsbuildinfo\n")
        r = py(INIT, "--root", str(self.root), "--profile", "nextjs-fastapi")
        self.assertIn("RESULT: PASS", r.stdout, r.stdout + r.stderr)
        self.assertEqual(cfg_before, (self.be / "structure.config.json").read_text(encoding="utf-8"))
        prof = json.loads((self.root / "structure.profile.json").read_text(encoding="utf-8"))
        self.assertEqual(prof["frontend"], "frontend")
        self.assertTrue((self.root / "frontend/scripts/check-structure.mjs").exists())
        ok = py(NEW, "--root", str(self.root), "feature", "orders")
        self.assertIn("RESULT: PASS", ok.stdout, ok.stdout + ok.stderr)

    def test_a_project_needs_at_least_one_side(self):
        r = py(INIT, "--root", str(self.root), "--profile", "nextjs-fastapi", "--frontend", "none", "--backend", "none")
        self.assertIn("FAIL", r.stdout)

    def test_runtime_documents_isolates_pdf_and_ocr_imports(self):
        self.init("--runtime", "documents,llm")
        cfg = json.loads((self.be / "structure.config.json").read_text(encoding="utf-8"))
        self.assertIn("document_runtime", cfg["layers"][1])
        self.assertIn("llm_runtime", cfg["layers"][1])
        py(NEW, "--root", str(self.root), "lib", "extraction", "--layer", "2")
        py(NEW, "--root", str(self.root), "lib", "document_runtime", "--layer", "1")
        (self.be / "libs/extraction/reader.py").write_text("import fitz\nimport anthropic\n", encoding="utf-8")
        r = self.check()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("B16", r.stderr)
        self.assertIn("fitz", r.stderr)
        (self.be / "libs/extraction/reader.py").write_text("x = 1\n", encoding="utf-8")
        (self.be / "libs/document_runtime/pdf_reader.py").write_text("import fitz\n", encoding="utf-8")   # inside its own runtime library: allowed
        self.assertNotIn("B16", self.check().stderr)

    def test_without_a_runtime_the_rule_is_off_and_an_unknown_runtime_fails(self):
        self.init()
        py(NEW, "--root", str(self.root), "lib", "extraction", "--layer", "2")
        (self.be / "libs/extraction/reader.py").write_text("import fitz\n", encoding="utf-8")
        self.assertNotIn("B16", self.check().stderr)
        bad = py(INIT, "--root", str(self.root), "--profile", "nextjs-fastapi", "--frontend", "none", "--runtime", "banana")
        self.assertIn("unknown runtime", bad.stdout + bad.stderr)

    def test_the_v14_inference_keys_still_work(self):
        self.init()
        cfg_path = self.be / "structure.config.json"
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        cfg["inferenceLib"] = "ml_runtime"
        cfg["inferenceImports"] = ["onnxruntime", "cv2"]
        cfg["layers"][1].append("ml_runtime")
        cfg_path.write_text(json.dumps(cfg), encoding="utf-8")
        py(NEW, "--root", str(self.root), "lib", "orders", "--layer", "2")
        (self.be / "libs/orders/vision.py").write_text("import cv2\n", encoding="utf-8")
        self.assertIn("B16", self.check().stderr)

    def test_scaffold_root_makes_the_gate_files_once(self):
        r = self.init("--scaffold-root")
        self.assertIn("RESULT: PASS", r.stdout, r.stdout + r.stderr)
        for rel in ["Makefile", "scripts/check.sh", "CLAUDE.md", ".env.example", ".dockerignore"]:
            self.assertTrue((self.root / rel).exists(), rel)
        sh = (self.root / "scripts/check.sh").read_text(encoding="utf-8")
        self.assertIn("check_structure.py", sh)
        self.assertNotIn("frontend", sh)                      # back end first: no front-end steps
        (self.root / "CLAUDE.md").write_text("edited\n", encoding="utf-8")
        again = py(INIT, "--root", str(self.root), "--profile", "nextjs-fastapi", "--frontend", "none", "--scaffold-root")
        self.assertIn("kept", again.stdout)
        self.assertEqual((self.root / "CLAUDE.md").read_text(encoding="utf-8"), "edited\n")
        import shutil
        if shutil.which("bash"):
            chk = subprocess.run(["bash", "-n", "scripts/check.sh"], cwd=str(self.root), capture_output=True, text=True)
            self.assertEqual(chk.returncode, 0, chk.stderr)


class MixedProject(unittest.TestCase):
    """v1.6: a Python tree beside a Node tree, with its own root folder and no database."""

    def test_python_tree_in_its_own_folder_refuses_database_imports(self):
        with tempfile.TemporaryDirectory() as tmp:
            ai = Path(tmp) / "proj" / "ai"
            ai.mkdir(parents=True)
            (ai.parent / ".gitignore").write_text("__pycache__\n.pytest_cache\n.venv\n.env\n.mypy_cache\n.ruff_cache\nnode_modules\n", encoding="utf-8")
            r = py(INIT, "--root", str(ai), "--profile", "nextjs-fastapi", "--frontend", "none", "--backend", ".", "--no-database")
            self.assertIn("RESULT: PASS", r.stdout, r.stdout + r.stderr)
            cfg = json.loads((ai / "structure.config.json").read_text(encoding="utf-8"))
            self.assertEqual(cfg["databaseLib"], "none")
            self.assertNotIn("database", cfg["layers"][1])
            ok = py(NEW, "--root", str(ai), "lib", "ocr", "--layer", "2")
            self.assertIn("RESULT: PASS", ok.stdout, ok.stdout + ok.stderr)
            (ai / "libs/ocr/probe.py").write_text("import sqlalchemy\n", encoding="utf-8")
            bad = subprocess.run([sys.executable, "-I", str(ai / "scripts/check_structure.py"), str(ai)], capture_output=True, text=True, encoding="utf-8")
            self.assertIn("B5", bad.stdout + bad.stderr, bad.stdout + bad.stderr)

    def test_no_database_needs_the_python_profile(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "p"
            blank_project(root)
            r = py(INIT, "--root", str(root), "--no-database")
            self.assertIn("FAIL", r.stdout)


class RealProject(unittest.TestCase):
    def setUp(self):
        if not PROJECT:
            self.skipTest("pass --project <folder> to run the read-only check on a real project")

    def test_the_checkers_pass_with_the_projects_own_configuration(self):
        root = Path(PROJECT)
        fe = subprocess.run(["node", str(SKILL / "scripts/check-structure.mjs"), str(root / "frontend")], capture_output=True, text=True, encoding="utf-8")
        prof_file = root / "structure.profile.json"                     # v1.4: the back-end checker follows the project's profile
        python_be = prof_file.exists() and json.loads(prof_file.read_text(encoding="utf-8")).get("profile") == "nextjs-fastapi"
        if python_be:
            be = subprocess.run([sys.executable, "-I", str(SKILL / "scripts/check_structure.py"), str(root / "backend")], capture_output=True, text=True, encoding="utf-8")
        else:
            be = subprocess.run(["node", str(SKILL / "scripts/check-structure.js"), str(root / "backend")], capture_output=True, text=True, encoding="utf-8")
        print("\nfront end:", fe.stdout.splitlines()[0] if fe.stdout else fe.stderr, "\nback end:", (be.stdout.strip().splitlines() or [be.stderr])[-1])
        self.assertEqual(fe.returncode, 0, fe.stderr)
        self.assertEqual(be.returncode, 0, be.stderr)


class SourceRootFolder(unittest.TestCase):
    """v1.7: all source code sits in one folder, source-code by default."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.project = Path(self.tmp.name)
        (self.project / "docs").mkdir()
        (self.project / "docs/keep.md").write_text("a document\n", encoding="utf-8")
        self.code = self.project / "source-code"
        self.code.mkdir()
        blank_project(self.code)

    def tearDown(self):
        self.tmp.cleanup()

    def test_default_puts_everything_under_source_code(self):
        r = subprocess.run([sys.executable, "-I", str(INIT), "--root", str(self.project), "--scaffold-root"], capture_output=True, text=True, encoding="utf-8")
        self.assertIn("RESULT: PASS", r.stdout, r.stdout + r.stderr)
        for rel in ["source-code/structure.profile.json", "source-code/backend/scripts/check-structure.cjs", "source-code/frontend/scripts/check-structure.mjs", "source-code/Makefile"]:
            self.assertTrue((self.project / rel).exists(), rel)
        self.assertFalse((self.project / "structure.profile.json").exists())
        self.assertFalse((self.project / "backend").exists())
        self.assertEqual((self.project / "docs/keep.md").read_text(encoding="utf-8"), "a document\n")

    def test_new_items_use_the_source_code_folder_as_root(self):
        subprocess.run([sys.executable, "-I", str(INIT), "--root", str(self.project)], capture_output=True, text=True, encoding="utf-8")
        r = py(NEW, "--root", str(self.code), "feature", "orders")
        self.assertIn("RESULT: PASS", r.stdout, r.stdout + r.stderr)
        self.assertTrue((self.code / "frontend/src/features/orders").is_dir())

    def test_a_missing_source_code_folder_is_refused(self):
        empty = tempfile.TemporaryDirectory()
        r = subprocess.run([sys.executable, "-I", str(INIT), "--root", empty.name], capture_output=True, text=True, encoding="utf-8")
        self.assertIn("RESULT: FAIL", r.stdout)
        self.assertIn("source-code", r.stdout)
        empty.cleanup()


class NewNodeStarters(unittest.TestCase):
    """v1.8: the four problems found when scaffolding a project from the current Nest and Next.js starters."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.project = Path(self.tmp.name)
        self.code = self.project / "source-code"
        (self.code / "frontend/src/app").mkdir(parents=True)
        (self.code / "backend/src").mkdir(parents=True)
        (self.code / "frontend/package.json").write_text(json.dumps({"scripts": {"lint": "eslint"}}), encoding="utf-8")
        (self.code / "backend/package.json").write_text(json.dumps({"type": "module", "scripts": {"lint": "oxlint src/"}}), encoding="utf-8")
        (self.code / "frontend/src/app/page.tsx").write_text('import Image from "next/image";\nimport styles from "./page.module.css";\nexport default function Home(){return <div className={styles.page}/>}\n', encoding="utf-8")
        (self.code / "frontend/src/app/page.module.css").write_text(".page{}\n", encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(INIT), "--root", str(self.project), "--scaffold-root"], capture_output=True, text=True, encoding="utf-8")
        self.out = r.stdout + r.stderr

    def tearDown(self):
        self.tmp.cleanup()

    def test_an_es_module_back_end_gets_a_checker_that_runs(self):
        self.assertTrue((self.code / "backend/scripts/check-structure.cjs").exists())
        self.assertIn("check-structure.cjs", (self.code / "backend/package.json").read_text(encoding="utf-8"))
        r = subprocess.run(["node", str(self.code / "backend/scripts/check-structure.cjs"), str(self.code / "backend")], capture_output=True, text=True, encoding="utf-8")
        self.assertIn("PASS", r.stdout + r.stderr, r.stdout + r.stderr)

    def test_a_gitignore_is_made_when_missing_and_g4_passes(self):
        self.assertIn("storybook-static", (self.code / ".gitignore").read_text(encoding="utf-8"))
        r = subprocess.run(["node", str(self.code / "frontend/scripts/check-structure.mjs"), str(self.code / "frontend")], capture_output=True, text=True, encoding="utf-8")
        self.assertIn("PASS", r.stdout + r.stderr, r.stdout + r.stderr)

    def test_the_starter_css_module_is_removed_but_a_changed_page_is_not_touched(self):
        self.assertFalse((self.code / "frontend/src/app/page.module.css").exists())
        self.assertNotIn("module.css", (self.code / "frontend/src/app/page.tsx").read_text(encoding="utf-8"))
        (self.code / "frontend/src/app/page.module.css").write_text(".x{}\n", encoding="utf-8")
        (self.code / "frontend/src/app/page.tsx").write_text("export default function Home(){return null}\n", encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(INIT), "--root", str(self.project)], capture_output=True, text=True, encoding="utf-8")
        self.assertTrue((self.code / "frontend/src/app/page.module.css").exists())
        self.assertIn("by hand", r.stdout)

    def test_nest_apps_are_made_by_the_skill(self):
        r = py(NEW, "--root", str(self.code), "app", "customer-api")
        self.assertIn("RESULT: PASS", r.stdout, r.stdout + r.stderr)
        self.assertTrue((self.code / "backend/apps/customer-api/src/main.ts").exists())
        self.assertTrue((self.code / "backend/apps/customer-api/src/controllers").is_dir())
        w = py(NEW, "--root", str(self.code), "app", "background-worker", "--kind", "worker")
        self.assertIn("RESULT: PASS", w.stdout, w.stdout + w.stderr)
        self.assertFalse((self.code / "backend/apps/background-worker/src/controllers").exists())
        again = py(NEW, "--root", str(self.code), "app", "customer-api")
        self.assertIn("RESULT: FAIL", again.stdout)
        bad = py(NEW, "--root", str(self.code), "app", "Bad_Name")
        self.assertIn("RESULT: FAIL", bad.stdout)


if __name__ == "__main__":
    if "--project" in sys.argv:
        i = sys.argv.index("--project")
        PROJECT = sys.argv[i + 1]
        del sys.argv[i : i + 2]
    unittest.main(verbosity=2)
