# Testing and security

The generated release passed 21 Chromium browser checks on a local static HTTP server. The tests cover language controls, document languages, rendered layout at 375 and 1365 CSS pixels, navigation, GitHub link target, privacy disclosure, the keyboard skip link, operation without JavaScript, metadata, payload size and successful asset loading. The traceability results are in tests.csv. Six unedited browser screenshots are in docs/evidence/ and are labeled local. Twenty separate source checks also passed and are preserved in docs/evidence/static-test-run.txt.

To reproduce the browser checks, serve src/ using a local Python HTTP server and run python3 tools/check_site.py. Install Playwright and its Chromium build, or set CHROMIUM to a compatible browser executable. On 6 December 2026, all three public HTTPS desktop pages rendered with the expected language, title, eight sections and shared CSS. The hosted 375 px run, hosted screenshots and a second browser remain pending.

## Peer testing

Ask a peer to switch languages, find education and the contact link, and try the page on a phone. Record date, device, tasks, actual observations and fixes. This interaction has not occurred.

## Security and dependability

No input field collects visitor data, there is no login, and no client-side storage or tracking is used. Language forms perform native navigation to local HTML files. Assets are local and the GitHub profile link is HTTPS. Preserve Git history for backups. Confirm HTTPS, response success and certificate validity once InfinityFree is serving the canonical URL.
