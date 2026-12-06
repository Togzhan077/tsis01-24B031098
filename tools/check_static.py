"""Inspect the complete static portfolio and verify every local destination."""
from pathlib import Path
from urllib.parse import urlsplit

from bs4 import BeautifulSoup

site = Path(__file__).resolve().parents[1] / "src"
sections = ("intro", "education", "subjects", "activities", "projects", "plans", "contact", "privacy")
home = {"kk": "index.html", "ru": "ru.html", "en": "en.html"}
failures = []


def route(section, language):
    return home[language] if section == "intro" else f"{section}-{language}.html"


def verify(condition, message):
    if not condition:
        failures.append(message)


for language in home:
    for section in sections:
        filename = route(section, language)
        document = BeautifulSoup((site / filename).read_text(encoding="utf-8"), "html.parser")
        verify(document.html.get("lang") == language, f"{filename}: incorrect language")
        markers = [item["data-section"] for item in document.select("[data-section]")]
        verify(markers == [section], f"{filename}: incorrect page section")
        verify(len(document.select("h1")) == 1 and document.title.get_text(strip=True), f"{filename}: missing heading or title")
        verify(document.select_one('meta[charset="utf-8"]') and document.select_one('meta[name="viewport"]'), f"{filename}: metadata missing")
        controls = {item["data-testid"]: item.find_parent("form")["action"] for item in document.select("form button[data-testid]")}
        verify(controls == {f"lang-{code}": route(section, code) for code in home}, f"{filename}: invalid locale destinations")
        verify(len(document.select('button[aria-pressed="true"]')) == 1, f"{filename}: current language marker invalid")
        verify(not document.select("img:not([alt]), img[alt='']"), f"{filename}: missing image description")
        for item in document.select("[src], [href], form[action]"):
            target = item.get("src", item.get("href", item.get("action")))
            url = urlsplit(target)
            verify(url.scheme != "http", f"{filename}: insecure link {target}")
            if not url.scheme and url.path:
                verify((site / url.path).is_file(), f"{filename}: missing local file {target}")
            if not url.path and url.fragment:
                verify(document.find(id=url.fragment), f"{filename}: missing fragment {target}")
        if section == "subjects":
            verify([len(card.select("li")) for card in document.select(".panel")] == [6, 5, 6, 6, 6], f"{filename}: semesters incomplete")
for failure in failures:
    print(f"FAIL | {failure}")
print(f"{len(sections) * len(home)} static routes inspected; {len(failures)} failures")
raise SystemExit(bool(failures))
