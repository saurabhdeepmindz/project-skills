#!/usr/bin/env python3
"""check_cicd.py - check the pipeline, container and update files of a project.

Usage: python -I check_cicd.py --project <root> [--phase planning|build]

Checks (PROBLEM stops the gate; WARN is allowed while the phase is planning):
  Jenkinsfile has the required stages and no literal secret; .gitleaks.toml and renovate.json exist (renovate has a schedule);
  every service in cicd.settings.json has a Dockerfile that runs as a non-root user, sets no secret and copies no .env; .dockerignore keeps .env out;
  docker-compose.yml holds no literal password; each area has its lock file (WARN while planning); the docs folder name in the settings matches the
  folder on disk letter for letter (a CI machine is case-sensitive); the criteria named in the settings appear in the Jenkinsfile header.
Prints which criteria each part covers. Exit 1 on any PROBLEM.
"""
import argparse, json, os, re, sys

REQ = ["lockedInstall", "staticChecks", "unitTests", "build", "componentList", "dependencyAudit", "secretsScan", "staticAnalysis", "imageBuild"]
SECRET = re.compile(r"(?i)(password|passwd|secret|token|api[_-]?key)\s*[=:]\s*['\"]?[A-Za-z0-9/+_\-]{8,}")
LOCKS = {"node": "package-lock.json", "python": "requirements.lock"}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--project", required=True); ap.add_argument("--phase", default="planning")
    a = ap.parse_args(); r = a.project; probs, warns = [], []
    P = lambda *x: os.path.join(r, *x)
    if not os.path.exists(P("cicd.settings.json")): print("PROBLEM: cicd.settings.json missing"); print("RESULT: FAIL"); return 1
    s = json.load(open(P("cicd.settings.json"), encoding="utf8"))
    jf = open(P("Jenkinsfile"), encoding="utf8").read() if os.path.exists(P("Jenkinsfile")) else None
    if jf is None: probs.append("Jenkinsfile missing")
    else:
        for st in REQ:
            if "stage('%s')" % st not in jf: probs.append("Jenkinsfile has no stage %s" % st)
        areas = s.get("areas", {}).get("node", [])
        nexts = {v.get("context") for v in s.get("services", []) if v.get("kind") == "next"}
        if any(a in nexts or a.split("/")[-1] == "frontend" for a in areas if a):
            for cmd in ("npm run test:unit", "check-structure", "npm run test:ux", "npm run build-storybook"):
                if cmd not in jf: probs.append("Jenkinsfile does not run %s for the front end (screen comparison and Storybook are part of every build)" % cmd)
        if SECRET.search(jf): probs.append("Jenkinsfile holds what looks like a secret value")
        if "credentials(" in jf.replace("withCredentials(", ""): probs.append("Jenkinsfile reads credentials outside withCredentials")
        for k, ac in s.get("criteria", {}).items():
            if ac and ac not in jf: probs.append("criterion %s (%s) not named in the Jenkinsfile header" % (ac, k))
        if "deploy" in jf.lower().replace("no deploy stage", "").replace("deployment is added", "") and "stage('deploy" in jf: warns.append("Jenkinsfile has a deploy stage; v1.0 of the skill does not generate one")
    for f in (".gitleaks.toml", "renovate.json", "docker-compose.yml"):
        if not os.path.exists(P(f)): probs.append("%s missing" % f)
    if os.path.exists(P("renovate.json")):
        try:
            if "schedule" not in json.load(open(P("renovate.json"), encoding="utf8")): probs.append("renovate.json has no schedule (updates are on a schedule)")
        except Exception: probs.append("renovate.json is not valid JSON")
    di = open(P(".dockerignore"), encoding="utf8").read() if os.path.exists(P(".dockerignore")) else ""
    if not re.search(r"(?m)^\.env\s*$", di): probs.append(".dockerignore does not keep .env out of the images")
    for v in s.get("services", []):
        p = P("docker", v["name"], "Dockerfile")
        if not os.path.exists(p): probs.append("no Dockerfile for %s" % v["name"]); continue
        t = open(p, encoding="utf8").read()
        if not re.search(r"(?m)^USER\s+(?!root)\S+", t): probs.append("%s runs as root (no USER line)" % v["name"])
        if re.search(r"(?mi)^(ENV|ARG)\s+\S*(PASSWORD|SECRET|TOKEN|KEY)\S*\s*[= ]\s*\S+", t): probs.append("%s sets a secret in the image" % v["name"])
        if re.search(r"(?mi)^(COPY|ADD)\s+.*\.env(\s|$)", t): probs.append("%s copies .env into the image" % v["name"])
    if os.path.exists(P("docker-compose.yml")):
        for n, line in enumerate(open(P("docker-compose.yml"), encoding="utf8"), 1):
            if re.search(r"(?i)(password|secret|token)\w*\s*[:=]\s*[^${\s#][^\s#]*", line) and "${" not in line: probs.append("docker-compose.yml line %d holds a literal secret value" % n)
    for kind, areas in s.get("areas", {}).items():
        for ar in areas:
            if os.path.isdir(P(ar)) and not os.path.exists(P(ar, LOCKS.get(kind, "x"))):
                (probs if a.phase == "build" else warns).append("%s has no lock file %s" % (ar, LOCKS.get(kind)))
    dd = s.get("docs_dir", "docs")
    if dd not in os.listdir(r): probs.append("docs folder '%s' does not match the folder on disk letter for letter" % dd)
    cov = {k: v for k, v in s.get("criteria", {}).items() if v}
    for w in warns: print("WARN:", w)
    for p in probs: print("PROBLEM:", p)
    print("Criteria covered by the pipeline files:", ", ".join("%s=%s" % kv for kv in cov.items()) or "none named in settings")
    print("RESULT:", "FAIL" if probs else "PASS", "(%d services, %d warnings)" % (len(s.get("services", [])), len(warns)))
    return 1 if probs else 0


if __name__ == "__main__":
    sys.exit(main())
