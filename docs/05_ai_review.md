# AI-assisted self-review

This is a review of the implementation produced in the current Codex work session. A separate recorded agent review and student verification remain pending.

| ID | Suggestion | Decision | Reason | Evidence (commit, file, test) |
|---|---|---|---|---|
| R-01 | Use a shared translation catalog | accepted | Improves parity and simplifies rebuilds | tools/content.json; tools/build.py |
| R-02 | Prefer native links and controls | accepted | Visitors can use standard keyboard interactions and the site can work without JavaScript | src/*.html; tools/check_site.py |
| R-03 | Keep public contact at GitHub | accepted | Gives a contact route with no site-side data collection | src/en.html; AC-05 and AC-06 |
| R-04 | Use one page with runtime translation | corrected | Generate three static pages and use native locale navigation to preserve content when scripts are unavailable | docs/03_design.md; src/ru.html |
| R-05 | Add a contact form to collect messages | rejected | Adds data collection and operational work outside the scope | docs/02_content_privacy.md; src/en.html |

The table documents design proposals evaluated during the same work session. It is not a transcript of independently requested exchanges.
