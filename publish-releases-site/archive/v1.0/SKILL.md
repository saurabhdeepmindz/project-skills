---
name: publish-releases-site
description: Publish the release folders of a project (release plans, sprint PRD and tasks, test-result summaries, UX comparison pictures) as a password-protected static site next to the other project pages, so the team and the customer can read them in a browser. Rebuilt after every sprint.
---

# publish-releases-site (v1.0)

Why: the release papers and test results live in the documents project (`docs/releases/R<n>/sprints/S<nn>/`), which is not a website. The team needs to read them, with the pictures, without opening folders.

## Run
```
python -I <skills>/publish-releases-site/scripts/build_releases_site.py --docs <project>/docs/releases --out <site>/Releases --render-md <skills>/create-epic-lld/scripts/render_md.py
```
Then add `Releases/index.html` to the site's main menu once, and deploy the site as usual. The output folder is rebuilt from scratch each time.

## What is published
- A page per release (`RELEASE.md`), per sprint (`PRD.md`, `TASKS.md`, `WALKTHROUGH.md`) and per test summary or report (`*.md` under `test-results/`), each with the usual left menu.
- A **UX pictures** page per sprint that ran the pixel comparison (`check-hf-fidelity`): for every screen the design, the application and the difference, with the result line.
- An index of all releases with scope, sprints, links to the UX pictures and the go / no-go line.

## What is not published (kept in the project folder)
Raw logs, JSON and XML reports, traces, videos and the journey screenshots (hundreds of MB). The index page says how many files and how large. Add `--with-images <glob>` to publish more pictures on purpose.

## Rules
1. The site is behind the same password as the other pages; never publish customer secrets or personal data in test results.
2. Run it at the end of every sprint and release gate (`dev-from-lld`, `prd-from-lld`), and before a customer UAT week.
3. Links between papers written as `.md` are rewritten to the published `.html` pages; a link to a folder is not followed.
