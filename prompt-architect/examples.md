# Worked examples

Two complete runs of the skill. Each shows the interview turns and the final prompt. Note the shape, the three questions in the prompt's own Interview pattern block, and the verifiable Done check.

## Example 1: step by step

User request: "Write a prompt for Act 2 of the plan. Act 2 is the auth service."

Skill reads `PRD.md` in the repo root. Act 2 covers a login endpoint. The schema must exist before the migration, the migration before the handler, the handler before the tests. Order matters, so the mode is step by step.

Interview:

Skill: Which document is the source of truth? [PRD.md in the repo root]
User: proceed
Skill: Where should the output land? [the path the PRD names for code, which is `services/auth/`]
User: proceed
Skill: Thinking mode, step by step or decomposition? [step by step, because each layer depends on the one before]
User: proceed

Output:

```
Role:
You are a backend engineer building the auth service for this repo.
You are careful with migrations and you test before you report done.

Goal:
A working login endpoint that matches Act 2 of PRD.md so Act 3 can build sessions on top of it.

Task:
Implement the login flow described in Act 2 of PRD.md.
Create the user table migration at services/auth/migrations/001_users.sql.
Create the model at services/auth/models/user.py.
Create the handler at services/auth/handlers/login.py.
Create tests at services/auth/tests/test_login.py.

Constraints:
PRD.md in the repo root is the source of truth. If the PRD and this prompt disagree, follow the PRD and say so.
Touch only files under services/auth/.
Use the hashing library the PRD names in section 4.2. Do not substitute another.
Do not add fields to the user table beyond those listed in the PRD.
Do not write to docs/.

Thinking plan:
Mode: step by step.
Read Act 2 of PRD.md and list every field and rule it names.
Write the migration from that list.
Write the model to match the migration exactly.
Write the handler against the model.
Write tests that cover a good login, a bad password, and an unknown user.
Run the tests and fix failures before reporting.

Interview pattern:
You may ask at most three questions before you start.
Ask one at a time. Stop after each. Show the default in brackets.
If the user says proceed, take the default.
Question 1: Which database engine should the migration target? [the one in services/auth/config.py]
Question 2: Should password hashing use the library the PRD names or the one already in requirements.txt if they differ? [the one the PRD names]
Question 3: Should the handler return a session token now or leave that to Act 3? [leave it to Act 3]

Done check:
services/auth/migrations/001_users.sql exists and creates a users table.
services/auth/models/user.py exists and defines every field in the migration.
services/auth/handlers/login.py exists and exposes a login function.
services/auth/tests/test_login.py exists and holds at least three test functions.
The test command exits with status 0.
No file outside services/auth/ changed.
```

## Example 2: decomposition

User request: "Turn this into a Claude Code prompt: write the four reference docs for the onboarding kit."

Skill reads `specs/onboarding_kit.md`. It lists four documents: setup guide, glossary, FAQ, and support contacts. They share a template but no content. Each can be written without the others. The last step is checking they all follow the template and adding an index. Parts are independent and the final step is the join, so the mode is decomposition.

Interview:

Skill: Which document is the source of truth? [specs/onboarding_kit.md]
User: proceed
Skill: Where should the output land? [docs/onboarding/]
User: put them in docs/kit/ instead
Skill: Thinking mode, step by step or decomposition? [decomposition, because the four docs do not depend on each other]
User: proceed

Output:

```
Role:
You are a technical writer producing reference documents for new team members.
You write plainly and you follow the template exactly.

Goal:
Four finished reference documents plus an index, so a new hire can find setup steps, terms, answers, and contacts without asking anyone.

Task:
Write the four documents listed in specs/onboarding_kit.md.
Write docs/kit/setup.md.
Write docs/kit/glossary.md.
Write docs/kit/faq.md.
Write docs/kit/contacts.md.
Write docs/kit/README.md as an index that links to all four.

Constraints:
specs/onboarding_kit.md is the source of truth for content and headings.
Use the template in specs/doc_template.md for every document.
Write only under docs/kit/.
Do not invent contact names. Use placeholders in the form NAME_TBD where the spec gives none.
Keep each document under 600 words.

Thinking plan:
Mode: decomposition.
Part A: write docs/kit/setup.md from section 2 of the spec.
Part B: write docs/kit/glossary.md from section 3 of the spec.
Part C: write docs/kit/faq.md from section 4 of the spec.
Part D: write docs/kit/contacts.md from section 5 of the spec.
Join: open all four, confirm each follows specs/doc_template.md, then write docs/kit/README.md linking to them.

Interview pattern:
You may ask at most three questions before you start.
Ask one at a time. Stop after each. Show the default in brackets.
If the user says proceed, take the default.
Question 1: Should the glossary be alphabetical or grouped by topic? [alphabetical]
Question 2: Should the FAQ include questions not in the spec? [no, spec questions only]
Question 3: Should docs/kit/README.md carry a one line summary per document? [yes]

Done check:
docs/kit/ holds exactly five markdown files: setup.md, glossary.md, faq.md, contacts.md, README.md.
Each of the four documents opens with the heading block from specs/doc_template.md.
docs/kit/README.md links to all four documents by relative path.
No document exceeds 600 words.
No file outside docs/kit/ changed.
```

## What to notice

Both prompts name the source document by path in Constraints.
Both name the mode in the first line of the Thinking plan.
Both give the receiving session exactly three questions with defaults.
Every Done check line can be confirmed by opening a file or running one command.
The prompts contain no hyphens and no dashes.
