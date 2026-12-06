import json
from html import escape
from pathlib import Path

root = Path(__file__).resolve().parents[1]
catalog = json.loads((root / "tools/content.json").read_text(encoding="utf-8"))
pages = {"kk": "index.html", "ru": "ru.html", "en": "en.html"}
labels = {"kk": "Қазақша", "ru": "Русский", "en": "English"}
section_ids = ["education", "subjects", "activities", "projects", "plans", "contact", "privacy"]

for lang, content in catalog.items():
    assert len(content["sections"]) == len(section_ids)
    sections = list(zip(section_ids, content["sections"]))
    controls = "\n".join(
        f'<form action="{page}"><button type="submit" lang="{code}" data-testid="lang-{code}" '
        f'aria-pressed="{str(code == lang).lower()}">{labels[code]}</button></form>'
        for code, page in pages.items()
    )
    navigation = "\n".join(f'<a href="#{key}">{escape(title)}</a>' for key, (title, _) in sections)
    cards = []
    for key, (title, description) in sections:
        extra = ""
        if key == "contact":
            extra = f'<p><a class="profile" href="https://github.com/Togzhan077">{escape(content["profile"])} ↗</a></p>'
        cards.append(
            f'<section class="card" id="{key}" data-section="{key}"><h2>{escape(title)}</h2>'
            f'<p>{escape(description)}</p>{extra}</section>'
        )
    cards_html = "\n".join(cards)
    html = f"""<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{escape(content['summary'])}">
  <title>{escape(content['name'])} | {escape(content['role'])}</title>
  <link rel="stylesheet" href="styles.css">
</head>
<body>
  <a class="skip" href="#main">{escape(content['skip'])}</a>
  <header class="shell top">
    <a class="brand" href="{pages[lang]}">{escape(content['name'])}</a>
    <div class="languages" role="group" aria-label="{escape(content['language'])}">
      {controls}
    </div>
  </header>
  <main class="shell" id="main" tabindex="-1">
    <section class="hero" data-section="intro">
      <div><p class="role">{escape(content['role'])}</p>
      <h1>{escape(content['name'])}</h1>
      <p class="summary">{escape(content['summary'])}</p></div>
      <span class="monogram" aria-hidden="true">TS</span>
    </section>
    <nav aria-label="{escape(content['navigation'])}">{navigation}</nav>
    <div class="grid">{cards_html}</div>
  </main>
</body>
</html>
"""
    (root / "src" / pages[lang]).write_text(html, encoding="utf-8")
