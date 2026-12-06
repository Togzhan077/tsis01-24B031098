# Testing and security

The redesigned portfolio passed 66 Chromium checks on a local server. The checks cover all 24 localized pages, separate section navigation, language changes on the same section, 375 CSS pixel layout on every page, portrait loading, keyboard navigation, privacy, the SkillSwap link and local assets. The detailed results are in tests.csv, and six local screenshots are in evidence/. The companion static inspection checked all 24 routes with no failures.

On the public launch, desktop Chromium verified the revised burgundy design and portrait in Kazakh, Russian and English, the dedicated education page, five coursework lists with 29 entries, and both project cards. Hosted mobile evidence and a second browser remain pending.

## Peer testing

Ask a peer to switch languages on the coursework page, find both projects, and try the navigation on a phone. Record the date, device, tasks and observed results. This interaction has not been recorded.

## Security

The site requests no account, collects no contact details and uses no analytics. The approved portrait and stylesheet load from the same host. GitHub is used for the project and profile links.
