#!/usr/bin/env python3
"""
init_structure.py - install the structure checkers and their configuration into a project (client-agnostic).

Usage:
    python -I init_structure.py --root <project folder> [--profile nextjs-nestjs | nextjs-fastapi]
        [--frontend frontend|none] [--backend backend|none] [--author "Team name"]
        [--runtime vision,documents,llm] [--scaffold-root] [--component-areas ui,layout] [--source-root source-code|.] [--update]

Where the code lives (v1.7): ALL source code (frontend, backend, Python services, container, pipeline and gate files) sits in one folder,
`<root>/source-code/` by default; documents, to-do and site files stay outside it. `--root` is the project folder, `--source-root`
names the code folder (default source-code; `.` keeps the old layout with the code at the project root). Every later command
(new_item.py, the checkers, make check) uses `<project>/source-code` as its root. The folders named by --frontend/--backend/--root of
the Python tree must already exist inside it.

Project shapes (v1.5):
  full stack from day 1   --frontend frontend --backend backend            (default)
  back end and SDK first  --frontend none                                  (no front-end files are made)
  add the front end later run init again with --frontend frontend          (the profile file is updated; nothing else is touched)
  front end only         --backend none

What it does (nothing that exists is overwritten; --update replaces only the checker scripts):
  1. <frontend>/scripts/check-structure.mjs (+ .d.mts) and the back-end checker (check-structure.cjs, or check_structure.py for nextjs-fastapi)
  2. structure.config.json and an empty structure-allowlist.json in each side (the rules as data)
  3. package.json of each side: a script "lint:structure"; the existing "lint" script gets the check appended
  4. <root>/structure.profile.json (folder names, shape, author; read by new_item.py)
  5. --runtime (Python profile): the runtime library of each kind (for example ml_runtime, document_runtime, llm_runtime) is put in the
     technical layer and the modules only it may import are written to "runtimes" of the back-end configuration (rule B16)
  7. front end: .storybook/, the storybook scripts and the npm install command to run (rule F12, v1.9)
  6. --scaffold-root: Makefile (make check), scripts/check.sh, CLAUDE.md, .env.example, .dockerignore at the project root, only if missing
Prints RESULT: PASS or RESULT: FAIL.
"""
import argparse
import json
import shutil
import stat
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]


def copy(src: Path, dst: Path, update: bool = False):
    if dst.exists() and not update:
        print(f"  kept     {dst}")
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    existed = dst.exists()
    shutil.copyfile(src, dst)
    print(f"  {'updated ' if existed else 'created '} {dst}")


def write_new(dst: Path, text: str, executable: bool = False):
    if dst.exists():
        print(f"  kept     {dst}")
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(text, encoding="utf-8", newline="\n")
    if executable:
        dst.chmod(dst.stat().st_mode | stat.S_IXUSR)
    print(f"  created  {dst}")


NODE_CHECKER = "check-structure.cjs"   # v1.8: always .cjs, so it runs in a CommonJS and in an ES-module project ("type": "module", the default of new Nest starters)


def node_checker_name(be: Path) -> str:
    """An older project that already has check-structure.js and is not an ES-module project keeps it; everything else gets .cjs."""
    old = be / "scripts" / "check-structure.js"
    pkg = be / "package.json"
    module = False
    if pkg.exists():
        try:
            module = json.loads(pkg.read_text(encoding="utf-8")).get("type") == "module"
        except ValueError:
            module = False
    return "check-structure.js" if old.exists() and not module else NODE_CHECKER


GITIGNORE_LINES = ["node_modules", "dist", ".next", "storybook-static", "test-results", "coverage", "*.tsbuildinfo", ".env", ".env.*", "!.env.example",
                   "__pycache__", ".pytest_cache", ".venv", ".mypy_cache", ".ruff_cache"]


def ensure_gitignore(root: Path):
    """v1.8: rule G4 needs an ignore file that names the machine-made folders; a new project has none. Existing files are never changed."""
    dst = root / ".gitignore"
    if dst.exists():
        print(f"  kept     {dst}")
        return
    dst.write_text("\n".join(GITIGNORE_LINES) + "\n", encoding="utf-8", newline="\n")
    print(f"  created  {dst}")


STARTER_MARKERS = ("next/image", "page.module.css")


def clean_next_starter(fe: Path):
    """v1.8: create-next-app writes src/app/page.module.css and a demo home page that uses it; rule F11 forbids CSS modules.
    Only an untouched starter page (it imports page.module.css and next/image) is replaced by a plain placeholder."""
    page, css = fe / "src/app/page.tsx", fe / "src/app/page.module.css"
    if not (page.exists() and css.exists()):
        return
    text = page.read_text(encoding="utf-8")
    if not all(m in text for m in STARTER_MARKERS):
        print(f"  note     {css} exists but {page} is not the starter page: remove the CSS module by hand (rule F11)")
        return
    page.write_text("// Placeholder home page (the create-next-app demo page was removed: rule F11 forbids CSS modules).\n"
                    "// Page addresses are added feature by feature and listed in src/constants/addressMap.ts.\n"
                    "export default function Home() {\n  return <main><h1>Home</h1></main>;\n}\n", encoding="utf-8", newline="\n")
    css.unlink()
    print(f"  cleaned  starter page and {css.name} removed (rule F11)")


STORYBOOK_PACKAGES = "storybook @storybook/nextjs-vite @storybook/addon-docs @storybook/addon-a11y vite"

STORYBOOK_MAIN = """// Storybook, the catalogue of screen pieces (rule F12). Set up with the project, not after the screens.
import type { StorybookConfig } from '@storybook/nextjs-vite';

const config: StorybookConfig = {
  stories: ['../stories/**/*.stories.@(ts|tsx)', '../src/**/*.stories.@(ts|tsx)'],
  addons: ['@storybook/addon-docs', '@storybook/addon-a11y'],
  framework: '@storybook/nextjs-vite',
  core: { disableTelemetry: true },
};

export default config;
"""


def setup_storybook(fe: Path):
    """v1.9, rule F12: the configuration, the two npm scripts and the lint ignore. Nothing that exists is overwritten.
    The packages are installed by the person (this script uses no network); the command is printed."""
    write_new(fe / ".storybook" / "main.ts", STORYBOOK_MAIN)
    css = "import '../src/app/globals.css';\n" if (fe / "src/app/globals.css").exists() else "// Import the application's global style file here, so that stories look like the app.\n"
    write_new(fe / ".storybook" / "preview.tsx", "import type { Preview } from '@storybook/nextjs-vite';\n" + css
              + "\nconst preview: Preview = { parameters: { nextjs: { appDirectory: true }, a11y: { test: 'todo' } } };\n\nexport default preview;\n")
    package = fe / "package.json"
    if package.exists():
        data = json.loads(package.read_text(encoding="utf-8"))
        scripts = data.setdefault("scripts", {})
        scripts.setdefault("storybook", "storybook dev -p 6006")
        scripts.setdefault("build-storybook", "storybook build")
        package.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        if "storybook" not in data.get("devDependencies", {}):
            print(f"  NEXT     in {fe}: npm install -D {STORYBOOK_PACKAGES}   then: npm run build-storybook")
    else:
        print(f"  note     no package.json in {fe}: add the storybook and build-storybook scripts by hand")
    lint = fe / "eslint.config.mjs"
    if lint.exists():
        text = lint.read_text(encoding="utf-8")
        if "storybook-static" not in text and '"build/**",' in text:
            lint.write_text(text.replace('"build/**",', '"build/**",\n    "storybook-static/**",'), encoding="utf-8", newline="\n")
            print(f"  updated  {lint}: storybook-static is not linted")


def wire(package: Path, command: str):
    if not package.exists():
        print(f"  no package.json at {package}: add the script \"lint:structure\": \"{command}\" by hand")
        return
    data = json.loads(package.read_text(encoding="utf-8"))
    scripts = data.setdefault("scripts", {})
    scripts.setdefault("lint:structure", command)
    lint = scripts.get("lint")
    if lint and "check-structure" not in lint:
        scripts["lint"] = f"{lint} && {command}"
    package.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"  scripts  {package}: lint:structure, lint")


def add_runtimes(cfg_path: Path, kinds: list):
    presets = json.loads((SKILL / "profiles" / "runtimes.json").read_text(encoding="utf-8"))
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    runtimes = cfg.setdefault("runtimes", [])
    for k in kinds:
        if k not in presets or k.startswith("_"):
            sys.exit(f"RESULT: FAIL (unknown runtime '{k}'; known: {', '.join(x for x in presets if not x.startswith('_'))})")
        rt = presets[k]
        if any(r.get("lib") == rt["lib"] for r in runtimes):
            print(f"  kept     runtime {rt['lib']}")
            continue
        runtimes.append({"lib": rt["lib"], "imports": rt["imports"]})
        tech = cfg["layers"][1]
        if rt["lib"] not in tech:
            tech.append(rt["lib"])
        print(f"  runtime  {rt['lib']} (layer 1): {', '.join(rt['imports'])}")
    cfg_path.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")


# ---------- project root files (--scaffold-root) ----------
def check_sh(fe, be, python_be, has_fe, has_be) -> str:
    out = ['#!/usr/bin/env bash', '# One gate for the whole project: run before saying a task is done.',
           '# Each step runs only if its tool or script exists, so the gate works from day one and grows with the project.',
           'cd "$(dirname "$0")/.." || exit 1', 'FAIL=0',
           'step() { echo "== $1"; shift; "$@" || { echo "FAILED: $1"; FAIL=1; }; }',
           'have() { command -v "$1" >/dev/null 2>&1; }', '']
    if has_be and python_be:
        out += [f'[ -f {be}/scripts/check_structure.py ] && step "structure (back end)" python {be}/scripts/check_structure.py {be}',
                f'have ruff && [ -d {be} ] && step "lint (ruff)" bash -c "cd {be} && ruff check ."',
                f'have mypy && [ -f {be}/pyproject.toml ] && step "types (mypy)" bash -c "cd {be} && mypy ."',
                f'have pytest && [ -d {be} ] && step "tests (pytest)" bash -c "cd {be} && python -m pytest -q"']
    elif has_be:
        out += [f'[ -f {be}/package.json ] && step "structure and lint (back end)" bash -c "cd {be} && npm run lint --if-present"',
                f'[ -f {be}/package.json ] && step "tests (back end)" bash -c "cd {be} && npm test --if-present"']
    if has_fe:
        out += [f'[ -f {fe}/package.json ] && step "structure and lint (front end)" bash -c "cd {fe} && npm run lint --if-present"',
                f'[ -f {fe}/package.json ] && step "types (front end)" bash -c "cd {fe} && npm run typecheck --if-present"',
                f'[ -f {fe}/package.json ] && step "tests (front end)" bash -c "cd {fe} && npm test --if-present"',
                f'[ -f {fe}/package.json ] && step "Storybook build (front end)" bash -c "cd {fe} && npm run build-storybook --if-present"']
    out += ['', '[ -f .gitleaks.toml ] && have gitleaks && step "secret scan" gitleaks detect --no-banner',
            'if [ "$FAIL" -ne 0 ]; then echo "RESULT: FAIL"; exit 1; fi', 'echo "RESULT: PASS"', '']
    return "\n".join(out)


def claude_md(fe, be, has_fe, has_be) -> str:
    parts = ["# <PROJECT NAME>: read first", "",
             "Fill in the angle-bracket parts. Keep this file short; it is read at the start of every session.", "",
             "**Service map** (what runs, who calls it):"]
    if has_be:
        parts.append(f"- `{be}/apps/<app>`: <what it serves and who signs in to it>")
    if has_fe:
        parts.append(f"- `{fe}/`: <the user interface and its roles>")
    parts += ["", "**Gate:** `make check` runs every check (structure, lint, types, tests, secret scan). Run it before saying done.", "",
              "**Rules:** libraries are reached only through their `__init__.py` (or `index.ts`); dependencies run downward through the layers; "
              "routers (controllers) are thin; settings only from `config/`; no secrets in source or images (`.env.example` only).", "",
              "**Contract files to read first:** `docs/openapi/` (if the project has an API), the FRD and HLD under `docs/`.", "",
              "**Structure:** `structure.profile.json` at the root; new files go where `create-project-structure` puts them.", ""]
    return "\n".join(parts)


def scaffold_root(root: Path, fe: str, be: str, python_be: bool, has_fe: bool, has_be: bool):
    write_new(root / "scripts" / "check.sh", check_sh(fe, be, python_be, has_fe, has_be), executable=True)
    write_new(root / "Makefile", "# Thin shortcuts; the work is in scripts/\n.PHONY: check\ncheck:\n\tbash scripts/check.sh\n")
    write_new(root / "CLAUDE.md", claude_md(fe, be, has_fe, has_be))
    write_new(root / ".env.example", "# Copy to .env (never commit .env). One line per setting, with a safe example value.\n")
    write_new(root / ".dockerignore", ".env\n.env.*\n!.env.example\n.git\nnode_modules\n__pycache__\n.venv\n.mypy_cache\n.ruff_cache\n.pytest_cache\n"
                                      "test-results\n*.tsbuildinfo\n.next\ndist\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--profile", default="nextjs-nestjs")
    ap.add_argument("--frontend", default="frontend", help="folder name, or none for a back-end-first project")
    ap.add_argument("--backend", default="backend", help="folder name, or none for a front-end-only project")
    ap.add_argument("--author", default="Project team")
    ap.add_argument("--runtime", default="", help="Python profile: comma list of runtime kinds (vision, documents, llm; see profiles/runtimes.json)")
    ap.add_argument("--no-database", action="store_true", help="Python profile: this Python tree never touches the database (it calls another service); no database library, and every database import is refused (B5)")
    ap.add_argument("--scaffold-root", action="store_true", help="make Makefile, scripts/check.sh, CLAUDE.md, .env.example, .dockerignore if missing")
    ap.add_argument("--component-areas", default="", help="comma list of areas under src/components (default: the profile list ui,layout,common)")
    ap.add_argument("--source-root", default="source-code", help="folder of the project that holds all source code (default source-code; . = the project folder itself, the pre-v1.7 layout)")
    ap.add_argument("--update", action="store_true", help="replace the checker scripts with the skill's version")
    a = ap.parse_args()
    root = Path(a.root) / a.source_root if a.source_root not in (".", "") else Path(a.root)
    if not root.is_dir():
        print(f"RESULT: FAIL ({root} is not a folder; create the source code folder first, or pass --source-root .)")
        return 1
    profile = SKILL / "profiles" / a.profile
    if not profile.is_dir():
        print(f"RESULT: FAIL (no profile {a.profile} in {SKILL / 'profiles'})")
        return 1
    has_fe, has_be = a.frontend.lower() != "none", a.backend.lower() != "none"
    if not has_fe and not has_be:
        print("RESULT: FAIL (a project needs a front end, a back end, or both)")
        return 1
    fe, be = root / a.frontend, root / a.backend
    for ok, folder in ((has_fe, fe), (has_be, be)):
        if ok and not folder.is_dir():
            print(f"RESULT: FAIL ({folder} is not a folder; use --frontend and --backend, or none for a side the project does not have yet)")
            return 1
    python_be = a.profile == "nextjs-fastapi"
    if a.no_database and not (python_be and has_be):
        print("RESULT: FAIL (--no-database needs the Python profile nextjs-fastapi and a back end)")
        return 1
    if a.runtime and not (python_be and has_be):
        print("RESULT: FAIL (--runtime needs the Python profile nextjs-fastapi and a back end)")
        return 1
    if has_fe:
        copy(SKILL / "scripts/check-structure.mjs", fe / "scripts/check-structure.mjs", a.update)
        copy(SKILL / "scripts/check-structure.d.mts", fe / "scripts/check-structure.d.mts", a.update)
        copy(profile / "frontend.structure.config.json", fe / "structure.config.json")
        if a.component_areas:                         # v1.4: the areas follow the project, not the profile
            cfg_path = fe / "structure.config.json"
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            cfg["componentAreas"] = [f"src/components/{x.strip()}" for x in a.component_areas.split(",") if x.strip()]
            cfg_path.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
            print(f"  areas    {cfg['componentAreas']}")
        allow = fe / "structure-allowlist.json"
        if not allow.exists():
            allow.write_text("[]\n", encoding="utf-8")
            print(f"  created  {allow}")
        wire(fe / "package.json", "node scripts/check-structure.mjs .")
        clean_next_starter(fe)
        setup_storybook(fe)
    if has_be:
        if python_be:
            copy(SKILL / "scripts/check_structure.py", be / "scripts/check_structure.py", a.update)
        else:
            node_name = node_checker_name(be)
            copy(SKILL / "scripts/check-structure.js", be / "scripts" / node_name, a.update)
        fresh = not (be / "structure.config.json").exists()
        copy(profile / "backend.structure.config.json", be / "structure.config.json")
        if a.runtime:
            add_runtimes(be / "structure.config.json", [x.strip() for x in a.runtime.split(",") if x.strip()])
        elif python_be and fresh:
            print("  note     no --runtime given: rule B16 is off until a runtime library is named (init again with --runtime documents, vision or llm)")
        if a.no_database:                                   # v1.6: a Python tree that has no database of its own
            cfg_path = be / "structure.config.json"
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            cfg["databaseLib"] = "none"
            cfg["layers"][1] = [x for x in cfg["layers"][1] if x not in ("database", "audit")]
            cfg_path.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
            print("  no-database  no database library; database imports are refused everywhere (B5)")
        allow = be / "structure-allowlist.json"
        if not allow.exists():
            allow.write_text("[]\n", encoding="utf-8")
            print(f"  created  {allow}")
        if python_be:
            mk = be / "Makefile"
            if not mk.exists():
                mk.write_text("lint-structure:\n\tpython scripts/check_structure.py .\n\n.PHONY: lint-structure\n", encoding="utf-8")
                print(f"  created  {mk} (target lint-structure)")
            else:
                print(f"  kept     {mk}: add the target lint-structure: python scripts/check_structure.py .")
        else:
            wire(be / "package.json", f"node scripts/{node_name} .")
    ensure_gitignore(root)
    prof = root / "structure.profile.json"
    fe_name = a.frontend if has_fe else None
    be_name = a.backend if has_be else None
    if not prof.exists():
        data = json.loads((profile / "structure.profile.json").read_text(encoding="utf-8"))
        data.update({"profile": a.profile, "frontend": fe_name, "backend": be_name, "author": a.author})
        prof.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        print(f"  created  {prof}")
    else:
        data = json.loads(prof.read_text(encoding="utf-8"))
        changed = []
        for key, val in (("frontend", fe_name), ("backend", be_name)):
            if data.get(key) is None and val is not None:      # a side added later; a side already named is never changed
                data[key] = val
                changed.append(key)
        if changed:
            prof.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
            print(f"  updated  {prof}: {', '.join(changed)} added")
        else:
            print(f"  kept     {prof}")
    if a.scaffold_root:
        data = json.loads(prof.read_text(encoding="utf-8"))
        scaffold_root(root, data.get("frontend") or "frontend", data.get("backend") or "backend", python_be,
                      bool(data.get("frontend")), bool(data.get("backend")))
    print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
