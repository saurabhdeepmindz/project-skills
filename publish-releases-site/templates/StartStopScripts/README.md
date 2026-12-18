# StartStopScripts: {{SITE_LABEL}}

Windows batch scripts that publish the documents site to Vercel and take it offline. Each run writes a timestamped log to [logs/](logs/).

| | |
|---|---|
| **Live URL** | https://{{PROJECT_NAME}}.vercel.app (password protected) |
| **Vercel project** | `{{PROJECT_NAME}}` (team `{{VERCEL_SCOPE}}`) |
| **Deployed folder** | `{{SITE_DIR}}/` in the project root |
| **Password gate** | `{{SITE_DIR}}/middleware.js`; the password is the `PASSWORD` setting of the Vercel project |

## Which file do I run?

Not sure? Double-click **`vercel-menu.bat`**.

| I want to... | Run | What happens |
|---|---|---|
| Publish the site as it is | `start-vercel.bat` | Deploys `{{SITE_DIR}}` and checks that the site answers 401 without the password |
| Rebuild the documents first, then publish | `start-vercel.bat rebuild` | Runs `build/rebuild_site.py` (copies the latest html, png, docx and csv from `docs/` and `ToDo/` into `{{SITE_DIR}}/Delivery`, rebuilds the landing page, checks links), then deploys |
| Take the site offline for a while | `pause-vercel.bat` | Visitors see "This review site is paused". Nothing is deleted |
| Bring it back after a pause | `start-vercel.bat` | The full site is published again at the same URL |

There is no delete script on purpose. Deleting the project is done in the Vercel dashboard.

## Token and password

- The scripts read `VERCEL_TOKEN` from `.env` in the project root, and fall back to `{{SITE_DIR}}/.env`.
- The token is passed as an environment variable. It is never put on a command line and the log shows only its first six characters.
- The site password is not used by these scripts. Do not put it in any script or log.
- `.env` files must stay out of the deployment (`{{SITE_DIR}}/.vercelignore`).

## Rebuild needs

`start-vercel.bat rebuild` needs Python on PATH. The build scripts are in `build/`. The page renderer is the one in the shared skills folder (`create-epic-lld/scripts/render_md.py`).

## Notes

- Keep CRLF line endings in the `.bat` files, otherwise `cmd.exe` fails with "The system cannot find the batch label specified".
- First run on a new computer: install Node.js; the script installs the Vercel CLI if it is missing.
