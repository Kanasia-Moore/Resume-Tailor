from __future__ import annotations

import html
import json
from pathlib import Path

from validate_resume import validate, write_hyperlink_report


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
TEMPLATE_DIR = ROOT / "templates"
OUTPUT_DIR = ROOT / "output"
DEFAULT_MASTER = DATA_DIR / "master_resume.json"
DEFAULT_TAILORED = DATA_DIR / "tailored_resume.json"
DEFAULT_TEMPLATE = TEMPLATE_DIR / "resume.html"
DEFAULT_CSS = TEMPLATE_DIR / "resume.css"
DEFAULT_HTML = OUTPUT_DIR / "tailored_resume.html"
DEFAULT_PDF = OUTPUT_DIR / "tailored_resume.pdf"
DEFAULT_REPORT = OUTPUT_DIR / "hyperlink_report.json"


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def esc(value: str | None) -> str:
    return html.escape(str(value or ""), quote=True)


def anchor(link: dict | None) -> str:
    if not link or not link.get("url"):
        return ""
    return f'<a href="{esc(link["url"])}">{esc(link.get("label") or link["url"])}</a>'


TITLE_CASE_EXCEPTIONS = {
    "sop": "SOP",
    "sops": "SOPs",
    "api": "API",
    "ats": "ATS",
    "bigquery": "BigQuery",
    "bi": "BI",
    "bpo": "BPO",
    "csv": "CSV",
    "gmail": "Gmail",
    "github": "GitHub",
    "google": "Google",
    "hr": "HR",
    "html": "HTML",
    "kpi": "KPI",
    "looker": "Looker",
    "microsoft": "Microsoft",
    "mysql": "MySQL",
    "n8n": "n8n",
    "pdf": "PDF",
    "python": "Python",
    "r": "R",
    "sla": "SLA",
    "sql": "SQL",
    "tableau": "Tableau",
    "wgu": "WGU",
}

SKILL_CATEGORY_ALIASES = {
    "tools/languages": "Tools/Languages",
    "tools/language": "Tools/Languages",
    "tools & languages": "Tools/Languages",
    "tools and languages": "Tools/Languages",
    "tools & platforms": "Tools/Languages",
    "tools and platforms": "Tools/Languages",
    "tools & collaboration": "Tools/Languages",
    "data management": "Data Management",
    "analytics & reporting": "Data Management",
    "analytics and reporting": "Data Management",
    "operations & workforce analysis": "Data Management",
    "operations and workforce analysis": "Data Management",
    "business planning & analysis": "Data Management",
    "business planning and analysis": "Data Management",
    "healthcare operations": "Data Management",
    "information accuracy": "Data Management",
    "patient access & healthcare operations": "Data Management",
    "patient access and healthcare operations": "Data Management",
    "scheduling & administrative readiness": "Data Management",
    "scheduling and administrative readiness": "Data Management",
    "review & documentation": "Data Management",
    "review and documentation": "Data Management",
    "software platforms": "Software/Platforms",
    "software/platforms": "Software/Platforms",
    "strengths": "Strengths",
    "operational problem solving": "Strengths",
    "communication & stakeholders": "Strengths",
    "communication and stakeholders": "Strengths",
    "communication & service": "Strengths",
    "communication and service": "Strengths",
    "tools & detail management": "Strengths",
    "tools and detail management": "Strengths",
    "tools & administration": "Strengths",
    "tools and administration": "Strengths",
}

SKILL_CATEGORY_ORDER = ["Strengths", "Tools/Languages", "Data Management", "Software/Platforms"]


def title_case_phrase(value: str) -> str:
    """Title-case resume skill phrases while preserving known tool acronyms."""
    words = []
    for raw_word in str(value).split(" "):
        pieces = []
        for piece in raw_word.split("-"):
            lower = piece.lower()
            pieces.append(TITLE_CASE_EXCEPTIONS.get(lower, piece[:1].upper() + piece[1:].lower()))
        words.append("-".join(pieces))
    return " ".join(words)


def normalize_skill_category(category: str) -> str:
    return SKILL_CATEGORY_ALIASES.get(str(category).strip().lower(), str(category).strip())


def normalize_skills(skills: dict) -> dict:
    normalized = {category: [] for category in SKILL_CATEGORY_ORDER}
    for category, values in (skills or {}).items():
        target = normalize_skill_category(category)
        if target not in normalized:
            target = "Data Management"
        for value in values or []:
            if value and value not in normalized[target]:
                normalized[target].append(value)
    return normalized


def render_header(data: dict) -> str:
    links = []
    for key in ["linkedin", "portfolio", "tableau"]:
        rendered = anchor(data.get("links", {}).get(key))
        if rendered:
            links.append(rendered)
    headline = esc(data.get("headline", ""))
    return f"""
      <header class="resume-header">
        <h1>{esc(data.get("name"))}</h1>
        <div class="contact-row">{" | ".join(links)}</div>
        {f'<div class="headline">{headline}</div>' if headline else ''}
        <hr class="header-divider" />
      </header>
    """


def render_project(project: dict) -> str:
    title = esc(project.get("title"))
    project_link = anchor(project.get("link"))
    if project_link:
        title = f"{title} {project_link}"
    context = esc(project.get("context"))
    date = esc(project.get("date"))
    bullets = "\n".join(f"<li>{esc(bullet)}</li>" for bullet in project.get("bullets", []) if str(bullet).strip())
    tools = project.get("tools") or []
    tools_html = f'<div class="tools">Tools: {esc(", ".join(tools))}</div>' if tools else ""
    return f"""
      <article class="entry project">
        <div class="entry-heading">
          <div><strong>{title}</strong>{f' <span class="context">| {context}</span>' if context else ''}</div>
          <div class="date">{date}</div>
        </div>
        {tools_html}
        <ul>{bullets}</ul>
      </article>
    """


def render_experience(item: dict) -> str:
    role = esc(item.get("role"))
    org = esc(item.get("organization"))
    location = esc(item.get("location"))
    date = esc(item.get("date"))
    context = " ".join(part for part in [org, location] if part)
    bullets = "\n".join(f"<li>{esc(bullet)}</li>" for bullet in item.get("bullets", []) if str(bullet).strip())
    return f"""
      <article class="entry">
        <div class="entry-heading">
          <div><strong>{role}</strong>{f' <span class="context">| {context}</span>' if context else ''}</div>
          <div class="date">{date}</div>
        </div>
        <ul>{bullets}</ul>
      </article>
    """


def render_skills(skills: dict) -> str:
    rows = []
    normalized = normalize_skills(skills)
    for category in SKILL_CATEGORY_ORDER:
        values = normalized.get(category, [])
        if values:
            category_text = category
            values_text = ", ".join(title_case_phrase(value) for value in values)
            rows.append(f'<p><strong>{esc(category_text)}:</strong> {esc(values_text)}</p>')
    return "\n".join(rows)


def render_education(data: dict) -> str:
    rows = []
    for item in data.get("education", []):
        rows.append(
            f"""
      <article class="entry education-entry">
        <div class="entry-heading">
          <div><strong>{esc(item.get("institution"))}</strong></div>
          <div class="date">{esc(item.get("date"))}</div>
        </div>
        <div class="context">{esc(item.get("credential"))}</div>
      </article>
            """
        )
    for item in data.get("certifications", []):
        rows.append(
            f"""
      <article class="entry education-entry">
        <div class="entry-heading">
          <div><strong>{esc(item.get("credential"))}</strong></div>
          <div class="date">{esc(item.get("date"))}</div>
        </div>
        <div class="context">{esc(item.get("institution"))}</div>
      </article>
            """
        )
    return "\n".join(rows)


def section(title: str, content: str, class_name: str | None = None) -> str:
    if not content.strip():
        return ""
    class_attr = f' class="{class_name}"' if class_name else ""
    return f"""
      <section{class_attr}>
        <h2>{esc(title)}</h2>
{content}
      </section>
    """


def render_html(data: dict, template_path: Path, css_path: Path) -> str:
    """Merge tailored JSON into the HTML template using explicit render blocks."""
    template = template_path.read_text(encoding="utf-8")
    css = css_path.read_text(encoding="utf-8")
    projects = "\n".join(render_project(project) for project in data.get("featured_projects", []) if project.get("included") is not False)
    experience = "\n".join(render_experience(item) for item in data.get("professional_experience", []) if item.get("included") is not False)
    skills = render_skills(data.get("skills", {}))
    education = render_education(data)
    section_blocks = {
        "skills": section("Technical Skills", f'<div class="skills">\n{skills}\n        </div>'),
        "featured_projects": section("Featured Projects", projects),
        "professional_experience": section("Professional Experience", experience),
        "education": section("Education", f'<div class="education">\n{education}\n        </div>'),
    }
    # The user requires skills directly after the summary, then projects and experience.
    section_order = list(section_blocks)
    sections = "\n".join(section_blocks[key] for key in section_order if key in section_blocks and section_blocks[key])
    replacements = {
        "{{CSS}}": css,
        "{{HEADER}}": render_header(data),
        "{{SUMMARY}}": esc(data.get("professional_summary")),
        "{{SECTIONS}}": sections,
    }
    for token, value in replacements.items():
        template = template.replace(token, value)
    return template


def write_html(tailored_path: Path, template_path: Path, css_path: Path, output_html: Path) -> Path:
    data = read_json(tailored_path)
    html_text = render_html(data, template_path, css_path)
    output_html.parent.mkdir(parents=True, exist_ok=True)
    output_html.write_text(html_text, encoding="utf-8")
    return output_html


def render_pdf(output_html: Path, output_pdf: Path) -> Path:
    """Use Playwright so browser anchors remain clickable in the PDF."""
    from playwright.sync_api import sync_playwright

    output_pdf.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        edge = Path("C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe")
        browser = playwright.chromium.launch(channel="msedge") if not Path(playwright.chromium.executable_path).exists() and edge.exists() else playwright.chromium.launch()
        page = browser.new_page()
        page.goto(output_html.resolve().as_uri(), wait_until="networkidle")
        page.pdf(
            path=str(output_pdf),
            format="Letter",
            print_background=True,
            prefer_css_page_size=True,
            margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
        )
        browser.close()
    return output_pdf


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Render tailored resume JSON to HTML and PDF.")
    parser.add_argument("--master", type=Path, default=DEFAULT_MASTER)
    parser.add_argument("--tailored", type=Path, default=DEFAULT_TAILORED)
    parser.add_argument("--template", type=Path, default=DEFAULT_TEMPLATE)
    parser.add_argument("--css", type=Path, default=DEFAULT_CSS)
    parser.add_argument("--html", type=Path, default=DEFAULT_HTML)
    parser.add_argument("--pdf", type=Path, default=DEFAULT_PDF)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()

    write_hyperlink_report(args.master, args.tailored, args.report)
    preflight_errors = validate(args.master, args.tailored)
    if preflight_errors:
        for error in preflight_errors:
            print(f"ERROR: {error}")
        raise SystemExit(1)

    html_path = write_html(args.tailored, args.template, args.css, args.html)
    write_hyperlink_report(args.master, args.tailored, args.report, html_path)

    html_errors = validate(args.master, args.tailored, html_path)
    if html_errors:
        for error in html_errors:
            print(f"ERROR: {error}")
        raise SystemExit(1)

    pdf_path = render_pdf(html_path, args.pdf)

    final_errors = validate(args.master, args.tailored, html_path, pdf_path)
    if final_errors:
        for error in final_errors:
            print(f"ERROR: {error}")
        raise SystemExit(1)

    print(f"Wrote {html_path}")
    print(f"Wrote {pdf_path}")
    print(f"Wrote {args.report}")


if __name__ == "__main__":
    main()
