"""
@file    test_skill.py
@module  create-test-data
@description Tests of the skill: guard refuses outside test, dry run finds every contract operation, the check names broken
             rules, the sample generator writes a manifest, and no client or project name is inside the skill.
@usage   python -I test_skill.py
"""
import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
CONTRACT = {"openapi": "3.0.3", "paths": {"/v1/units": {"post": {"x-contract-id": "X-1"}, "get": {"x-contract-id": "X-2"}}}}


def data(**over):
    d = {"version": "0.1", "environmentGuard": {"variable": "APP_ENV", "allowed": ["test"]},
         "api": {"contract": "c.json", "baseUrlVariable": "BASE"}, "testPasswordPrefix": "TEST-", "unitKinds": ["unit"],
         "sets": [{"id": "D1", "name": "n", "purpose": "p", "owner": "o", "usedBy": ["TC-1"], "build": "seed", "entities": [
             {"kind": "unit", "key": "u1", "operation": "X-1", "body": {"name": "a"}, "find": {"operation": "X-2", "match": "name"}},
             {"kind": "unit", "key": "u2", "operation": "X-1", "body": {"name": "b"}, "password": "TEST-x"}]}]}
    d.update(over)
    return d


def run(script, *args, env=None):
    e = dict(os.environ)
    e.pop("APP_ENV", None)
    e.update(env or {})
    return subprocess.run([sys.executable, "-I", str(HERE / script), *args], capture_output=True, text=True, encoding="utf-8", env=e)


class Skill(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        (self.dir / "c.json").write_text(json.dumps(CONTRACT), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, d):
        p = self.dir / "datasets.json"
        p.write_text(json.dumps(d), encoding="utf-8")
        return str(p)

    def test_the_skill_names_no_client_or_project(self):
        bad = ["kchsl", "pdf intelligence", "deepmindz", "indiapotash", "facedetection"]
        for f in SKILL.rglob("*"):
            if f.is_file() and f.suffix in (".md", ".py", ".json") and "archive" not in f.parts and f.name != "test_skill.py":
                t = f.read_text(encoding="utf-8", errors="ignore").lower()
                for w in bad:
                    self.assertNotIn(w, t, f"{w} in {f}")

    def test_seed_refuses_outside_the_allowed_environment(self):
        r = run("seed_test_data.py", "--data", self.write(data()))
        self.assertIn("refused", r.stdout + r.stderr)
        r2 = run("seed_test_data.py", "--data", self.write(data()), env={"APP_ENV": "production"})
        self.assertIn("refused", r2.stdout + r2.stderr)

    def test_dry_run_plans_every_item_and_needs_no_server(self):
        r = run("seed_test_data.py", "--data", self.write(data()), "--dry-run")
        self.assertIn("RESULT: PASS", r.stdout, r.stdout + r.stderr)
        self.assertIn("unit 2", r.stdout)

    def test_dry_run_names_a_contract_operation_that_does_not_exist(self):
        d = data()
        d["sets"][0]["entities"][0]["operation"] = "X-9"
        r = run("seed_test_data.py", "--data", self.write(d), "--dry-run")
        self.assertIn("RESULT: FAIL", r.stdout)
        self.assertIn("X-9", r.stderr)

    def test_check_passes_good_data_and_names_each_broken_rule(self):
        ok = run("check_test_data.py", "--data", self.write(data()), "--min-units", "2")
        self.assertIn("RESULT: PASS", ok.stdout, ok.stdout + ok.stderr)
        d = data(environmentGuard={"variable": "APP_ENV", "allowed": ["test", "production"]})
        d["sets"][0]["entities"][1]["password"] = "Secret1"
        d["sets"][0]["entities"][1]["email"] = "real@gmail.com"
        d["sets"][0]["usedBy"] = []
        r = run("check_test_data.py", "--data", self.write(d))
        for rule in ("D1", "D4", "D7", "D8"):
            self.assertIn(rule, r.stderr, r.stderr)
        self.assertIn("RESULT: FAIL", r.stdout)

    def test_check_wants_at_least_the_minimum_number_of_units(self):
        r = run("check_test_data.py", "--data", self.write(data()), "--min-units", "3")
        self.assertIn("D9", r.stderr)

    def test_sample_generator_writes_files_and_a_manifest(self):
        try:
            import pymupdf  # noqa: F401
        except ImportError:
            self.skipTest("PyMuPDF not installed")
        out = self.dir / "s"
        r = run("make_sample_pdfs.py", "--out", str(out))
        self.assertIn("RESULT: PASS", r.stdout, r.stdout + r.stderr)
        m = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
        kinds = {f["kind"] for f in m["files"]}
        self.assertTrue({"native_text", "scanned", "password", "corrupt", "wrong_type"} <= kinds)
        self.assertFalse((out / "eicar-test.pdf").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
