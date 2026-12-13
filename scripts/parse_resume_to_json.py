from __future__ import annotations

import json
import re
from pathlib import Path
from urllib.parse import urlparse

import yaml
from pypdf import PdfReader

from validate_resume import REQUIRED_SECTION_ORDER

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DEFAULT_SOURCE = DATA_DIR / "original_resume.pdf"
DEFAULT_YAML = DATA_DIR / "master_resume.yaml"
DEFAULT_OUTPUT = DATA_DIR / "master_resume.json"


def read_yaml(path: Path) -> dict:
    if not path.exists():
        return {}
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def read_existing_json(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def pdf_text_and_links(path: Path) -> tuple[str, list[str]]:
    """Read visible PDF text and real hyperlink targets from PDF annotations."""
    if not path.exists():
        return "", []

    reader = PdfReader(str(path))
    text_parts: list[str] = []
    links: list[str] = []
    for page in reader.pages:
        text_parts.append(page.extract_text() or "")
        for annotation_ref in page.get("/Annots", []) or []:
            annotation = annotation_ref.get_object()
            action = annotation.get("/A") or {}
            uri = action.get("/URI")
            if uri and uri not in links:
                links.append(str(uri))
    return "\n".join(text_parts), links


def normalize_url(url: str | None) -> str | None:
    if not url:
        return None
    parsed = urlparse(url)
    if parsed.scheme in {"http", "https"} and parsed.netloc:
        return url
    return None


def link_object(label: str, url: str | None) -> dict | None:
    url = normalize_url(url)
    if not url:
        return None
    return {"label": label, "url": url}


def find_url(urls: list[str], *needles: str) -> str | None:
    for url in urls:
        lowered = url.lower()
        if any(needle in lowered for needle in needles):
            return url
    return None


def clean_date(start: str | None, end: str | None) -> str:
    start = str(start or "").strip()
    end = str(end or "").strip()
    if start and end:
        return f"{start} - {end}"
    return start or end


def project_from_yaml(item: dict, source_urls: list[str]) -> dict:
    title = item.get("name", "")
    project_url = item.get("project_url") or item.get("url")
    github_url = item.get("github_url")
    dashboard_url = item.get("dashboard_url")

    if "Workflow Automation" in title:
        project_url = project_url or find_url(source_urls, "linkedin.com/posts/kanasia-moore")
    if "Tableau" in title:
        dashboard_url = dashboard_url or find_url(source_urls, "public.tableau.com")
    if "GitHub" in title:
        github_url = github_url or find_url(source_urls, "github.com")
    if github_url and not project_url:
        project_url = github_url

    return {
        "title": title,
        "link": link_object(item.get("link_label", "Project Link"), project_url),
        "context": item.get("type", ""),
        "date": item.get("date", ""),
        "bullets": item.get("bullets", []),
        "tools": item.get("tools", []),
        "themes": item.get("themes", []),
        "project_url": project_url,
        "github_url": github_url,
        "dashboard_url": dashboard_url,
        "included": True,
    }


def project_key(project: dict) -> str:
    return str(project.get("title") or project.get("name") or "").strip().casefold()


def merge_project(existing: dict, parsed: dict) -> dict:
    """Refresh parsed fields while preserving manually added project metadata."""
    merged = {**existing, **parsed}
    for key in ["link", "project_url", "github_url", "dashboard_url"]:
        # Master URLs are protected; older YAML must not replace approved links.
        if existing.get(key):
            merged[key] = existing[key]
    if existing.get("tools") and not parsed.get("tools"):
        merged["tools"] = existing["tools"]
    if existing.get("themes") and not parsed.get("themes"):
        merged["themes"] = existing["themes"]
    merged["included"] = existing.get("included", parsed.get("included", True))
    return merged


def merge_project_library(existing_projects: list[dict], parsed_projects: list[dict]) -> list[dict]:
    """Keep master_resume.json as an additive project library.

    Parsed projects refresh matching titles, but projects added later only to the
    master JSON are preserved instead of being overwritten or deleted.
    """
    existing_by_key = {project_key(project): project for project in existing_projects if project_key(project)}
    merged: list[dict] = []
    seen: set[str] = set()

    for parsed in parsed_projects:
        key = project_key(parsed)
        if key and key in existing_by_key:
            merged.append(merge_project(existing_by_key[key], parsed))
        else:
            merged.append(parsed)
        if key:
            seen.add(key)

    for existing in existing_projects:
        key = project_key(existing)
        if key and key not in seen:
            merged.append(existing)
    return merged


def experience_from_yaml(item: dict) -> dict:
    return {
        "role": item.get("role", ""),
        "organization": item.get("organization", ""),
        "location": item.get("location", ""),
        "start": item.get("start", ""),
        "end": item.get("end", ""),
        "date": clean_date(item.get("start"), item.get("end")),
        "bullets": item.get("bullets", []),
    }


def education_and_certs(items: list[dict]) -> tuple[list[dict], list[dict]]:
    education: list[dict] = []
    certifications: list[dict] = []
    for item in items:
        credential = item.get("credential", "")
        row = {
            "institution": item.get("institution", ""),
            "credential": credential,
            "status": item.get("status", ""),
            "date": item.get("completion_date") or item.get("date", ""),
        }
        if item.get("start_date"):
            row["start_date"] = item["start_date"]
        if "certificate" in credential.lower():
            certifications.append(row)
        else:
            education.append(row)
    return education, certifications


def build_master_resume(source_pdf: Path, yaml_file: Path, existing_master: dict | None = None) -> dict:
    """Create normalized master JSON from the original PDF plus verified YAML facts."""
    existing_master = existing_master or {}
    source_pdf = source_pdf.resolve()
    pdf_text, pdf_urls = pdf_text_and_links(source_pdf)
    yaml_data = read_yaml(yaml_file)
    candidate = yaml_data.get("candidate", {})
    source_links = candidate.get("links", {})

    linkedin_url = find_url(pdf_urls, "linkedin.com/in") or source_links.get("linkedin")
    portfolio_url = next((url for url in pdf_urls if re.fullmatch(r"https?://github\.com/[^/]+/?", url)), None) or source_links.get("portfolio") or source_links.get("github")
    tableau_url = find_url(pdf_urls, "public.tableau.com") or source_links.get("tableau")

    education, certifications = education_and_certs(yaml_data.get("education", []))
    skills = yaml_data.get("verified_skills", {})

    parsed_projects = [project_from_yaml(project, pdf_urls) for project in yaml_data.get("projects", [])]
    existing_projects = existing_master.get("featured_projects", [])

    return {
        "schema_version": "1.0",
        "source": {
            **existing_master.get("source", {}),
            "original_resume": str(source_pdf.relative_to(ROOT.resolve())).replace("\\", "/"),
            "parsed_text_preview": re.sub(r"\s+", " ", pdf_text).strip()[:1000],
            "source_urls": pdf_urls,
        },
        "name": candidate.get("name", "Kanasia Moore"),
        "headline": candidate.get("headline", "Data Analyst"),
        "section_order": REQUIRED_SECTION_ORDER.copy(),
        "email": candidate.get("email", "moorek526@gmail.com"),
        "location": candidate.get("location", "New York, NY"),
        "render_contact": {"email": False, "location": True, **existing_master.get("render_contact", {})},
        "links": {
            "linkedin": link_object("LinkedIn", linkedin_url),
            "portfolio": link_object((existing_master.get("links", {}).get("portfolio") or {}).get("label", "GitHub"), portfolio_url),
            "tableau": link_object("Tableau", tableau_url),
        },
        "professional_summary": yaml_data.get("summary", {}).get("baseline", ""),
        "skill_evidence": yaml_data.get("skill_evidence", existing_master.get("skill_evidence", [])),
        "tailoring_profile": yaml_data.get("tailoring_profile", existing_master.get("tailoring_profile", {})),
        "featured_projects": merge_project_library(existing_projects, parsed_projects),
        "professional_experience": [experience_from_yaml(item) for item in yaml_data.get("experience", [])],
        "skills": {
            "Strengths": skills.get("strengths", []),
            "Tools/Languages": skills.get("tools_languages", []),
            "Data Management": skills.get("analytics", []),
            "Software/Platforms": skills.get("software_platforms", []),
        },
        "education": education,
        "certifications": certifications,
    }


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Parse the original resume into structured master JSON.")
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--yaml", type=Path, default=DEFAULT_YAML)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    existing_master = read_existing_json(args.output)
    resume = build_master_resume(args.source, args.yaml, existing_master)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(resume, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
