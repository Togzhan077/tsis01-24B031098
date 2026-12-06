"""Generate one static page per portfolio section and language."""
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "tools/content.json").read_text(encoding="utf-8"))
HOME = {"kk": "index.html", "ru": "ru.html", "en": "en.html"}
LANGUAGES = {"kk": "Қазақша", "ru": "Русский", "en": "English"}
VERSION = "3"
SECTIONS = ["education", "subjects", "activities", "projects", "plans", "contact", "privacy"]


def page_name(lang, section):
    if section == "intro":
        return HOME[lang]
    return f"{section}-{lang}.html"


def page_url(lang, section):
    return f"{page_name(lang, section)}?portfolio={VERSION}"


def link(lang, section, text, current=""):
    active = ' aria-current="page"' if section == current else ""
    return f'<a href="{page_url(lang, section)}"{active}>{escape(text)}</a>'


def section_content(lang, section, content, titles):
    if section == "intro":
        return f'''<div class="hero-copy">
        <p class="eyebrow">{escape(content["role"])}</p>
        <h1>{escape(content["name"])}</h1>
        <p class="lead">{escape(content["summary"])}</p>
        <div class="actions">
          <a class="button primary" href="{page_url(lang, "projects")}">{escape(titles["projects"])}</a>
          <a class="button secondary" href="{page_url(lang, "education")}">{escape(titles["education"])}</a>
        </div>
      </div>
      <figure class="portrait"><img src="portrait.jpg" width="1200" height="1600" alt="{escape(content["portrait"])}"></figure>'''
    title, description = content["sections"][SECTIONS.index(section)]
    header = f'<header class="section-heading"><h1>{escape(title)}</h1><p class="lead">{escape(description)}</p></header>'
    if section == "subjects":
        cards = []
        for index, subjects in enumerate(content["courses"], 1):
            semester = f'{content["semester"]} {index}' if lang == "en" else f'{index}-{content["semester"]}' if lang == "kk" else f'{index}-й {content["semester"]}'
            status = f'<p class="status">{escape(content["current"])}</p>' if index == 5 else ""
            items = "".join(f"<li>{escape(subject)}</li>" for subject in subjects)
            cards.append(f'<article class="panel"><h2>{escape(semester)}</h2>{status}<ul class="courses">{items}</ul></article>')
        return header + '<div class="panels">' + "".join(cards) + "</div>"
    if section == "activities":
        items = "".join(f"<li>{escape(item)}</li>" for item in content["hobbies"])
        return header + f'<ul class="hobbies">{items}</ul>'
    if section == "projects":
        projects = []
        for number, (name, summary) in enumerate(zip(content["projectNames"], content["projectDescriptions"], strict=True)):
            repo = f'<a class="text-link" href="https://github.com/Togzhan077/SkillSwap">{escape(content["projectLink"])} ↗</a>' if number == 0 else ""
            projects.append(f'<article class="panel project"><h2>{escape(name)}</h2><p>{escape(summary)}</p>{repo}</article>')
        return header + '<div class="panels">' + "".join(projects) + "</div>"
    if section == "education":
        return header + f'<a class="button primary" href="{page_url(lang, "subjects")}">{escape(titles["subjects"])}</a>'
    if section == "contact":
        return header + f'<a class="button primary" href="https://github.com/Togzhan077">{escape(content["profile"])} ↗</a>'
    return header


for lang, content in CATALOG.items():
    titles = {"intro": content["home"], **dict(zip(SECTIONS, (row[0] for row in content["sections"]), strict=True))}
    for section, title in titles.items():
        buttons = "\n".join(
            f'<form action="{page_name(code, section)}"><input type="hidden" name="portfolio" value="{VERSION}"><button type="submit" lang="{code}" data-testid="lang-{code}" '
            f'aria-pressed="{str(code == lang).lower()}">{label}</button></form>'
            for code, label in LANGUAGES.items()
        )
        navigation = "\n".join(link(lang, key, label, section) for key, label in titles.items() if key != "privacy")
        body = section_content(lang, section, content, titles)
        css_class = "hero" if section == "intro" else "inner"
        html = f"""<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{escape(content['summary'])}">
  <title>{escape(title)} | {escape(content['name'])}</title>
  <link rel="stylesheet" href="styles.css?v=2">
</head>
<body>
  <a class="skip" href="#main">{escape(content['skip'])}</a>
  <header class="top">
    <div class="shell header-line">
      <a class="brand" href="{page_url(lang, "intro")}">{escape(content['name'])}</a>
      <div class="languages" role="group" aria-label="{escape(content['language'])}">{buttons}</div>
    </div>
    <nav class="shell navigation" aria-label="{escape(content['navigation'])}">{navigation}</nav>
  </header>
  <main class="shell" id="main" tabindex="-1">
    <section class="{css_class}" data-section="{section}">{body}</section>
  </main>
  <footer class="shell footer">
    {link(lang, "intro", content["name"])}
    {link(lang, "privacy", titles["privacy"], section)}
  </footer>
</body>
</html>
"""
        (ROOT / "src" / page_name(lang, section)).write_text(html, encoding="utf-8")
