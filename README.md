# TSIS #01 · Togzhan Sauytbay

A personal portfolio for the Software Engineering course, in Kazakh, Russian and English. The eight sections have separate URLs in each language. The site covers KBTU education, coursework, activities, SkillSwap, plans, contact and privacy.

## Run locally

From the repository root, run `python3 tools/build.py` to regenerate the site, then `python3 -m http.server 8000 --directory src` and open the local server on port 8000. The website itself needs no runtime dependencies.

## Repository map

- `src/` contains the deployment files. Upload its contents to InfinityFree `htdocs`.
- `tools/` contains the shared content catalog, site generator and browser checks.
- `docs/` contains requirements, diagrams, testing and evidence.
- `ai/` contains available AI records and evidence status.
- `submission/` contains the five submission files.
- `submission.json` stores release metadata.

Use HTTPS for public links. Keep credentials and private data out of source and history.
