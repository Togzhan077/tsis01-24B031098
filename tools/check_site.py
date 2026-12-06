"""Run the portfolio's functional acceptance checks in Chromium."""
import csv
import os
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urljoin, urlparse

from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
evidence = root / "docs/evidence"
target = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000/").rstrip("/") + "/"
hosted = urlparse(target).scheme == "https"
home = {"kk": "index.html", "ru": "ru.html", "en": "en.html"}
sections = ("intro", "education", "subjects", "activities", "projects", "plans", "contact", "privacy")
rows = []


def route(section, lang):
    return home[lang] if section == "intro" else f"{section}-{lang}.html"


def record(ac, category, steps, expected, ok, actual, screenshot=""):
    rows.append([f"T-{len(rows)+1:02}", ac, category, steps, expected, str(actual),
                 "PASS" if ok else "FAIL", date.today().isoformat(), screenshot, ""])


def open_page(page, section, lang):
    path = "" if hosted and section == "intro" and lang == "kk" else route(section, lang)
    return page.goto(urljoin(target, path), wait_until="load")


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=os.environ.get("CHROMIUM"), args=["--no-sandbox"])
    desktop = browser.new_page(viewport={"width": 1365, "height": 900})
    mobile = browser.new_page(viewport={"width": 375, "height": 812}, is_mobile=True, has_touch=True)
    errors = []
    for page in (desktop, mobile):
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("response", lambda response: errors.append(str(response.status) + " " + response.url) if response.status >= 400 and not response.url.endswith("favicon.ico") else None)
    for section in sections:
        for lang in home:
            open_page(desktop, section, lang)
            for code in home:
                assert desktop.get_by_test_id(f"lang-{code}").is_visible()
            found = desktop.locator("[data-section]").evaluate_all("(nodes) => nodes.map(node => node.dataset.section)")
            record("", "routing", f"Open {section} in {lang}", "One section and matching language",
                   found == [section] and desktop.locator("html").get_attribute("lang") == lang, found)
    for lang in home:
        open_page(desktop, "subjects", "kk")
        desktop.get_by_test_id(f"lang-{lang}").click()
        desktop.locator(f'html[lang="{lang}"]').wait_for(state="attached")
        record("AC-01", "language", f"Switch coursework to {lang}", "Same section in chosen language",
               desktop.locator("[data-section=subjects] .panel").count() == 5, desktop.url)
        for section in sections:
            open_page(mobile, section, lang)
            width = mobile.evaluate("document.documentElement.clientWidth")
            scroll = mobile.evaluate("document.documentElement.scrollWidth")
            record("", "responsive", f"Inspect {section} in {lang} at 375px", "375px with no horizontal overflow",
                   width == scroll == 375, f"viewport {width}, content {scroll}")
        for label, page in (("desktop", desktop), ("mobile", mobile)):
            open_page(page, "intro", lang)
            name = f'{"hosted" if hosted else "local"}-{label}-{lang}.png'
            page.screenshot(path=evidence / name, animations="disabled")
            result = page.locator(".portrait img").evaluate("(img) => img.complete && img.naturalWidth > 0")
            record("", "media", f"Load portrait in {lang} on {label}", "Photo loads and has localized alt text",
                   result and bool(page.locator(".portrait img").get_attribute("alt")), result, f"docs/evidence/{name}")
    for ac, keys in (("AC-02", ("education", "subjects")), ("AC-03", ("activities", "projects")), ("AC-04", ("plans",))):
        open_page(desktop, "intro", "en")
        seen = []
        for key in keys:
            desktop.locator(f'nav a[href^="{route(key, "en")}?"]').click()
            desktop.locator(f"[data-section={key}]").wait_for()
            if desktop.locator("[data-section]").count() == 1:
                seen.append(key)
        record(ac, "navigation", f"Follow navigation to {', '.join(keys)}", "Only selected section opens",
               seen == list(keys), seen)
    open_page(desktop, "contact", "en")
    profile = desktop.locator("[data-section=contact] a").get_attribute("href")
    record("AC-05", "links", "Inspect the contact URL", "Public GitHub profile", profile == "https://github.com/Togzhan077", profile)
    open_page(desktop, "privacy", "en")
    privacy = desktop.locator("[data-section=privacy]").inner_text()
    record("AC-06", "privacy", "Read the disclosure", "No contact data collection or analytics",
           "collects no contact details" in privacy and "uses no analytics" in privacy, privacy)
    open_page(desktop, "intro", "en")
    desktop.keyboard.press("Tab")
    focused = desktop.locator(":focus").inner_text()
    desktop.keyboard.press("Enter")
    record("", "accessibility", "Use the keyboard skip link", "Focus moves to main",
           focused == "Skip to main content" and desktop.locator(":focus").get_attribute("id") == "main", focused)
    open_page(desktop, "projects", "en")
    project = desktop.get_by_role("link", name="View the SkillSwap repository", exact=False).get_attribute("href")
    record("", "links", "Inspect the SkillSwap repository link", "HTTPS SkillSwap repository",
           project == "https://github.com/Togzhan077/SkillSwap", project)
    payload = max((root / "src" / name).stat().st_size for name in home.values())
    payload += sum((root / "src" / name).stat().st_size for name in ("portrait.jpg", "styles.css"))
    record("", "performance", "Measure home HTML, portrait and CSS", "Below 250 KB",
           payload < 250000, f"{payload} bytes")
    record("", "assets", "Observe document and asset requests", "No page errors or HTTP failures", not errors, errors or "None")
    browser.close()

dest = evidence / "hosted-tests.csv" if hosted else root / "docs/tests.csv"
with dest.open("w", encoding="utf-8", newline="") as out:
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["test_id", "ac_id", "category", "steps", "expected", "actual", "result", "date", "evidence", "fix"])
    writer.writerows(rows)
print(f"{sum(row[6] == 'PASS' for row in rows)}/{len(rows)} browser checks passed")
raise SystemExit(any(row[6] == "FAIL" for row in rows))
