# Changelog

## 1.1 - 2026-12-12

- Template gains sections 5.4 to 5.6, 8.4a and 8.6, two security rules and nine checklist lines; they point to catalogue controls SC-A04-07, SC-A05-07, SC-A07-09 and SC-A07-10 of `create-secure-coding-baseline` v1.2.
- `check_standard.py` and `check_headers.py` unchanged (new text sits inside the existing sections 5, 8, 12 and 13).
- Earlier template and skill file in `references/archive/`.

## 1.0 - 2026-12-11

- First real version of the skill (step S39). Workflow in 6 steps: read the stack, decide the variants, write from the template, check, provide the source check, keep it true.
- `references/standard-template.md`: 13 sections; variants for NestJS, Mongoose, Prisma, Python (FastAPI), Next.js.
- `scripts/check_standard.py`: checks the produced standard.
- `scripts/check_headers.py`: checks source files for header, trace tags, ID patterns and length.
- Trace-tag default: `@story`, `@subtask`, `@contract`, `@ac` on public methods; `@rtm` generated; `@dependencies` on services only.
- Built from a reference project's standard v0.5 and the team JSDoc guideline v1.0.0; no client or project names inside the skill.

## 0.1 - 2026-12-09

- Placeholder created, no workflow yet. Registered as step S39 in `create-pipeline` registry 1.2.
