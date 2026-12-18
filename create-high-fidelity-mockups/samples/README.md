# Sample: three IAs built with the kit

`demo-build/` is a build folder (as `scripts/new_project.py` creates it, with three IA folders filled in):

| Folder | Shows |
|---|---|
| `02-Approver` | a sign-in IA: dashboard with three states, an action screen with a dialog state and a returned state, review page with decisions |
| `03-Second-Approver` | a variant IA: `variant_of` 02, own screen ids (`sid_code` SAP), own menu - no page modules of its own |
| `05-Tracker` | a capability IA: no login of its own, reached from the Approver menu and dashboard card |

```bash
python ../kit/build.py demo-build                 # writes demo-HighFidelityMockups/<folder>/...
node ../scripts/shoot_states.js demo-HighFidelityMockups/02-Approver shots --sizes 1440x900,390x844
python ../scripts/check_links.py demo-HighFidelityMockups
```

`check_links.py` reports the wireframe, IA-picture and login links as missing - the sample has no wireframes or login
set. In a real project those files are copied in (Phase B step 4) and the check must reach 0.
