#!/usr/bin/env python3
"""init_cicd.py - write the build pipeline, container and update files of a project from one settings file.

Usage: python -I init_cicd.py --project <root> [--force] [--github-actions]

Reads <root>/cicd.settings.json; when it is missing, writes one first, filled from the folders found (backend/apps/*, ai/apps/*, frontend).
Writes (never overwrites without --force): Jenkinsfile, .gitleaks.toml, renovate.json, docker/<service>/Dockerfile, docker-compose.yml (developer use),
scripts/check_branch_rules.py, and lines in .env.example and .dockerignore. With --github-actions it also writes .github/workflows/build.yml
with the same stages. It writes no secret: every credential is a name looked up on the build server. It does not deploy anything.
"""
import argparse, json, os

KINDS = ("node", "python", "next")


def detect(root):
    sv = []
    for area, kind in (("backend/apps", "node"), ("ai/apps", "python")):
        d = os.path.join(root, *area.split("/"))
        if os.path.isdir(d):
            for n in sorted(os.listdir(d)):
                if os.path.isdir(os.path.join(d, n)):
                    sv.append({"name": n.replace("_", "-"), "kind": kind, "context": area.split("/")[0], "app": n, "port": 3000 if kind == "node" else 8000})
    if os.path.isdir(os.path.join(root, "frontend")):
        sv.append({"name": "console-web", "kind": "next", "context": "frontend", "app": ".", "port": 3000})
    return sv


def front_areas(s):
    """The node areas that are a front end: the context of a service of kind next, or a folder named frontend."""
    node = [a for a in s["areas"].get("node", []) if a]
    nexts = {v["context"] for v in s.get("services", []) if v.get("kind") == "next"}
    return [a for a in node if a in nexts or a.split("/")[-1] == "frontend"]


# v1.1: what a front end must pass in every build. Written without --if-present: a missing script must stop the build, not be skipped.
# Storybook is last because its output folder inside the front end can make the unit tests run out of time.
SCREEN_STEPS = ["npm ci", "npm run test:unit", "node scripts/check-structure.mjs .", "npm run build", "npm run test:ux", "npm run build-storybook"]


def default_settings(root):
    return {
        "project_slug": os.path.basename(os.path.abspath(root)).lower().replace(" ", "-"),
        "registry": "REGISTRY_HOST/PROJECT",
        "node_image": "node:22", "python_image": "python:3.12", "docs_dir": "docs",
        "repo_host": "github", "playwright_image": "mcr.microsoft.com/playwright:v1.56.0-noble", "areas": {"node": ["backend", "frontend"], "python": ["ai"]},
        "services": detect(root),
        "criteria": {"A06-audit": "", "A06-lock": "", "A06-sbom": "", "A06-hash": "", "A06-rules": "", "A08-build": ""},
        "story": "", "lld_file": "",
    }


def jenkinsfile(s):
    c = s.get("criteria", {}); tags = []
    for k, ctl in (("A06-audit", "SC-A06-01"), ("A06-lock", "SC-A06-02"), ("A06-sbom", "SC-A06-03"), ("A06-hash", "SC-A06-04"), ("A06-rules", "SC-A06-05"), ("A08-build", "SC-A08-01")):
        if c.get(k): tags.append("// @owasp %s %s  (%s)" % (k[:3], c[k], ctl))
    node = [a for a in s["areas"].get("node", []) if a]; py = [a for a in s["areas"].get("python", []) if a]
    ni, pi = s["node_image"], s["python_image"]
    def per(areas, cmd): return "\n".join("                dir('%s') { sh '%s' }" % (a, cmd) for a in areas)
    st = []
    st.append("        stage('lockedInstall') {\n            agent { docker { image '%s' } }\n            steps {\n%s\n            }\n        }" % (ni, per(node, "npm ci")))
    st.append("        stage('staticChecks') {\n            agent { docker { image '%s' } }\n            steps {\n%s\n%s\n            }\n        }" % (ni, per(node, "npm run lint --if-present"), per(node, "npm run typecheck --if-present")))
    st.append("        stage('unitTests') {\n            agent { docker { image '%s' } }\n            steps {\n%s\n            }\n        }" % (ni, per(node, "npm test --if-present")))
    st.append("        stage('build') {\n            agent { docker { image '%s' } }\n            steps {\n%s\n            }\n        }" % (ni, per(node, "npm run build --if-present")))
    for a in front_areas(s):
        steps = "\n".join("                    sh '%s'" % c for c in SCREEN_STEPS)
        st.append("        stage('screenChecks') {\n            agent { docker { image '%s' } }\n            environment { UX_CHANNEL = 'chromium' }\n            steps {\n                dir('%s') {\n%s\n                }\n            }\n            post { always { archiveArtifacts artifacts: '%s/test-results/**/*.png', allowEmptyArchive: true } }\n        }" % (s.get("playwright_image", "mcr.microsoft.com/playwright:v1.56.0-noble"), a, steps, a))
    cl = "\n".join("                dir('%s') { sh \"npx --yes @cyclonedx/cyclonedx-npm --output-file ../component-list-%s-${params.RELEASE}.cdx.json\" }" % (a, a) for a in node)
    st.append("        stage('componentList') {\n            agent { docker { image '%s' } }\n            steps {\n%s\n                archiveArtifacts artifacts: 'component-list-*.cdx.json', allowEmptyArchive: true, fingerprint: true\n            }\n        }" % (ni, cl))
    st.append("        stage('dependencyAudit') {\n            agent { docker { image '%s' } }\n            steps {\n%s\n            }\n        }" % (ni, per(node, "npm audit --audit-level=high")))
    if py:
        st.append("        stage('pythonAudit') {\n            agent { docker { image '%s' } }\n            steps {\n%s\n            }\n        }" % (pi, "\n".join("                dir('%s') { sh 'pip install --quiet pip-audit && pip-audit --require-hashes -r requirements.lock' }" % a for a in py)))
    st.append("        stage('secretsScan') {\n            agent { docker { image 'zricethezav/gitleaks:latest'; args '--entrypoint=' } }\n            steps {\n                sh 'gitleaks detect --source . --no-banner --redact'\n            }\n        }")
    srcs = " ".join(a + "/apps " + a + "/libs" for a in node + py)
    st.append("        stage('staticAnalysis') {\n            agent { docker { image 'semgrep/semgrep:latest'; args '--entrypoint=' } }\n            steps {\n                sh 'semgrep scan --config auto --severity ERROR --error --metrics=off %s'\n            }\n        }" % srcs)
    if py:
        st.append("        stage('pythonStatic') {\n            agent { docker { image '%s' } }\n            steps {\n%s\n            }\n        }" % (pi, "\n".join("                dir('%s') { sh 'pip install --quiet bandit && bandit -q -r apps libs -ll' }" % a for a in py)))
    img = "\n".join("                sh \"docker build -f docker/%s/Dockerfile -t %s/%s:${params.RELEASE} %s\"" % (v["name"], s["registry"], v["name"], v["context"]) for v in s["services"])
    st.append("        stage('imageBuild') {\n            agent { label 'docker' }\n            steps {\n%s\n            }\n        }" % img)
    if s.get("repo_host") == "github":
        st.append("        stage('repositoryRules') {\n            agent { docker { image '%s' } }\n            steps {\n                withCredentials([string(credentialsId: 'repo-readonly-token', variable: 'REPO_TOKEN')]) {\n                    sh 'python scripts/check_branch_rules.py'\n                }\n            }\n        }" % pi)
    head = ("// @file          Jenkinsfile\n// @module        Pipeline\n//\n// @description\n// Build and security pipeline of the repository. In plain words: install exactly what the lock files say, check, test, build, list the components of the release, audit the dependencies, scan for secrets and weak code, build one image per service, and read the branch rules. It is the only place that builds a release image. There is no deploy stage: deployment is added when the hosting is decided.\n//\n"
            "// @story         %s\n// @lld-file      %s\n%s\n// @status        written by create-ci-cd; not yet run on a build server\n//\n// Needs on the build server: the Docker pipeline plugin, runners with the label `docker`, and the credential `repo-readonly-token` (read-only; reads the branch rules). The release number is the parameter RELEASE.\n\n" % (s.get("story", ""), s.get("lld_file", ""), "\n".join(tags)))
    return head + "pipeline {\n    agent none\n\n    options {\n        timestamps()\n        disableConcurrentBuilds()\n        buildDiscarder(logRotator(numToKeepStr: '30'))\n    }\n\n    parameters {\n        string(name: 'RELEASE', defaultValue: 'unreleased', description: 'Release number for the component list and the image tag')\n    }\n\n    stages {\n" + "\n\n".join(st) + "\n    }\n\n    post {\n        failure { echo 'The pipeline failed: read the first red stage; a failed security stage is a finding and stops the release.' }\n    }\n}\n"


def dockerfile(v, s):
    if v["kind"] == "python":
        return ("# Image of %s. Built only by the pipeline. Runs as a non-root user; no secret is copied or set here.\nFROM %s-slim AS build\nWORKDIR /src\nCOPY requirements.lock ./\nRUN pip install --no-cache-dir --require-hashes --target /deps -r requirements.lock\n\nFROM %s-slim\nWORKDIR /app\nCOPY --from=build /deps /deps\nCOPY . .\nENV PYTHONPATH=/deps:/app PYTHONUNBUFFERED=1\nRUN useradd --system --uid 10001 app\nUSER app\nEXPOSE %d\n# Start command: to confirm when the service has code\nCMD [\"python\", \"-m\", \"apps.%s\"]\n" % (v["name"], s["python_image"], s["python_image"], v["port"], v["app"]))
    cmd = '["npm", "start"]' if v["kind"] == "next" else '["node", "apps/%s/dist/main.js"]' % v["app"]
    return ("# Image of %s. Built only by the pipeline. Runs as a non-root user; no secret is copied or set here.\nFROM %s-slim AS build\nWORKDIR /src\nCOPY package.json package-lock.json ./\nRUN npm ci\nCOPY . .\nRUN npm run build --if-present\n\nFROM %s-slim\nWORKDIR /app\nENV NODE_ENV=production\nCOPY --from=build /src /app\nUSER node\nEXPOSE %d\n# Start command: to confirm when the service has code\nCMD %s\n" % (v["name"], s["node_image"], s["node_image"], v["port"], cmd))


GITLEAKS = '# Secret scan rules: the default rule set plus the project allow list (test fixtures only).\n[extend]\nuseDefault = true\n\n[allowlist]\ndescription = "Fake values in tests and examples"\npaths = [\n  \'\'\'(^|/)\\.env\\.example$\'\'\',\n  \'\'\'(^|/)tests/data/\'\'\',\n]\n'
RENOVATE = {"$schema": "https://docs.renovatebot.com/renovate-schema.json", "extends": ["config:recommended"], "schedule": ["before 6am on monday"], "lockFileMaintenance": {"enabled": True}, "rangeStrategy": "pin", "packageRules": [{"matchUpdateTypes": ["major"], "dependencyDashboardApproval": True}], "vulnerabilityAlerts": {"labels": ["security"]}}
BRANCH_RULES = '''#!/usr/bin/env python3
"""check_branch_rules.py - read the branch rules of the repository and fail when the main line is not protected.
Needs REPO_TOKEN (read-only) and GITHUB_REPOSITORY (owner/name) in the environment of the build. Reads, never sets."""
import json, os, sys, urllib.request

def main():
    repo, tok = os.environ.get("GITHUB_REPOSITORY"), os.environ.get("REPO_TOKEN")
    if not repo or not tok: print("GITHUB_REPOSITORY and REPO_TOKEN are required"); return 2
    req = urllib.request.Request("https://api.github.com/repos/%s/branches/main/protection" % repo, headers={"Authorization": "Bearer " + tok, "Accept": "application/vnd.github+json"})
    try: p = json.load(urllib.request.urlopen(req, timeout=20))
    except Exception as e: print("PROBLEM: branch protection not readable:", type(e).__name__); return 1
    bad = []
    if int((p.get("required_pull_request_reviews") or {}).get("required_approving_review_count", 0)) < 1: bad.append("a change needs at least one approving review")
    if not (p.get("required_status_checks") or {}).get("contexts") and not (p.get("required_status_checks") or {}).get("checks"): bad.append("the pipeline must be a required check")
    if (p.get("allow_force_pushes") or {}).get("enabled"): bad.append("force pushes must be off")
    if not (p.get("enforce_admins") or {}).get("enabled"): bad.append("rules must apply to administrators")
    for b in bad: print("PROBLEM:", b)
    print("RESULT:", "FAIL" if bad else "PASS"); return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())
'''


def compose(s):
    out = ["# Developer use only: runs the services and their stores on one machine. Values come from your own .env (never committed).", "services:"]
    out += ["  postgres:", "    image: postgres:16", "    environment:", "      POSTGRES_USER: ${POSTGRES_USER}", "      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}", "      POSTGRES_DB: ${POSTGRES_DB}", "    ports: [\"5432:5432\"]", "  redis:", "    image: redis:7", "    ports: [\"6379:6379\"]"]
    for v in s["services"]:
        out += ["  %s:" % v["name"], "    build: {context: %s, dockerfile: ../docker/%s/Dockerfile}" % (v["context"], v["name"]), "    env_file: .env", "    ports: [\"%d:%d\"]" % (v["port"] + 0, v["port"])]
    return "\n".join(out) + "\n"


def gha(s):
    node = s["areas"].get("node", [])
    return ("# Same stages as the Jenkinsfile (alternative tool). Written by create-ci-cd; not yet run.\nname: build\non: {pull_request: {}, push: {branches: [main]}}\njobs:\n  build:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v4\n      - uses: actions/setup-node@v4\n        with: {node-version: 22}\n" +
            "".join("      - run: npm ci && npm run lint --if-present && npm run typecheck --if-present && npm test --if-present && npm run build --if-present && npm audit --audit-level=high\n        working-directory: %s\n" % a for a in node) +
            "".join("      - run: npx playwright install --with-deps chromium && %s\n        working-directory: %s\n        env: {UX_CHANNEL: chromium}\n" % (" && ".join(SCREEN_STEPS), a) for a in front_areas(s)) +
            "      - uses: gitleaks/gitleaks-action@v2\n      - run: pip install semgrep && semgrep scan --config auto --severity ERROR --error --metrics=off .\n" +
            "".join("      - run: docker build -f docker/%s/Dockerfile -t %s/%s:${{ github.sha }} %s\n" % (v["name"], s["registry"], v["name"], v["context"]) for v in s["services"]))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--project", required=True); ap.add_argument("--force", action="store_true"); ap.add_argument("--github-actions", action="store_true")
    a = ap.parse_args(); root = a.project
    def put(rel, text):
        p = os.path.join(root, *rel.split("/"))
        if os.path.exists(p) and not a.force: print("kept ", rel); return
        os.makedirs(os.path.dirname(p) or ".", exist_ok=True); open(p, "w", encoding="utf8", newline="").write(text); print("wrote", rel)
    sp = os.path.join(root, "cicd.settings.json")
    if not os.path.exists(sp):
        json.dump(default_settings(root), open(sp, "w", encoding="utf8"), indent=2); print("wrote cicd.settings.json (edit the registry, story and criteria, then run again with --force)")
    s = json.load(open(sp, encoding="utf8"))
    put("Jenkinsfile", jenkinsfile(s)); put(".gitleaks.toml", GITLEAKS); put("renovate.json", json.dumps(RENOVATE, indent=2) + "\n")
    for v in s["services"]: put("docker/%s/Dockerfile" % v["name"], dockerfile(v, s))
    put("docker-compose.yml", compose(s)); put("scripts/check_branch_rules.py", BRANCH_RULES)
    if a.github_actions: put(".github/workflows/build.yml", gha(s))
    env = os.path.join(root, ".env.example"); t = open(env, encoding="utf8").read() if os.path.exists(env) else ""
    if "POSTGRES_PASSWORD" not in t:
        open(env, "a", encoding="utf8").write("\n# Developer containers (docker-compose.yml); names only, set the values in your own .env\nPOSTGRES_USER=\nPOSTGRES_PASSWORD=\nPOSTGRES_DB=\n"); print("updated .env.example")
    di = os.path.join(root, ".dockerignore"); t = open(di, encoding="utf8").read() if os.path.exists(di) else ""
    if ".env" not in t:
        open(di, "a", encoding="utf8").write("\n.env\n.env.*\n!.env.example\n.git\nnode_modules\n"); print("updated .dockerignore")
    if not os.path.isdir(os.path.join(root, ".git")): print("NOTE: not a git repository; branch rules and the pipeline need one.")
    print("Next: python -I check_cicd.py --project", root)


if __name__ == "__main__":
    main()
