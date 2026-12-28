#!/usr/bin/env python3
"""
new_item.py - create a feature, a component, a library or a controller in the right place, then run the structure checker (client-agnostic).

Usage:
    python -I new_item.py --root <project folder> feature <name>
    python -I new_item.py --root <project folder> component <Name> (--feature <feature> | --area <area>)
    python -I new_item.py --root <project folder> lib <name> --layer <index of the layer in <backend>/structure.config.json>
    python -I new_item.py --root <project folder> controller <name> --app <app> --module <module>
  Python back end (profile nextjs-fastapi; names are snake_case):
    python -I new_item.py --root <project folder> lib billing --layer 2
    python -I new_item.py --root <project folder> router invoices --app main_api --module billing
    python -I new_item.py --root <project folder> app worker

The folder names (frontend, backend) and the author come from <root>/structure.profile.json (made by init_structure.py).
A feature has the fixed folders and an index.ts; a component has its own PascalCase folder with Name.tsx and index.ts; a library has
src/index.ts and src/module.ts and a layer; a controller is in controllers/<module>/. Nothing that exists is overwritten. A request that
breaks a rule is refused with the rule number and nothing is written. Prints RESULT: PASS or RESULT: FAIL.
"""
import argparse
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

SNAKE = re.compile(r"^[a-z][a-z0-9]*(_[a-z0-9]+)*$")
KEBAB = re.compile(r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$")
PASCAL = re.compile(r"^[A-Z][A-Za-z0-9]*$")
FEATURE_DIRS = ["components", "hooks", "services", "schemas", "types"]


def profile(root: Path) -> dict:
    p = root / "structure.profile.json"
    data = {"frontend": "frontend", "backend": "backend", "author": "Project team"}
    if p.exists():
        data.update(json.loads(p.read_text(encoding="utf-8")))
    return data


def header(file: str, module: str, description: str, author: str) -> str:
    return (
        "/**\n"
        f" * @file    {file}\n"
        f" * @module  {module}\n"
        " *\n"
        " * @description\n"
        f" * {description}\n"
        " *\n"
        f" * @author  {author}\n"
        " * @version 0.1.0\n"
        f" * @since   {date.today().isoformat()}\n"
        " *\n"
        " * @status  skeleton\n"
        " */\n"
    )


def refuse(rule: str, message: str):
    print(f"REFUSED ({rule}): {message}")
    print("RESULT: FAIL")
    sys.exit(2)


def write_new(path: Path, text: str):
    if path.exists():
        print(f"REFUSED: {path} exists; nothing is overwritten")
        print("RESULT: FAIL")
        sys.exit(2)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    print(f"  created {path}")


def pascal(name: str) -> str:
    return "".join(p.capitalize() for p in name.split("-"))


def feature(fe: Path, name: str, author: str):
    if not KEBAB.match(name):
        refuse("F13", "a feature name is lower-case with hyphens (for example orders)")
    base = fe / "src/features" / name
    if base.exists():
        refuse("exists", f"{base} exists")
    write_new(base / "index.ts", header("index.ts", pascal(name) + "Feature", f"Public exports of the {name} feature. In plain words: the only file other features may import from.", author) + "export {};\n")
    for sub in FEATURE_DIRS:
        write_new(base / sub / ".gitkeep", "")


def component(fe: Path, name: str, feat: str, area: str, author: str):
    if not PASCAL.match(name):
        refuse("F4", "a component folder is PascalCase (kebab-case names belong to URLs in src/app); rule F2: one folder per component")
    if bool(feat) == bool(area):
        refuse("F5", "say where it is used: --feature <feature> (one feature) or --area <area> (shared by two or more features)")
    base = fe / "src" / ("features/" + feat + "/components" if feat else "components/" + area)
    if feat and not (fe / "src/features" / feat).is_dir():
        refuse("F6", f"the feature {feat} does not exist: create it first with the feature command")
    d = base / name
    if d.exists():
        refuse("exists", f"{d} exists")
    module = pascal(feat or area)
    write_new(d / f"{name}.tsx", header(f"{name}.tsx", module, f"{name}. In plain words: describe what the user sees.", author) + f"\nexport function {name}() {{\n  return null;\n}}\n")
    write_new(d / "index.ts", header("index.ts", module, f"Exports the component folder. In plain words: lets other files import {name} from the folder.", author) + f"export * from './{name}';\n")
    if area:                                        # v1.9, rule F12: a shared building block comes with its story
        write_new(fe / "stories" / area / f"{name}.stories.tsx", header(f"{name}.stories.tsx", module, f"Stories of {name}: one for each state of the mock-up. Fake data only.", author)
                  + f"import type {{ Meta, StoryObj }} from '@storybook/nextjs-vite';\nimport {{ {name} }} from '@/components/{area}/{name}';\n\n"
                  + f"const meta = {{ title: '{area}/{name}', component: {name} }} satisfies Meta<typeof {name}>;\nexport default meta;\n\nexport const Default: StoryObj<typeof meta> = {{}};\n")
    gk = base / ".gitkeep"
    if gk.exists():
        gk.unlink()


def lib(be: Path, name: str, layer: int, author: str):
    if not KEBAB.match(name):
        refuse("B9", "a library name is lower-case with hyphens")
    cfg_path = be / "structure.config.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    if layer < 0 or layer >= len(cfg["layers"]):
        refuse("B3", f"give --layer, 0 to {len(cfg['layers']) - 1}: {cfg['layers']} (every library is in a layer; a new module gets a new library)")
    base = be / "libs" / name / "src"
    if base.exists():
        refuse("exists", f"{base} exists")
    camel = pascal(name)
    write_new(base / "index.ts", header("index.ts", camel, f"Public exports of the {name} library. In plain words: the only file other code imports from.", author) + "export {};\n")
    write_new(base / "module.ts", header("module.ts", camel, f"Nest module of the {name} library. In plain words: lists what the library provides and exports.", author) + f"\nimport {{ Module }} from '@nestjs/common';\n\n@Module({{}})\nexport class {camel}Module {{}}\n")
    cfg["layers"][layer].append(name)
    cfg_path.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
    print(f"  layer {layer} of {cfg_path.name} now lists {name}")


def controller(be: Path, name: str, app: str, module: str, author: str):
    if not KEBAB.match(name) or not KEBAB.match(module):
        refuse("B9", "controller and module names are lower-case with hyphens; the file is <name>.controller.ts")
    d = be / "apps" / app / "src/controllers" / module
    camel = pascal(name)
    write_new(d / f"{name}.controller.ts", header(f"{name}.controller.ts", camel, f"{camel}Controller. In plain words: the routes of {name}; thin: route, guards, one service call.", author) + f"\nimport {{ Controller }} from '@nestjs/common';\n\n@Controller('{name}')\nexport class {camel}Controller {{}}\n")


def pyheader(what: str, module: str, author: str) -> str:
    return f'''"""\n@file    {what}\n@module  {module}\n@author  {author}\n@version 0.1.0\n@since   {date.today().isoformat()}\n@status  skeleton\n"""\n'''


def py_lib(be: Path, name: str, layer: int, author: str):
    if not SNAKE.match(name):
        refuse("B9", "a library name is lower_snake_case (for example api_keys)")
    cfg_path = be / "structure.config.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    if layer < 0 or layer >= len(cfg["layers"]):
        refuse("B3", f"give --layer, 0 to {len(cfg['layers']) - 1}: {cfg['layers']} (every library is in a layer; a new module gets a new library)")
    base = be / "libs" / name
    if base.exists():
        refuse("exists", f"{base} exists")
    elsewhere = [i for i, names in enumerate(cfg["layers"]) if name in names and i != layer]
    if elsewhere:                                  # v1.4: a name sits in one layer only
        refuse("B3", f"{name} is already listed in layer {elsewhere[0]} of {cfg_path.name}; use --layer {elsewhere[0]}")
    write_new(base / "__init__.py", pyheader("__init__.py", name, author) + "# The public door of the library: export here what other code may use.\n__all__: list[str] = []\n")
    if name not in cfg["layers"][layer]:           # v1.4: the profile lists some technical libraries already
        cfg["layers"][layer].append(name)
        cfg_path.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
    print(f"  layer {layer} of {cfg_path.name} lists {name}")


def py_router(be: Path, name: str, app: str, module: str, author: str):
    if not SNAKE.match(name) or not SNAKE.match(module):
        refuse("B9", "router and module names are lower_snake_case; the file is <name>_router.py")
    if not (be / "apps" / app).is_dir():
        refuse("B1", f"the app {app} does not exist: create it first with the app command")
    d = be / "apps" / app / "routers" / module
    if (d / f"{name}_router.py").exists():
        refuse("exists", f"{d / (name + '_router.py')} exists")
    if not (d / "__init__.py").exists():          # v1.4: a module folder that has a router already is fine
        write_new(d / "__init__.py", pyheader("__init__.py", module, author))
    write_new(d / f"{name}_router.py", pyheader(f"{name}_router.py", module, author) +
              f"from fastapi import APIRouter\n\nrouter = APIRouter(prefix=\"/{name.replace('_', '-')}\", tags=[\"{name}\"])\n\n\n"
              "# Thin: route, dependency (guard), schema validation, one service call. No repository, no database tool.\n")
    gk = be / "apps" / app / "routers" / ".gitkeep"
    if gk.exists():
        gk.unlink()


APP_KINDS = {            # v1.4: kind -> the folders it gets. rest = a web API; the others have no web folders.
    "rest": ("routers", "schemas", "dependencies", "middleware", "presenters"),
    "worker": ("tasks",),
    "scheduler": ("tasks",),
    "control_panel": ("commands",),
}


def py_app(be: Path, name: str, author: str, kind: str = "rest"):
    if not SNAKE.match(name):
        refuse("B9", "an app name is lower_snake_case (for example recognition_api)")
    if kind not in APP_KINDS:
        refuse("B1", f"--kind is one of {', '.join(APP_KINDS)}")
    base = be / "apps" / name
    if base.exists():
        refuse("exists", f"{base} exists")
    write_new(base / "__init__.py", pyheader("__init__.py", name, author))
    if kind == "rest":
        body = "\n\ndef create_app():\n    \"\"\"Builds the application: settings from config/, routers, middleware. Keep it short.\"\"\"\n    raise NotImplementedError\n"
    else:
        body = "\n\ndef main() -> None:\n    \"\"\"Entry point: settings from config/, then run the " + APP_KINDS[kind][0] + ".\"\"\"\n    raise NotImplementedError\n"
    write_new(base / "main.py", pyheader("main.py", name, author) + body)
    for sub in APP_KINDS[kind]:
        write_new(base / sub / ".gitkeep", "")


NEST_APP_KINDS = {"rest": ["controllers", "dtos", "guards", "interceptors", "services", "transformer"],
                  "worker": ["services"], "scheduler": ["services"], "gateway": ["services", "guards"], "command": ["services"]}


def nest_app(be: Path, name: str, author: str, kind: str):
    """v1.8: apps of the NestJS profile (rule B1): apps/<name>/src/main.ts and module.ts and only the folders its kind needs."""
    if not KEBAB.match(name):
        refuse("B9", "an app name is lower-case with hyphens (for example customer-api)")
    if kind not in NEST_APP_KINDS:
        refuse("B1", f"--kind is one of {', '.join(NEST_APP_KINDS)}")
    base = be / "apps" / name / "src"
    if base.parent.exists():
        refuse("exists", f"{base.parent} exists")
    camel = pascal(name)
    write_new(base / "main.ts", header("main.ts", camel, f"Entry point of {name} ({kind}). In plain words: starts the program; settings come from config/.", author) + "\nexport {};\n")
    write_new(base / "module.ts", header("module.ts", camel, f"Nest module of {name}. In plain words: lists what this program uses.", author) + f"\nimport {{ Module }} from '@nestjs/common';\n\n@Module({{}})\nexport class {camel}Module {{}}\n")
    for sub in NEST_APP_KINDS[kind]:
        write_new(base / sub / ".gitkeep", "")


def check(folder: Path, side: str) -> int:
    if side == "python":
        script = folder / "scripts" / "check_structure.py"
        if not script.exists():
            print(f"no checker at {script}: run init_structure.py --profile nextjs-fastapi first")
            return 1
        r = subprocess.run([sys.executable, "-I", str(script), str(folder)], capture_output=True, text=True, encoding="utf-8")
        print(r.stdout.strip())
        if r.returncode:
            print(r.stderr.strip())
        return r.returncode
    if side == "frontend":
        script = folder / "scripts" / "check-structure.mjs"
    else:                      # v1.8: .cjs first (works in ES-module projects), .js in older projects
        script = folder / "scripts" / "check-structure.cjs"
        if not script.exists():
            script = folder / "scripts" / "check-structure.js"
    if not script.exists():
        print(f"no checker at {script}: run init_structure.py first")
        return 1
    r = subprocess.run(["node", str(script), str(folder)], capture_output=True, text=True, encoding="utf-8")
    print(r.stdout.strip())
    if r.returncode:
        print(r.stderr.strip())
    return r.returncode


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("kind", choices=["feature", "component", "lib", "controller", "router", "app"])
    ap.add_argument("name")
    ap.add_argument("--feature", default="")
    ap.add_argument("--area", default="")
    ap.add_argument("--layer", type=int, default=-1)
    ap.add_argument("--app", default="")
    ap.add_argument("--module", default="")
    ap.add_argument("--kind", dest="app_kind", default="rest", help="app only. Python profile: rest (default), worker, scheduler, control_panel. NestJS profile: rest (default), worker, scheduler, gateway, command")
    a = ap.parse_args()
    root = Path(a.root)
    prof = profile(root)
    author = prof["author"]
    # v1.5: a project may have no front end yet (back end and SDK first) or no back end
    if a.kind in ("feature", "component") and not prof.get("frontend"):
        refuse("shape", "this project has no front end yet (structure.profile.json: frontend is null). Run init_structure.py --frontend <folder> when it starts")
    if a.kind in ("lib", "controller", "router", "app") and not prof.get("backend"):
        refuse("shape", "this project has no back end (structure.profile.json: backend is null). Run init_structure.py --backend <folder> first")
    fe = root / prof["frontend"] if prof.get("frontend") else None
    be = root / prof["backend"] if prof.get("backend") else None
    side = "frontend"
    python_be = prof.get("profile") == "nextjs-fastapi"
    if python_be and a.kind in ("lib", "controller", "router", "app"):
        if a.kind == "lib":
            if a.layer < 0:
                refuse("B3", "give --layer <index>: every library is in a layer (rules B3 and B14)")
            py_lib(be, a.name, a.layer, author)
        elif a.kind == "app":
            py_app(be, a.name, author, a.app_kind)
        else:
            if not a.app or not a.module:
                refuse("B15", "give --app <app> and --module <module>: routers are grouped by module")
            py_router(be, a.name, a.app, a.module, author)
        code = check(be, "python")
        print("RESULT:", "PASS" if code == 0 else "FAIL")
        return code
    if a.kind == "router":
        refuse("profile", "router is a command of the Python profile (nextjs-fastapi)")
    if a.kind == "feature":
        feature(fe, a.name, author)
    elif a.kind == "component":
        component(fe, a.name, a.feature, a.area, author)
    elif a.kind == "lib":
        if a.layer < 0:
            refuse("B3", "give --layer <index>: every library is in a layer (rules B3 and B14)")
        lib(be, a.name, a.layer, author)
        side = "backend"
    elif a.kind == "app":
        nest_app(be, a.name, author, a.app_kind)
        side = "backend"
    else:
        if not a.app or not a.module:
            refuse("B15", "give --app <app> and --module <module>: controllers are grouped by module")
        controller(be, a.name, a.app, a.module, author)
        side = "backend"
    code = check(fe if side == "frontend" else be, side)
    print("RESULT:", "PASS" if code == 0 else "FAIL")
    return code


if __name__ == "__main__":
    sys.exit(main())
