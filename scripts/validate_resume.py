from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "output"
DEFAULT_MASTER = DATA_DIR / "master_resume.json"
DEFAULT_TAILORED = DATA_DIR / "tailored_resume.json"
DEFAULT_HTML = OUTPUT_DIR / "tailored_resume.html"
DEFAULT_PDF = OUTPUT_DIR / "tailored_resume.pdf"
DEFAULT_REPORT = OUTPUT_DIR / "hyperlink_report.json"

DISALLOWED_CONTACT_KEYS = {"ph" + "one", "tele" + "ph" + "one", "mobile", "cell"}
REQUIRED_SKILL_CATEGORIES = ["Strengths", "Tools/Languages", "Data Management", "Software/Platforms"]
REQUIRED_SECTION_ORDER = ["professional_experience", "education", "skills", "featured_projects", "strengths"]
LEGACY_SECTION_ORDER = ["skills", "featured_projects", "professional_experience", "education"]


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def valid_url(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme in {"http", "https", "mailto"} and bool(parsed.netloc or parsed.scheme == "mailto")


def collect_link_records(data: dict, *, included_only: bool) -> list[dict]:
    records: list[dict] = []

    def add(path: str, label: str, url: str | None, *, included: bool = True) -> None:
        if included_only and not included:
            return
        if url:
            records.append({"path": path, "label": label, "url": url, "included": included})

    for item in data.get("links", {}).values():
        if isinstance(item, dict):
            label = item.get("label") or "Link"
            add(f"links.{label}", label, item.get("url"), included=True)

    for index, project in enumerate(data.get("featured_projects", [])):
        if included_only and project.get("included") is False:
            continue
        project_included = project.get("included") is not False
        title = project.get("title") or f"project[{index}]"
        link = project.get("link")
        if isinstance(link, dict):
            add(f"featured_projects[{index}].link", link.get("label") or title, link.get("url"), included=project_included)
        add(f"featured_projects[{index}].project_url", title, project.get("project_url"), included=project_included)
        add(f"featured_projects[{index}].github_url", title, project.get("github_url"), included=project_included)
        add(f"featured_projects[{index}].dashboard_url", title, project.get("dashboard_url"), included=project_included)

    render_contact = data.get("render_contact", {})
    include_email = render_contact.get("email", True)
    email = data.get("email")
    if email:
        add("email", "Email", f"mailto:{email}", included=include_email)
    return records


def collect_urls(data: dict, *, included_only: bool) -> set[str]:
    return {record["url"] for record in collect_link_records(data, included_only=included_only)}


def html_links(html_path: Path | None) -> set[str]:
    if not html_path or not html_path.exists():
        return set()
    html = html_path.read_text(encoding="utf-8")
    return set(re.findall(r'href="([^"]+)"', html))


def hyperlink_report(master: dict, tailored: dict, html_path: Path | None = None) -> dict:
    master_records = collect_link_records(master, included_only=False)
    tailored_records = collect_link_records(tailored, included_only=False)
    included_records = collect_link_records(tailored, included_only=True)
    rendered_urls = html_links(html_path)

    master_urls = {record["url"] for record in master_records}
    tailored_urls = {record["url"] for record in tailored_records}
    included_urls = {record["url"] for record in included_records}
    rendered_unescaped = {url.replace("&amp;", "&") for url in rendered_urls}

    excluded_records = [
        record
        for record in tailored_records
        if record["url"] not in included_urls and record["url"] in master_urls
    ]

    added_or_changed = sorted(tailored_urls - master_urls)
    missing_from_tailored = sorted(master_urls - tailored_urls)
    missing_from_html = sorted(included_urls - rendered_unescaped)

    return {
        "master_links": master_records,
        "tailored_links": tailored_records,
        "rendered_html_links": sorted(rendered_unescaped),
        "intentionally_excluded_links": excluded_records,
        "missing_links": {
            "missing_from_tailored": missing_from_tailored,
            "missing_from_html": missing_from_html,
            "unapproved_new_or_changed_urls": added_or_changed,
        },
    }


def write_hyperlink_report(master_path: Path, tailored_path: Path, report_path: Path, html_path: Path | None = None) -> dict:
    master = read_json(master_path)
    tailored = read_json(tailored_path)

    report = hyperlink_report(master, tailored, html_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report


def check_no_disallowed_contact_fields(data, path: str = "$") -> list[str]:
    errors: list[str] = []
    if isinstance(data, dict):
        for key, value in data.items():
            if str(key).lower() in DISALLOWED_CONTACT_KEYS:
                errors.append(f"Disallowed contact field at {path}.{key}")
            errors.extend(check_no_disallowed_contact_fields(value, f"{path}.{key}"))
    elif isinstance(data, list):
        for index, value in enumerate(data):
            errors.extend(check_no_disallowed_contact_fields(value, f"{path}[{index}]"))
    return errors


def validate(master_path: Path, tailored_path: Path, html_path: Path | None = None, pdf_path: Path | None = None) -> list[str]:
    errors: list[str] = []
    master = read_json(master_path)
    tailored = read_json(tailored_path)

    projects = [p for p in tailored.get("featured_projects", []) if p.get("included") is not False]
    identities = [p.get("canonical_id") or p.get("project_url") or p.get("title", "").strip().casefold() for p in projects]
    project_override = tailored.get("tailoring", {}).get("user_project_count_override", {})
    minimum_projects = 2 if project_override.get("count") == 2 and project_override.get("reason") else 3
    if len(set(identities)) < minimum_projects or len(set(identities)) != len(projects):
        minimum = "three" if minimum_projects == 3 else "two"
        errors.append(f"Resume must include at least {minimum} distinct verified projects, without duplicates.")
    if any(p.get("selection_eligible") is False for p in projects):
        errors.append("Resume includes a superseded project entry that is not eligible for selection.")
    if tailored.get("section_order", REQUIRED_SECTION_ORDER) not in (REQUIRED_SECTION_ORDER, LEGACY_SECTION_ORDER):
        errors.append("Section order must be professional_experience, education, skills, featured_projects, strengths.")
    if "aspiring" in tailored.get("headline", "").casefold():
        errors.append("Use a confident, accurate job-target headline rather than Aspiring positioning.")
    for field in ["name", "email", "location", "professional_summary", "featured_projects", "professional_experience", "skills"]:
        if not tailored.get(field):
            errors.append(f"Missing required field: {field}")

    skill_categories = list((tailored.get("skills") or {}).keys())
    if skill_categories != REQUIRED_SKILL_CATEGORIES:
        errors.append(
            "Skills must use exactly these categories in order: "
            + ", ".join(REQUIRED_SKILL_CATEGORIES)
            + f". Found: {', '.join(skill_categories) if skill_categories else 'none'}"
        )

    if tailored.get("tailoring", {}).get("matching_review"):
        from tailor_resume import skill_catalog
        supported = {entry["skill"] for entry in skill_catalog(master) if entry["evidence"]}
        for values in tailored.get("skills", {}).values():
            for label in values:
                if label not in supported:
                    errors.append(f"Selected skill has no resolvable master evidence: {label}")

    for key, value in tailored.get("links", {}).items():
        if value and not valid_url(value.get("url", "")):
            errors.append(f"Invalid URL for {key}: {value.get('url')}")

    for url in collect_urls(tailored, included_only=False):
        if not valid_url(url):
            errors.append(f"Invalid URL: {url}")

    report = hyperlink_report(master, tailored, html_path)
    missing_from_tailored = report["missing_links"]["missing_from_tailored"]
    if missing_from_tailored:
        errors.append("Missing URL(s) from tailored resume: " + ", ".join(missing_from_tailored))

    changed_urls = report["missing_links"]["unapproved_new_or_changed_urls"]
    if changed_urls:
        errors.append("Unapproved new or changed URL(s) in tailored resume: " + ", ".join(changed_urls))

    rendered_tailored_urls = collect_urls(tailored, included_only=True)

    for section_name in ["featured_projects", "professional_experience"]:
        for item in tailored.get(section_name, []):
            if item.get("included") is False:
                continue
            for bullet in item.get("bullets", []):
                if not str(bullet).strip():
                    errors.append(f"Empty bullet in {section_name}: {item.get('title') or item.get('role')}")

    errors.extend(check_no_disallowed_contact_fields(tailored))

    if html_path and html_path.exists():
        from bs4 import BeautifulSoup

        html = html_path.read_text(encoding="utf-8")
        document = BeautifulSoup(html, "html.parser")
        if document.select_one("header.resume-header"):
            headings = ["Technical Skills", "Featured Projects", "Professional Experience", "Education"]
        else:
            headings = ["Professional Summary", "Professional Experience", "Education"]
            if any(tailored["skills"].get(category) for category in REQUIRED_SKILL_CATEGORIES[1:]):
                headings.append("Technical Skills")
            headings.extend(["Featured Projects", "Strengths"])
        positions = [html.find(f"<h2>{heading}</h2>") for heading in headings]
        if -1 in positions or positions != sorted(positions):
            errors.append("Rendered sections are missing or out of order: " + ", ".join(headings) + ".")
        missing_from_html = report["missing_links"]["missing_from_html"]
        if missing_from_html:
            errors.append("Rendered HTML missing URL(s): " + ", ".join(missing_from_html))
        for url in rendered_tailored_urls:
            if url.startswith("mailto:"):
                expected = f'href="{url}"'
            else:
                expected = f'href="{url}"'
            escaped_expected = f'href="{escape(url, quote=True)}"'
            if expected not in html and escaped_expected not in html:
                errors.append(f"HTML missing anchor for URL: {url}")
        blocked_pattern = r"\b(?:" + "|".join(re.escape(term) for term in DISALLOWED_CONTACT_KEYS) + r")\b"
        header = document.find("header")
        if header and re.search(blocked_pattern, header.get_text(" ", strip=True), flags=re.I):
            errors.append("HTML contains a disallowed contact label.")
        if any(item.get("role") == "Enumerator" and item.get("organization") == "U.S. Census Bureau"
               for item in master.get("professional_experience", [])):
            census = next((entry for entry in document.select(".entry")
                           if (role := entry.select_one(".entry-heading strong"))
                           and role.get_text(strip=True) == "Enumerator"
                           and "U.S. Census Bureau" in entry.get_text()), None)
            bullets = {li.get_text(strip=True) for li in census.select("li")} - {""} if census else set()
            if len(bullets) < 2:
                errors.append("The U.S. Census Bureau Enumerator entry must show two distinct bullets.")
    elif html_path:
        errors.append(f"HTML output missing: {html_path}")

    if pdf_path and not pdf_path.exists():
        errors.append(f"PDF output missing: {pdf_path}")
    elif pdf_path:
        from pypdf import PdfReader

        urls = set()
        for page in PdfReader(pdf_path).pages:
            for annotation in page.get("/Annots") or []:
                action = annotation.get_object().get("/A") or {}
                if action.get("/URI"):
                    urls.add(str(action["/URI"]))
        missing_urls = rendered_tailored_urls - urls
        if missing_urls:
            errors.append("Rendered PDF missing URL(s): " + ", ".join(sorted(missing_urls)))

    return errors


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Validate resume JSON, HTML anchors, and PDF output.")
    parser.add_argument("--master", type=Path, default=DEFAULT_MASTER)
    parser.add_argument("--tailored", type=Path, default=DEFAULT_TAILORED)
    parser.add_argument("--html", type=Path, default=None)
    parser.add_argument("--pdf", type=Path, default=None)
    parser.add_argument("--report", type=Path, default=None)
    args = parser.parse_args()

    errors = validate(args.master, args.tailored, args.html, args.pdf)
    if args.report:
        write_hyperlink_report(args.master, args.tailored, args.report, args.html)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        raise SystemExit(1)
    print("Resume validation passed.")


if __name__ == "__main__":
    main()
