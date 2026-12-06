"""Run Chromium acceptance checks against a separately served site."""
import csv
import os
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
evidence = root / "docs/evidence"
target = sys.argv[1].rstrip("/") + "/" if len(sys.argv) > 1 else "http://127.0.0.1:8000/"
label = "hosted" if urlparse(target).scheme == "https" else "local"
pages = {"kk": "", "ru": "ru.html", "en": "en.html"}
sections = ["intro", "education", "subjects", "activities", "projects", "plans", "contact", "privacy"]
rows = []


def record(ac, category, steps, expected, ok, actual, image=""):
    rows.append([
        f"T-{len(rows)+1:02}", ac, category, steps, expected, str(actual),
        "PASS" if ok else "FAIL", date.today().isoformat(), image, "",
    ])


def navigate(page, key):
    return page.goto(target + pages[key], wait_until="load")


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(
        executable_path=os.environ.get("CHROMIUM"),
        args=["--no-sandbox"],
    )
    desktop = browser.new_page(viewport={"width": 1365, "height": 900})
    mobile = browser.new_page(viewport={"width": 375, "height": 812}, is_mobile=True, has_touch=True)
    errors = []
    for page in (desktop, mobile):
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("response", lambda response: errors.append(f"{response.status}: {response.url}") if response.status >= 400 else None)
    for key in pages:
        navigate(desktop, "kk")
        desktop.get_by_test_id(f"lang-{key}").click()
        desktop.wait_for_load_state("load")
        detected = desktop.locator("html").get_attribute("lang")
        record("AC-01", "language", f"Select {key} with the visible language button", key, detected == key, detected)
        for profile, page in (("desktop", desktop), ("mobile", mobile)):
            navigate(page, key)
            filename = f"{label}-{profile}-{key}.png"
            page.screenshot(path=evidence / filename, animations="disabled")
            actual = page.evaluate("({width: document.documentElement.clientWidth, scroll: document.documentElement.scrollWidth})")
            record("", "responsive", f"Measure {key} at {profile} width", "No horizontal overflow", actual["width"] == actual["scroll"], actual, f"docs/evidence/{filename}")
    navigate(desktop, "en")
    for group, ac in ((["education", "subjects"], "AC-02"), (["activities", "projects"], "AC-03"), (["plans"], "AC-04")):
        seen = []
        for key in group:
            desktop.locator(f'nav a[href="#{key}"]').click()
            panel = desktop.locator(f'[data-section="{key}"]')
            if desktop.evaluate("location.hash") == f"#{key}" and panel.is_visible() and panel.locator("p").inner_text():
                seen.append(key)
        record(ac, "navigation", f"Follow links for {', '.join(group)}", ", ".join(group), seen == group, ", ".join(seen))
    profile_url = desktop.locator('[data-section="contact"] a').get_attribute("href")
    record("AC-05", "links", "Inspect contact link target", "Public HTTPS GitHub profile", profile_url == "https://github.com/Togzhan077", profile_url)
    privacy = desktop.locator('[data-section="privacy"] p').inner_text()
    contact_fields = desktop.locator("input,textarea,select").count()
    record("AC-06", "privacy", "Read disclosure and inspect input fields", "No contact collection or analytics", "collects no contact details" in privacy and "uses no analytics" in privacy and contact_fields == 0, f"{contact_fields} input fields; disclosure covers contact data and analytics")
    navigate(desktop, "en")
    desktop.keyboard.press("Tab")
    focused = desktop.locator(":focus").inner_text()
    desktop.keyboard.press("Enter")
    focus_target = desktop.locator(":focus").get_attribute("id")
    record("", "accessibility", "Tab to the skip link and activate it", "Focus moves to main", focused == "Skip to main content" and focus_target == "main", f"{focused} -> {focus_target}")
    no_js = browser.new_page(java_script_enabled=False)
    navigate(no_js, "en")
    no_js.get_by_test_id("lang-ru").click()
    active = no_js.locator("html").get_attribute("lang")
    record("", "graceful failure", "Disable JS and switch EN to RU", "RU page opens", active == "ru", active)
    for key in pages:
        navigate(desktop, key)
        markers = desktop.locator("[data-section]").evaluate_all("(elements) => elements.map(item => item.dataset.section)")
        meta_ok = desktop.locator('meta[charset="utf-8"], meta[name="viewport"], meta[name="description"]').count() == 3
        record("", "structure", f"Check {key} headings, metadata, markers and alt text", "Eight sections and valid metadata", markers == sections and meta_ok and bool(desktop.title()) and desktop.locator("img:not([alt])").count() == 0, f"{len(markers)} sections; {desktop.title()}")
    maximum = max((root / "src" / name).stat().st_size for name in ("index.html", "ru.html", "en.html"))
    payload = maximum + (root / "src/styles.css").stat().st_size
    record("", "performance", "Sum largest HTML and shared stylesheet", "Source payload below 100 KB", payload < 100000, f"{payload} bytes before HTTP overhead")
    record("", "assets", "Observe document and stylesheet loading across all pages", "No HTTP failures or page errors", not errors, errors or "No HTTP or page errors")
    if label == "hosted":
        response = navigate(desktop, "kk")
        record("", "deployment", "Open the canonical public home page in Chromium", "HTTPS and status 200", response.status == 200 and desktop.url.startswith("https://"), f"{response.status} {desktop.url}")
    browser.close()

dest = root / "docs/tests.csv" if label == "local" else evidence / "hosted-tests.csv"
with dest.open("w", encoding="utf-8", newline="") as out:
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["test_id", "ac_id", "category", "steps", "expected", "actual", "result", "date", "evidence", "fix"])
    writer.writerows(rows)
print(f"{sum(row[6] == 'PASS' for row in rows)}/{len(rows)} passed ({label})")
raise SystemExit(any(row[6] == "FAIL" for row in rows))
