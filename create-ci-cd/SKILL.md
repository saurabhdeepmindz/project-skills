---
name: create-ci-cd
description: Create the build pipeline and container files of a project from one settings file: Jenkinsfile (standard) with an optional GitHub Actions workflow of the same stages, secret-scan and dependency-update settings, one Dockerfile per service, a developer compose file, a branch-rules reader, and a check script. Builds and scans up to the release images; it does not deploy. Version 1.0 (12 Dec 2026).
---

# create-ci-cd (v1.1)

## Front-end screen checks (v1.1, added 28 Dec 2026)
A project with a front end gets the stage `screenChecks`: front-end unit tests, structure check (rule F20: every screen with a mock-up is compared with it and has a story), production build, `test:ux` (comparison with the high-fidelity mock-ups, skill `check-hf-fidelity`) and Storybook build. None of them may be skipped with `--if-present` or `|| true`. The stage uses `playwright_image` of `cicd.settings.json`; set it to the Playwright version of the project. A project that already has a hand-written pipeline: add the same steps to it and a test that they are there.

Step S42 of the master list. Generic: no client or project names. The tool choice follows the project's HLD (build tool section); this skill's default is Jenkins with GitHub Actions as the alternative.

## What it makes
| File | Purpose |
|---|---|
| `cicd.settings.json` | The one settings file: project slug, registry, base images, docs folder name, repository host, areas (node, python), services, the criteria IDs the pipeline covers, the story and LLD it belongs to. |
| `Jenkinsfile` | Stages: lockedInstall, staticChecks, unitTests, build, componentList (software bill of materials), dependencyAudit, pythonAudit, secretsScan, staticAnalysis, pythonStatic, imageBuild (one image per service), repositoryRules. Header tags carry story, LLD and criteria IDs. No deploy stage. |
| `.github/workflows/build.yml` | Only with `--github-actions`; same stages. |
| `.gitleaks.toml`, `renovate.json` | Secret scan rules; scheduled dependency updates (weekly, majors need approval, lock-file maintenance). |
| `docker/<service>/Dockerfile` | Multi-stage, installs from the lock file, non-root user, no secret set or copied. |
| `docker-compose.yml` | Developer use: the services and their stores; every value read from the developer's own `.env`. |
| `scripts/check_branch_rules.py` | Reads the branch rules (protected main, review needed, pipeline required, no force push, rules bind administrators); needs a read-only token on the build server. |
| `.env.example`, `.dockerignore` | Names only; keeps `.env` out of images. |

## How to run
1. `python -I scripts/init_cicd.py --project <root> [--github-actions]` writes the settings file first (services found from `backend/apps/*`, `ai/apps/*`, `frontend`). Edit registry, story, LLD file and criteria, then run again with `--force`. It never overwrites without `--force`.
2. `python -I scripts/check_cicd.py --project <root> [--phase planning|build]`. PROBLEM stops; WARN (missing lock files) is allowed in planning and a PROBLEM in build. Add it to the project's code gate.
3. Show the evidence and wait for the product owner before marking the step Done.

## The check covers
All required stages; no literal secret or credential outside `withCredentials`; secret scan and update settings present, updates scheduled; each service's Dockerfile has a non-root user and no secret; compose holds no literal password; `.dockerignore` keeps `.env` out; lock files per area; the docs folder name matches the folder on disk letter for letter (CI machines are case-sensitive); the criteria named in settings appear in the Jenkinsfile header.

## Limits to state every time
- The files are checked for structure only. They are not run: that needs a build server and a git repository.
- Start commands in the Dockerfiles are marked "to confirm" until the service has code.
- Branch rules are a repository setting; the pipeline reads them and cannot set them. `repo_host` defaults to github: change it if the host differs (the stage is then left out).
- Deploy, Helm and Terraform are out of scope until the hosting is decided; add them as a separate step.
- Tool versions (scanners, images) are unpinned in the template: pin them on first run.
