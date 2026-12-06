# Deployment and launch evidence

Status: awaiting an InfinityFree account and public HTTPS subdomain. No public launch date or deployed checks are recorded.

1. Upload index.html, ru.html, en.html and styles.css from src/ directly into the domain’s htdocs directory.
2. Open the canonical HTTPS URL in a private window. Verify KK, RU and EN on desktop and a 375 px viewport, including menu links, contact and styling. Browser scripts can be run with `python3 tools/check_site.py https://YOUR-SUBDOMAIN/`.
3. Save screenshots in docs/evidence/ as hosted-desktop-kk.png and hosted-mobile-en.png, plus the remaining locales where available. Capture the public URL and avoid dashboard, login and private details.
4. Update submission.json with verified values, submission/02_Source.txt, submission/04_Demo.txt and this record. Record the launch date and evidence paths. Rebuild the report and presentation after updating the evidence.
5. Commit, tag the final commit v1.0 and push the branch and tag. Commit IDs are recorded in the form using the resolved tag. The tag avoids a self-referential commit hash inside the release itself.

Hosting limits: activation time and SSL readiness depend on the hosting account. The website needs static file hosting only. Login and test credentials are unnecessary.
