"""Check generated HTML, translation coverage, assets and traceability."""
import csv
import json
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

from bs4 import BeautifulSoup

root = Path(__file__).resolve().parents[1]
site = root / "src"
pages = {"kk": "index.html", "ru": "ru.html", "en": "en.html"}
section_ids = ["intro", "education", "subjects", "activities", "projects", "plans", "contact", "privacy"]
catalog = json.loads((root / "tools/content.json").read_text(encoding="utf-8"))
results = []


def check(ac, category, steps, expected, actual, ok):
    results.append([f"T-{len(results)+1:02}", ac, category, steps, expected, actual, "PASS" if ok else "FAIL",
                    date.today().isoformat(), "docs/evidence/static-test-run.txt", ""])


for lang, filename in pages.items():
    source = (site / filename).read_text(encoding="utf-8")
    page = BeautifulSoup(source, "html.parser")
    actual_lang = page.html.get("lang")
    controls = {
        button["data-testid"]: button.find_parent("form")["action"]
        for button in page.select("form button[data-testid]")
    }
    expected_controls = {f"lang-{key}": name for key, name in pages.items()}
    check("AC-01", "language", f"Inspect {filename} and all three native language destinations",
          "Correct html lang and three existing destinations", f"{actual_lang}; {controls}",
          actual_lang == lang and controls == expected_controls and all((site / name).is_file() for name in controls.values()))
    sections = {tag["data-section"]: tag for tag in page.select("[data-section]")}
    check("", "structure", f"Inspect {filename} section markers and metadata",
          "Eight sections, one H1, UTF-8, viewport, localized title and description",
          f"{len(sections)} sections; {page.title.get_text()}",
          list(sections) == section_ids and len(page.select("h1")) == 1 and bool(page.select_one('meta[charset="utf-8"]'))
          and bool(page.select_one('meta[name="viewport"]')) and page.title.get_text().startswith(catalog[lang]["name"])
          and page.select_one('meta[name="description"]')["content"] == catalog[lang]["summary"])
    missing = [a["href"] for a in page.select('a[href^="#"]') if not page.find(id=a["href"][1:])]
    check("", "navigation", f"Resolve all section and skip links in {filename}", "All fragment targets exist",
          str(missing) if missing else "All fragment targets found", not missing)
    stylesheet = page.select_one('link[rel="stylesheet"]')["href"]
    violations = [tag for tag in page.select("[src], [href]") if urlparse(tag.get("src", tag.get("href"))).scheme == "http"]
    payload = (site / filename).stat().st_size + (site / stylesheet).stat().st_size
    check("", "assets", f"Inspect stylesheet, alt text, external schemes and payload in {filename}",
          "One local stylesheet, no HTTP references, no missing alt and <100 KB",
          f"{payload} bytes; {len(violations)} insecure references",
          (site / stylesheet).is_file() and not violations and not page.select("img:not([alt])") and payload < 100000)
    expected_text = [catalog[lang]["summary"]] + [item[1] for item in catalog[lang]["sections"]]
    matching = [sections[key].select("p")[-1 if key == "intro" else 0].get_text() == phrase
                for key, phrase in zip(section_ids, expected_text)]
    check("", "content", f"Compare the {lang} version to all eight catalog descriptions", "Eight exact matches",
          f"{sum(matching)}/8 matches", all(matching))

english = BeautifulSoup((site / pages["en"]).read_text(encoding="utf-8"), "html.parser")
for ac, keys in (("AC-02", ("education", "subjects")), ("AC-03", ("activities", "projects")), ("AC-04", ("plans",))):
    found = [key for key in keys if english.select_one(f'nav a[href="#{key}"]') and english.select_one(f'#{key} p').get_text(strip=True)]
    check(ac, "content", f"Verify section links and copy for {', '.join(keys)}", ", ".join(keys), ", ".join(found), found == list(keys))
contact = english.select_one("#contact a")["href"]
check("AC-05", "links", "Inspect GitHub contact destination", "Expected HTTPS profile", contact, contact == "https://github.com/Togzhan077")
privacy = english.select_one("#privacy p").get_text()
check("AC-06", "privacy", "Check disclosure and absence of personal-input controls", "Disclosure and zero inputs",
      f"{len(english.select('input,textarea,select'))} inputs; disclosure present",
      "collects no contact details" in privacy and "uses no analytics" in privacy and not english.select("input,textarea,select"))
with (root / "docs/tests.csv").open("w", encoding="utf-8", newline="") as stream:
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["test_id", "ac_id", "category", "steps", "expected", "actual", "result", "date", "evidence", "fix"])
    writer.writerows(results)
for result in results:
    print(f"{result[0]} {result[6]} | {result[3]} | {result[5]}")
print(f"{sum(row[6] == 'PASS' for row in results)}/{len(results)} static checks passed")
raise SystemExit(any(row[6] == "FAIL" for row in results))
