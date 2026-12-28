# create-test-data changelog

## 1.2 (27 Dec 2026)
- Documented: when the contract is split in several files (one per base path) join them first with `create-openapi-contract/scripts/merge_contracts.py` and point `api.contract` at the merged file. Items the API cannot create (a role granted by the platform, an uploaded file the API only accepts from a person, a certificate issued by a rule) are listed in the set's `notes`, not in `entities`, so the seed script stays honest; the index shows them as 'not seedable'.

## 1.1 (11 Dec 2026)
- Generic wording (tenant or company, actor or role); sample-files data set with `make_sample_pdfs.py` and a manifest.
- Contract-driven seed and reset (`seed_test_data.py`, `reset_test_data.py`, `testdata_lib.py`) with environment guard, `--dry-run`, `runOrder`, `as`, `after`, `find`, `remove`.
- `check_test_data.py` (rules D1 to D11) with `--phase planning`.
- Templates `references/datasets-template.json` and `references/index-template.md`; `scripts/test_skill.py` (7 cases).
- v1.0 kept in `archive/v1.0/`.

## 1.0 (30 Nov 2026)
- First version.
