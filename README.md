# Project Skills

A library of [Claude Code](https://claude.com/claude-code) skills that take a bespoke software project from meeting transcripts to released, tested code. Each folder is one skill with a `SKILL.md` (name, description, workflow), plus its own scripts, templates and reference files.

The skills follow one traceable chain:

```
Transcript / SOW -> FRD -> HLD -> Wireframes -> High-fidelity mockups
  -> EPICs -> User stories -> Epic LLD -> Sub-tasks -> Code (TDD)
  -> Test cases -> Test runs -> Defects -> Fixes merged -> Release
```

Everything is linked by an RTM (requirements traceability matrix), so any requirement can be followed to its tests and release, and back.

## How to use

1. Copy (or symlink) the skill folders you need into your Claude Code skills location, for example `~/.claude/skills/`.
2. Run `setup-project-docs` once to create the project's `docs/` tree.
3. Run `create-project-wiring` to add the `/prd`, `/dev`, `/test` and `/merge-fix` commands and the document gate to the project.
4. Either run skills one at a time, or use `create-pipeline` / `master-skill-execution` to agree the order and run them in sequence.

## Skills

### Orchestration and project setup
| Skill | What it does |
|---|---|
| `create-pipeline` | Shows the master list of skills (order, status, version), lets you reorder, defer or skip, then runs them one at a time. |
| `master-skill-execution` | Asks whether to run all skills or only some, shows the impact of the choice, and runs them in a controlled way. |
| `setup-project-docs` | Creates the standard `docs/` folder tree (foundation, standards, modules, releases, defects, reports, rtm, etc.) and checks an existing tree against it. |
| `create-project-wiring` | Wires a project so Claude Code follows the skills: project commands, skills-folder setting, document gate, CLAUDE.md. |
| `create-project-structure` | Creates features, components, libraries and routers in the right folder of a Next.js + NestJS or Next.js + FastAPI project, and checks structure rules. |
| `prompt-architect` | Writes a seven-block build prompt (Role, Goal, Task, Constraints, Thinking plan, Interview pattern, Done check) for another Claude Code session. |

### Requirements and design
| Skill | What it does |
|---|---|
| `FRD-Template` (`frd-from-transcript`) | Builds and maintains an FRD from meeting transcripts or source documents (SOW, PRD), with numbered requirements, open issues and a revision trail. |
| `estimation` | Builds a formula-driven fixed-bid effort estimate (Excel) from the FRD, HLD, screens and queries. |
| `create-hld` | Creates a 20-section High-Level Design with architecture diagrams. |
| `create-system-design` | Adopts the project's design system (style guide, brand tokens, Storybook) before the high-fidelity mockups. |
| `screen-mockups` | Builds role-wise wireframes and clickable screen mockups from the Information Architecture, with customer queries and review comments. |
| `create-high-fidelity-mockups` | Turns annotated wireframes into reviewed, clickable high-fidelity mockups, one IA at a time. |
| `check-hf-fidelity` | Proves the built screens match the high-fidelity mockups with a Playwright pixel comparison. |
| `create-openapi-contract` | Creates and maintains the OpenAPI 3.1 contract of an API or SDK platform. |
| `create-secure-coding-baseline` | Creates the secure coding baseline: control applicability, project component per control, tools. |
| `create-coding-standard` | Creates the coding and documentation standard (limits, headers, trace tags, language and test rules, reviewer checklist). |

### Planning and breakdown
| Skill | What it does |
|---|---|
| `create-epics` | Creates EPICs from the FRD, HF screens, IA workflows and HLD. |
| `create-user-stories` | Creates user stories for one epic, with a frontend / backend / integration split and one interface contract per API call. |
| `create-epic-lld` | Creates the Low-Level Design of one epic: slices per story, class and method inventory, build order, test plan, pseudo-code. Binds the pseudo-code to the HLD libraries and plans the real database and app start-up (`check_stack.py`). |
| `create-subtasks` | Creates the sub-task document of one story: one card per sub-task ID, test-first work order. |
| `plan-module-completion` | Keeps a module checklist; a module is complete only when its dependencies are built and hand-overs are tested. |
| `check-workflow-coverage` | Checks every workflow step is covered by an epic, story, LLD method, sub-task and test. Read-only. |
| `maintain-rtm` | Builds and updates the requirements traceability matrix. |
| `maintain-decision-register` | Keeps the register of decisions, assumptions and open points. |
| `manage-change-requests` | Keeps the customer change-request and internal-change registers with their impact. |

### Build
| Skill | What it does |
|---|---|
| `prd-from-lld` | Story-driven replacement for `/prd`: copies a story's pseudo-code into the repo and writes the sprint PRD and TASKS. |
| `dev-from-lld` | Story-driven replacement for `/dev`: picks the next task, writes tests first (TDD), elaborates the pseudo-code, saves results. |
| `create-ci-cd` | Creates the Jenkinsfile (and optional GitHub Actions workflow), Dockerfiles and compose file. Builds and scans; does not deploy. |
| `create-test-data` | Creates named test data sets and a contract-driven seed script. |

### Testing and quality
| Skill | What it does |
|---|---|
| `create-test-cases-core` | Core test-case document and acceptance-criteria-to-test trace for one epic. The other test-case skills build on it. |
| `create-test-cases-functional` | Functional test cases per acceptance criterion, plus error and edge cases. |
| `create-test-cases-workflow` | Workflow (journey) and integration test cases. |
| `create-test-cases-security` | Security test cases derived from the secure coding baseline, including abuse cases. |
| `create-test-cases-owasp-web` | Web-app test cases against the OWASP Top 10, with tooling (Semgrep, ZAP baseline, header checks). |
| `create-test-cases-performance` | Performance, load, scalability and recovery test cases from the HLD's non-functional targets. |
| `run-tests` | The `/test` command: runs planned test cases, collects JUnit results and files a defect for each failure. |
| `merge-accepted-fixes` | Merges reviewed and accepted defect fixes into the main line one at a time, with regression and security scans. |
| `analyse-defect-trends` | Categorises defect root causes, writes prevention recommendations, and produces defect trend and security defect reports. |

### Reporting and publishing
| Skill | What it does |
|---|---|
| `publish-releases-site` | Publishes project documents and release material as a password-protected static site. |
| `create-status-report` | *Placeholder.* Project status report. |
| `maintain-master-index` | *Placeholder.* Master index and to-do of all documents and skills. |
| `create-runbook` | *Placeholder.* Runbooks: run, deploy, operate, back up, recover, rotate secrets. |
| `create-sdk` | *Placeholder.* Client SDK creation and maintenance. |

Placeholder skills have no defined workflow yet. Do not rely on them for real work.

### Shared material
- `reference/`: shared specifications (backend and frontend structure, defect severity and similar), as Markdown and HTML.

## Conventions

- Documents are HTML-first with a Markdown source, and Word where a customer needs it.
- Skills are client-agnostic (`<CLIENT>` placeholder) and versioned in their descriptions.
- Sprints: two sprints per release, at most ten tasks per sprint.

## Skills site

`SkillsSite/` builds one HTML page per skill (latest versions only) with a left menu, and is deployed to Vercel behind a password gate. `StartStopScript/` runs the same site on a laptop (`start.bat`, `stop.bat`, `status.bat`; http://localhost:8090/). To publish after changing skills, run `SkillsSite/deploy.bat` (needs `.env` with `VERCEL_TOKEN` and `PASSWORD`; never committed).
