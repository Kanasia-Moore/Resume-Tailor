from __future__ import annotations

import html
import re
from pathlib import Path

from select_resume_strengths import DEFAULT_SELECTION, select_strengths
from tailor_resume import EXPERIENCE_BULLET_LIMITS, normalize_skills
from validate_resume import ROOT, read_json


DEFAULT_TEMPLATE = ROOT / "templates" / "resume.html"
DEFAULT_CSS = ROOT / "templates" / "resume.css"
ATS_TEMPLATE = ROOT / "templates" / "ats" / "resume.html"
ATS_CSS = ATS_TEMPLATE.with_name("resume.css")

STRENGTH_ICON_PATHS = {
    "shield-check": "M12 22c4-2 8-5 8-10V5l-8-3-8 3v7c0 5 4 8 8 10z M9 12l2 2 4-4",
    "workflow": "M3 3h6v6H3z M15 15h6v6h-6z M6 9v6a3 3 0 0 0 3 3h6",
    "clipboard-check": "M9 4H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V6a2 2 0 0 0-2-2h-3 M9 2h6v5H9z M8 14l3 3 5-5",
    "trend-up": "M3 17l6-6 4 4 8-8 M15 7h6v6",
    "calendar": "M3 6h18v15H3z M7 3v6 M17 3v6 M3 11h18 M8 15h2 M14 15h2",
    "book": "M12 6c-3-2-6-3-10-2v15c4-1 7 0 10 2 3-2 6-3 10-2V4c-4-1-7 0-10 2z M12 6v15",
    "chart": "M3 3v18h18 M8 17v-4 M13 17V9 M18 17V5",
}


def render_strength(strength: dict) -> str:
    path = STRENGTH_ICON_PATHS[strength["icon"]]
    return f"""
    <article class="strength">
      <svg class="strength-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor"
           stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <path d="{path}"></path>
      </svg>
      <div>
        <p><strong>{esc(strength["title"])}</strong></p>
        <p class="supporting">{esc(strength["description"])}</p>
      </div>
    </article>
    """


def esc(value: object) -> str:
    return html.escape(str(value or ""), quote=True)


def anchor(link: dict | None) -> str:
    if not link or not link.get("url"):
        return ""
    return f'<a href="{esc(link["url"])}">{esc(link.get("label") or link["url"])}</a>'


def section(title: str, content: str, class_name: str = "") -> str:
    if not content.strip():
        return ""
    class_attr = f' class="{class_name}"' if class_name else ""
    return f"<section{class_attr}>\n<h2>{esc(title)}</h2>\n{content}\n</section>"


def render_experience(item: dict, bullets: list[str], *, ats: bool = False) -> str:
    bullet_html = "\n".join(f"<li>{esc(bullet)}</li>" for bullet in bullets)
    employer = " · ".join(value for value in (item["organization"], item.get("location")) if value)
    context_tag = "div" if ats else "p"
    return f"""
    <article class="entry">
      <div class="entry-heading">
        <strong>{esc(item["role"])}</strong>
        <span class="date">{esc(item["date"])}</span>
      </div>
      <{context_tag} class="context">{esc(employer)}</{context_tag}>
      <ul>{bullet_html}</ul>
    </article>
    """


def render_education(item: dict, dates: dict, statuses: dict) -> str:
    date = item.get("date", "")
    institution = item["institution"]
    display_date = statuses.get(institution, dates.get(date, date))
    separator = ' <span class="education-separator">|</span> '
    details = separator.join(esc(value) for value in (institution, display_date) if value)
    return f"""
    <article>
      <p><strong>{esc(item["credential"])}</strong></p>
      <p class="education-details">{details}</p>
    </article>
    """


def render_project(project: dict, description: str, display_title: str, *, ats: bool = False) -> str:
    title = esc(display_title)
    destinations = {
        (project.get("link") or {}).get("url"): "Open project",
        project.get("project_url"): "Open project",
        project.get("github_url"): "Open GitHub repository",
        project.get("dashboard_url"): "Open dashboard",
    }
    if ats:
        links = " ".join(anchor({"label": label, "url": url}) for url, label in destinations.items() if url)
        return (f'<article class="entry"><div><strong>{title}</strong> {links}</div>'
                f'<div>{esc(description)}</div></article>')
    links = "".join(
        f'<span class="external-icon"><a class="project-link" href="{esc(url)}"'
        f' aria-label="{esc(label)}: {esc(project["title"])}"></a></span>'
        for url, label in destinations.items() if url
    )
    return f'<article><p><strong>{title}</strong>{links}</p><p class="supporting">{esc(description)}</p></article>'


def render_skills(groups: dict | list, verified_skills: set) -> str:
    if isinstance(groups, list):
        groups = {"": groups}
    unknown_skills = {skill for values in groups.values() for skill in values} - verified_skills
    if unknown_skills:
        raise ValueError(f"Selected skills missing from the master resume: {', '.join(sorted(unknown_skills))}")
    if "" in groups:
        return f'<p>{esc(" · ".join(groups[""]))}</p>'
    rows = "\n".join(
        f'<div><dt>{esc(label)}</dt><dd>{esc(" · ".join(values))}</dd></div>'
        for label, values in groups.items()
    )
    return f'<dl>{rows}</dl>'


def render_preview(master: dict, selection: dict, *, strength_ids: list[str] | None = None,
                   job_description: str = "") -> str:
    experience = {item["role"]: item for item in master["professional_experience"]}
    projects = {item["title"]: item for item in master["featured_projects"]}
    verified_skills = {skill for values in normalize_skills(master["skills"]).values() for skill in values}
    experience_overrides = selection.get("experience_overrides", {})
    project_titles = selection.get("project_titles", {})
    strengths = select_strengths(master, strength_ids or selection["strengths"], job_description)

    links = [anchor(master["links"].get(key)) for key in ("linkedin", "portfolio", "tableau")]
    if master.get("location"):
        links.append(f'<span>{esc(master["location"])}</span>')

    return render_layout(
        master, selection.get("headline", master["headline"]), selection["summary"], links,
        experience="\n".join(
            render_experience(experience[role], [
                experience_overrides.get(role, {}).get(str(index), experience[role]["bullets"][index])
                for index in indices
            ]) for role, indices in selection["experience_bullets"].items()
        ),
        skills=render_skills(selection["technical_skills"], verified_skills),
        projects="\n".join(
            render_project(projects[title], description, project_titles.get(title, title))
            for title, description in selection["projects"].items()
        ),
        strengths=strengths, education_dates=selection.get("education_dates", {}),
        education_status=selection.get("education_status", {}),
    )


def render_tailored(data: dict, master: dict, template_path: Path, css_path: Path) -> str:
    selection = read_json(DEFAULT_SELECTION)
    ats = template_path.resolve() == ATS_TEMPLATE
    general = not data.get("tailoring", {}).get("job_description") and data.get("headline") == master.get("headline")
    contact = data.get("render_contact", {})
    links = [anchor(link) for link in data.get("links", {}).values()]
    if data.get("email") and contact.get("email", True):
        links.append(anchor({"label": "Email", "url": f"mailto:{data['email']}"}))
    if data.get("location") and contact.get("location", True):
        links.append(f'<span>{esc(data["location"])}</span>')

    # Reuse approved shorter wording only when the exact verified source bullet was selected.
    short_bullets = {
        (item["role"], item["bullets"][int(index)]): short
        for item in master["professional_experience"]
        for index, short in selection.get("experience_overrides", {}).get(item["role"], {}).items()
        if int(index) < len(item["bullets"])
    }
    master_roles = {item["role"]: item for item in master["professional_experience"]}
    required_groups = selection.get("required_experience_groups", {})
    experience = []
    for item in data["professional_experience"]:
        if item.get("included") is False:
            continue
        # Reserve space for every employer while giving recent roles more detail.
        role = item["role"]
        ranked = item.get("bullets", [])
        if role in required_groups:
            source = master_roles[role]["bullets"]
            bullets = []
            for indices in required_groups[role].values():
                candidates = [source[index] for index in indices]
                bullets.append(next((bullet for bullet in ranked if bullet in candidates), candidates[0]))
        else:
            bullets = ranked[:EXPERIENCE_BULLET_LIMITS.get(role, 3)]
        experience.append(render_experience(
            item, [short_bullets.get((role, bullet), bullet) for bullet in bullets], ats=ats
        ))

    skills = normalize_skills(data["skills"])
    verified_skills = {skill for values in skills.values() for skill in values}
    decisions = data.get("tailoring", {}).get("matching_review", {}).get("skill_decisions", [])
    ranks = {item["skill"]: item["rank"] for item in decisions}
    tools_and_platforms = [*skills["Tools/Languages"], *skills["Software/Platforms"]]
    groups = {
        "Tools & Platforms": sorted(tools_and_platforms, key=lambda skill: ranks.get(skill, 0), reverse=True),
        "Analytics & Operations": skills["Data Management"],
    }
    if general:
        groups = {
            label: [skill for skill in values if skill in verified_skills]
            for label, values in selection["technical_skills"].items()
        }
    groups = {label: list(dict.fromkeys(values)) for label, values in groups.items() if values}
    projects = []
    descriptions = selection["projects"] | selection.get("additional_project_descriptions", {})
    for project in data["featured_projects"]:
        if project.get("included") is False:
            continue
        title = project["title"]
        bullets = project.get("bullets") or []
        status = project.get("status", "").casefold()
        description = (
            project.get("display_description") or descriptions.get(title)
            or (bullets[0] if bullets else project.get("context", ""))
        )
        if status in {"in progress", "in development", "planned"}:
            title = f"{selection['project_titles'].get(title, title)} ({status.capitalize()})"
        else:
            title = selection["project_titles"].get(title, title)
        projects.append(render_project(project, description, title, ats=ats))

    strengths = select_strengths(master, data.get("strength_ids", selection["strengths"]))
    headline = selection["headline"] if general else data.get("headline")
    summary = data["professional_summary"]
    if general and summary == master.get("professional_summary"):
        summary = selection["summary"]
    if ats:
        groups = {
            "Strengths": [strength["title"] for strength in strengths],
            "Tools/Languages": skills["Tools/Languages"],
            "Data Management": skills["Data Management"],
            "Software/Platforms": skills["Software/Platforms"],
        }
        skills_html = "\n".join(f'<p><strong>{esc(label)}</strong> | {esc(", ".join(values))}</p>'
                                for label, values in groups.items() if values)
    else:
        skills_html = render_skills(groups, verified_skills)
    return render_layout(
        data, headline, summary, links,
        experience="\n".join(experience),
        skills=skills_html,
        projects="\n".join(projects), strengths=strengths,
        education_dates=selection.get("education_dates", {}),
        education_status=selection.get("education_status", {}),
        template_path=template_path, css_path=css_path, ats=ats,
    )


def render_layout(data: dict, headline: str, summary: str, links: list[str], *,
                  experience: str, skills: str, projects: str, strengths: list[dict],
                  education_dates: dict, education_status: dict, template_path: Path = DEFAULT_TEMPLATE,
                  css_path: Path = DEFAULT_CSS, ats: bool = False) -> str:
    blocks = {
        "CSS": css_path.read_text(encoding="utf-8"),
        "NAME": esc(data["name"]),
        "HEADLINE": esc(headline),
        "CONTACT": "\n".join(filter(None, links)),
        "SUMMARY": section("Professional Summary", f'<p>{esc(summary)}</p>'),
        "EXPERIENCE": section("Professional Experience", experience),
        "EDUCATION": section("Education", "\n".join(
            render_education(item, education_dates, education_status)
            for item in data["education"] + data.get("certifications", [])
        ), "education"),
        "SKILLS": section("Technical Skills", skills, "skills"),
        "PROJECTS": section("Featured Projects", projects, "projects"),
        "STRENGTHS": section("Strengths", "\n".join(render_strength(strength) for strength in strengths)),
    }
    if ats:
        contact_row = " | ".join(filter(None, links))
        blocks["HEADER"] = (
            f'<header class="resume-header"><h1>{esc(data["name"])}</h1>'
            f'<div class="contact-row">{contact_row}</div><div class="headline">{esc(headline)}</div>'
            '<hr class="header-divider"></header>'
        )
        blocks["SUMMARY"] = esc(summary)
        blocks["SECTIONS"] = "\n".join(blocks[key] for key in ("SKILLS", "PROJECTS", "EXPERIENCE", "EDUCATION"))
    return re.sub(r"\{\{([A-Z]+)\}\}", lambda match: blocks[match[1]], template_path.read_text(encoding="utf-8"))
