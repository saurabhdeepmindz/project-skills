# create-project-structure

Keeps a Next.js + NestJS project in the same folder structure from day one: it installs two structure checkers, creates features, components, libraries and controllers in the right place, and refuses what breaks a rule.

**Start a project:** `python -I scripts/init_structure.py --root <project>`.
**Add something:** `python -I scripts/new_item.py --root <project> feature orders` (also `component`, `lib`, `controller`).
**Check:** `npm run lint:structure` in the front end and back end folders.
**Rules:** `rules/nextjs-nestjs.md`. **Tests:** `python -I scripts/test_skill.py`.

See `SKILL.md` for all commands and how to adapt the rules to a project.

v1.3: profile `nextjs-fastapi` added (Python back end). See SKILL.md.

v1.4: several routers per module, `app --kind` (worker, scheduler, control_panel), one layer per library, `--component-areas`. See SKILL.md.

v1.6: `--no-database` and mixed Node and Python projects (see SKILL.md); v1.5 is in `archive/v1.5/`.

v1.5: project shapes (back end first, front end later), runtime libraries as data (vision, documents, llm), rules B19 and B20, `--scaffold-root` for the root gate files. See SKILL.md. v1.4 is in `archive/v1.4/`.
