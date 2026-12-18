---
name: create-ci-cd
description: Placeholder. Create CI/CD and environments: pipeline file, container and compose files per environment, environment-variable examples, secret scanning, dependency updates, deploy and start/stop scripts. The workflow, inputs, outputs and checks are not defined yet. Do not run for real work until it is defined. Version 0.1 (9 Dec 2026).
---

# create-ci-cd (v0.1, placeholder)

Registered as step S42 in the master list (`create-pipeline/registry`). It exists so the step can be planned, deferred or skipped
like any other step, and so the gap is visible.

## Why it is needed
FDAPI has Jenkinsfile, docker-compose (dev, production, deploy), .env.example, .gitleaks.toml, renovate.json, deploy folder and a StartStopScript folder. IPL has a Jenkinsfile.

## If you are asked to run it now
1. Say that this skill is a placeholder (v0.1) with no workflow yet.
2. Do not invent the output. Ask the user whether to (a) defer or skip step S42, or (b) define the skill now.
3. If the user wants to define it, work through "To be defined", write the workflow here, and raise the version to 1.0 (also in CHANGELOG.md).

## To be defined
- Environments (local, test, staging, production) and what differs
- Pipeline stages and the gates (lint, types, tests, security scan)
- Secret handling and the no-secrets-in-images rule
- Case-sensitivity of paths on the CI machine (docs folder spelling)
- Purpose and scope
- Inputs and outputs (HTML and Markdown together)
- Done-check for the tracker
- Rules (client-agnostic)
