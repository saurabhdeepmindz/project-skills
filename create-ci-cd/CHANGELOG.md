# create-ci-cd changelog

## 1.1 (28 Dec 2026)
A front end gets the stage `screenChecks` (unit tests, structure rule F20, production build, screen comparison, Storybook build); `check_cicd.py` requires it. Before this, a front end using `test:unit` had no test run at all. Not yet run on a build server.

## 1.0 (12 Dec 2026)
Defined from a placeholder. Settings-driven Jenkinsfile (GitHub Actions optional), secret scan and update files, Dockerfile per service, developer compose, branch-rules reader, `init_cicd.py` and `check_cicd.py`. No deploy stage. Model: the pipeline of an earlier project that built, scanned and imaged but did not deploy.

## 0.1 (9 Dec 2026)
Placeholder. Kept in `archive/v0.1/SKILL.md`.
