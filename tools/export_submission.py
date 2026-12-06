"""Regenerate the report, AI evidence PDF and presentation from working sources."""
import csv
import json
import re
from html import escape
from pathlib import Path

from PIL import Image as Raster
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
OUT = ROOT / "submission"
META = json.loads((ROOT / "submission.json").read_text(encoding="utf-8"))
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
for name, filename in (("DejaVu", "DejaVuSans.ttf"), ("DejaVuBold", "DejaVuSans-Bold.ttf")):
    pdfmetrics.registerFont(TTFont(name, str(FONT_DIR / filename)))

INK = "#222635"
ACCENT = "#66382c"
STYLES = {
    "title": ParagraphStyle("title", fontName="DejaVuBold", fontSize=28, leading=34, textColor=colors.HexColor(INK), spaceAfter=20),
    "heading": ParagraphStyle("heading", fontName="DejaVuBold", fontSize=15, leading=20, textColor=colors.HexColor(ACCENT), spaceBefore=12, spaceAfter=7),
    "sub": ParagraphStyle("sub", fontName="DejaVuBold", fontSize=11, leading=15, spaceBefore=8, spaceAfter=5),
    "body": ParagraphStyle("body", fontName="DejaVu", fontSize=9.6, leading=14, alignment=TA_LEFT, spaceAfter=6, splitLongWords=True),
}


def para(text, style="body"):
    return Paragraph(escape(text.replace("`", "")).replace("\n", "<br/>"), STYLES[style])


def markdown(path):
    blocks = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        if line.startswith("# "):
            blocks.append(para(line[2:], "heading"))
        elif line.startswith("## "):
            blocks.append(para(line[3:], "sub"))
        elif line.startswith("|"):
            values = [cell.strip() for cell in line.strip("|").split("|")]
            if any(re.search(r"[A-Za-z]", cell) for cell in values):
                blocks.append(para("  /  ".join(values)))
        else:
            blocks.append(para(line))
    return blocks


def file_image(path, max_width=475, max_height=330):
    with Raster.open(path) as raster:
        width, height = raster.size
    ratio = min(max_width / width, max_height / height)
    return Image(str(path), width=width * ratio, height=height * ratio)


def footer(canvas, document):
    canvas.setStrokeColor(colors.HexColor("#ded6ca"))
    canvas.line(48, 43, A4[0] - 48, 43)
    canvas.setFont("DejaVu", 8)
    canvas.setFillColor(colors.HexColor(ACCENT))
    canvas.drawString(48, 27, "TSIS #01   |   Togzhan Sauytbay")
    canvas.drawRightString(A4[0] - 48, 27, str(document.page))


def pdf(name, title, content):
    doc = SimpleDocTemplate(str(OUT / name), title=title, author=META["full_name"], pagesize=A4,
                            leftMargin=48, rightMargin=48, topMargin=49, bottomMargin=56)
    doc.build(content, onFirstPage=footer, onLaterPages=footer)


def read_csv(name):
    with (DOCS / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


requirements = read_csv("requirements.csv")
tests = read_csv("tests.csv")
passed = sum(test["result"] == "PASS" for test in tests)
report = [
    para("Software Engineering · TSIS #01", "sub"),
    para("Trilingual personal portfolio", "title"),
    para(f"{META['full_name']}   |   {META['student_id']}   |   {META['group']}"),
    para(f"Build status: {META['site_url'] or 'Local verification and release preparation'}"),
]
for path in sorted(DOCS.glob("0*.md")):
    report.extend(markdown(path))
report += [PageBreak(), para("Design exhibits", "heading")]
diagram_titles = {
    "sequence": "Language switching sequence",
    "components": "Component architecture",
    "sitemap": "Sitemap",
    "desktop": "Desktop wireframe",
    "mobile": "Mobile wireframe",
}
for key, title in diagram_titles.items():
    png = DOCS / "diagrams" / f"{key}.png"
    report.append(para(title, "sub"))
    if png.exists():
        report.append(file_image(png, max_height=180))
    report.append(para(f"Editable source: docs/diagrams/{key}.mmd"))
report += [PageBreak(), para("Requirements and acceptance criteria", "heading")]
for row in requirements:
    report.append(para(f"{row['id']}  |  Iteration {row['iteration']}  |  {row['text']}"))
report += [PageBreak(), para(f"Traceability and results · {passed}/{len(tests)} passed", "heading")]
for row in tests:
    trace = f" / {row['ac_id']}" if row["ac_id"] else ""
    report.extend([
        para(f"{row['test_id']}{trace} · {row['result']} · {row['date']}", "sub"),
        para(f"{row['steps']}\nExpected: {row['expected']}\nObserved: {row['actual']}"),
    ])
    if row["evidence"]:
        report.append(para(row["evidence"]))
for name in ("local-desktop-kk.png", "local-mobile-en.png", "hosted-desktop-kk.png", "hosted-mobile-en.png"):
    path = DOCS / "evidence" / name
    if path.exists():
        report.extend([PageBreak(), para(name, "heading"), file_image(path, max_height=570)])
pdf("01_Report.pdf", "Trilingual personal portfolio report", report)

ai = [
    para("Software Engineering · TSIS #01", "sub"),
    para("AI workflow evidence", "title"),
    para("The following pages contain the available project interaction record and the current evidence status."),
]
for exchange in sorted((ROOT / "ai").glob("exchange-*.md")):
    ai.extend([para(exchange.stem, "heading"), *markdown(exchange)])
ai.extend([PageBreak(), *markdown(DOCS / "05_ai_review.md")])
pdf("03_AI_Evidence.pdf", "AI workflow evidence", ai)

deck = Presentation()
deck.slide_width = Inches(13.333)
deck.slide_height = Inches(7.5)
blank = deck.slide_layouts[6]


def color(hex_value):
    return RGBColor.from_string(hex_value.lstrip("#").upper())


def textbox(slide, name, content, x, y, w, h, size, hue=INK, bold=False, family="Aptos"):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    shape.name = name
    frame = shape.text_frame
    frame.word_wrap = True
    frame.margin_left = frame.margin_right = Inches(0)
    frame.margin_top = Inches(0.03)
    frame.text = content
    for paragraph in frame.paragraphs:
        paragraph.font.name = family
        paragraph.font.size = Pt(size)
        paragraph.font.bold = bold
        paragraph.font.color.rgb = color(hue)
        paragraph.space_after = Pt(11)
    return shape


def box(slide, x, y, w, h, hue):
    tile = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    tile.fill.solid()
    tile.fill.fore_color.rgb = color(hue)
    tile.line.fill.background()
    return tile


def slide_base(title=None):
    slide = deck.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color("#f9f7f2")
    if title:
        textbox(slide, "Title", title, .7, .52, 12, .8, 34, INK, True, "Georgia")
        box(slide, .7, 1.48, 11.9, .045, ACCENT)
    textbox(slide, "Footer", "TSIS #01   |   Togzhan Sauytbay", .7, 7.02, 11.8, .35, 11, ACCENT)
    return slide


def image_to_slide(slide, path, x, y, max_width, max_height):
    with Raster.open(path) as raster:
        width, height = raster.size
    scale = min(max_width / width, max_height / height)
    slide.shapes.add_picture(str(path), Inches(x), Inches(y), width=Inches(width * scale), height=Inches(height * scale))


cover = slide_base()
box(cover, .7, 1.04, 11.9, 5.35, "#efe3d6")
textbox(cover, "Subtitle", "SOFTWARE ENGINEERING", 1.18, 1.62, 8, .42, 17, ACCENT, True)
textbox(cover, "Title", "Trilingual personal\nportfolio", 1.15, 2.28, 8, 2.04, 52, INK, True, "Georgia")
textbox(cover, "Author", f"{META['full_name']}   |   {META['group']}", 1.2, 5.17, 9, .55, 20)
box(cover, 9.57, 2.22, 2.14, 2.15, ACCENT)
textbox(cover, "Portfolio monogram", "TS", 9.99, 2.75, 1.5, 1.2, 58, "#ffffff", False, "Georgia")
cover.notes_slide.notes_text_frame.text = "This is my TSIS project. It is my personal website in Kazakh, Russian and English."


def panels(title, items, notes):
    slide = slide_base(title)
    for i, (heading, body) in enumerate(items):
        x = .7 + i * 4.03
        box(slide, x, 2.0, 3.83, 3.65, "#efe3d6" if i == 0 else "#fffefa")
        textbox(slide, "Panel heading", heading, x+.22, 2.28, 3.4, .65, 22, ACCENT, True)
        textbox(slide, "Panel body", body, x+.22, 3.02, 3.4, 2.25, 19)
    slide.notes_slide.notes_text_frame.text = notes


panels("Two iterations shaped the portfolio", [
    ("Baseline", "Define the audience, scope, requirements, privacy boundaries and acceptance criteria."),
    ("Prototype", "Generate three pages from one translation catalog. Add semantic sections and responsive CSS."),
    ("Quality", "Check language, navigation, layout and privacy. Record the observed results and pending release work."),
], "First I planned the content and privacy. Then I built the pages and checked the main requirements.")

feature = slide_base("One portfolio in three languages")
textbox(feature, "Feature summary", "Kazakh, Russian and English\n\nEducation and coursework\n\nSkillSwap and future plans\n\nGitHub contact and privacy", .72, 2.13, 4.5, 4, 21)
screenshot = DOCS / "evidence/local-desktop-kk.png"
if screenshot.exists():
    image_to_slide(feature, screenshot, 5.32, 1.95, 7.26, 4.7)
else:
    box(feature, 5.4, 2.0, 7.1, 3.9, "#efe3d6")
    textbox(feature, "Architecture summary", "Translation catalog\n↓\nThree static HTML pages\n↓\nOne shared stylesheet", 5.8, 2.48, 6.4, 3, 25, ACCENT)
feature.notes_slide.notes_text_frame.text = "I can switch languages at the top of each page. The same sections are available in every language."

panels("Static pages reduce deployment complexity", [
    ("Language", "Native controls open localized pages and the browser receives the correct document language."),
    ("Design", "A shared generator keeps navigation, sections and translated metadata consistent."),
    ("Privacy", "No registration or data collection. The contact section links to a public GitHub profile."),
], "I used static HTML and CSS. The website works without JavaScript and does not collect contact details.")

panels("The report traces checks to requirements", [
    ("Traceability", "The requirements and test CSVs connect every acceptance criterion to a performed check."),
    ("Test results", f"{passed} of {len(tests)} recorded checks passed. Evidence and the test runner are in the repository."),
    ("Launch", "InfinityFree HTTPS verification, a peer usability session and teacher evidence are tracked separately."),
], "The report shows what was checked. The repository includes the working evidence and the steps needed for the final release.")
deck.save(OUT / "05_presentation.pptx")
