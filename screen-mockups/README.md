# screen-mockups

Role-wise wireframes and clickable screen mockups from an Information Architecture, with customer queries and review
comments. Works with an FRD master (for example from the frd-from-transcript skill) or a standalone project file.

```
SKILL.md                     what to do, in order (read first)
reference/mockups.md         screen list, configuration, kit parts, content rules, clickable mockups, checks
reference/review.md          review comments: what reviewers can do, set-up on Vercel, local testing
scripts/
  project.py                 the project file (FRD master or standalone): read, add wireframes and customer queries
  new_project.py             an empty standalone project file
  render_mockups.py          pages, role x screen matrix, customer-inputs and review-comments registers
  check_mockups.py           consistency checks
  install_review_api.py      puts the review service next to the site
  review_dev_server.js       the site and the review service locally (no Vercel)
  mockup_fonts.py            bundled web fonts
assets/kit/                  WfKit.jsx (shell, parts, page), Interact.jsx (clickable), Review.jsx, CSS, vendor/ (React, Babel, Lucide)
assets/review-api/           api/review.js (Vercel function) and package.json
assets/fonts/                Inter, Source Serif 4, JetBrains Mono, Barlow Semi Condensed, IBM Plex Mono (SIL OFL 1.1)
samples/acme/                fictional standalone example: python3 samples/acme/build_sample.py /tmp/acme
```

Licence: see `LICENSE`. React, Babel and Lucide carry their own licences in `assets/kit/vendor/`.
