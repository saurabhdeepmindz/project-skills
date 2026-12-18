# StartStopScript - run the skills site on this laptop

| Script | What it does |
|---|---|
| `start.bat` | Rebuilds the pages from the latest skills, then starts the site on port 8090 |
| `stop.bat` | Stops it (by saved process number, then by port) |
| `status.bat` | Shows whether it is running |

After `start.bat`, open **http://localhost:8090/**: a left menu lists every skill; click one to read it on the right. Only the latest version of each skill and shared document is shown (archive folders and older versions are left out).

## Publish to Vercel
`..\SkillsSite\deploy.bat` rebuilds the pages and deploys to Vercel production. It reads `VERCEL_TOKEN` and `PASSWORD` from `..\.env` (never committed) and sets the password gate (`SITE_PASSWORD`) on the Vercel project `project-skills`. Re-run it after any skill changes.

## Files
`serve_site.py` (serves only `SkillsSite/index.html` and `SkillsSite/skills/`), `start.ps1`, `stop.ps1`, `status.ps1`; logs and process number in `run/`. Needs Python with the `markdown` package (`pip install markdown`).
