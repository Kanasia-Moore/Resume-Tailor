from __future__ import annotations

import json
import re
from copy import deepcopy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DEFAULT_MASTER = DATA_DIR / "master_resume.json"
DEFAULT_JOB = DATA_DIR / "job_description.txt"
DEFAULT_OUTPUT = DATA_DIR / "tailored_resume.json"
DEFAULT_MAX_PROJECTS = 3
SECTION_ORDER = ["featured_projects", "skills", "professional_experience", "education"]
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


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


def keywords(text: str) -> set[str]:
    words = re.findall(r"[A-Za-z][A-Za-z0-9+/.-]{2,}", text.lower())
    stop = {
        "and", "the", "for", "with", "you", "our", "are", "this", "that", "will",
        "from", "role", "work", "job", "your", "have", "has", "all", "not",
    }
    return {word for word in words if word not in stop}


def score_text(value: str, job_words: set[str]) -> int:
    value_words = keywords(value)
    return len(value_words & job_words)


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


def reorder_skills(skills: dict, job_words: set[str]) -> dict:
    tailored = {}
    normalized = normalize_skills(skills)
    for category in SKILL_CATEGORY_ORDER:
        values = normalized.get(category, [])
        tailored[category] = sorted(values, key=lambda item: score_text(str(item), job_words), reverse=True)
    return tailored


def score_project(project: dict, job_words: set[str]) -> int:
    text = " ".join(
        [
            project.get("title", ""),
            project.get("context", ""),
            " ".join(project.get("tools", [])),
            " ".join(project.get("themes", [])),
            " ".join(project.get("bullets", [])),
        ]
    )
    return score_text(text, job_words)


def select_projects(projects: list[dict], job_words: set[str], max_projects: int) -> list[dict]:
    """Rank projects for a target job while preserving the full project library."""
    if max_projects < 3:
        raise ValueError("Every resume requires at least three distinct verified projects; --max-projects must be 3 or more.")
    def project_score(project: dict) -> int:
        return score_project(project, job_words)

    ranked = sorted(deepcopy(projects), key=project_score, reverse=True)
    seen = set()
    for project in ranked:
        identity = project.get("canonical_id") or project.get("project_url") or project.get("title", "").strip().casefold()
        eligible = project.get("selection_eligible", True) and identity not in seen
        project["included"] = bool(eligible and len(seen) < max_projects)
        if project["included"]:
            seen.add(identity)
    if len(seen) < 3:
        raise ValueError("Fewer than three distinct verified projects are available. Add verified project evidence before generating a resume.")
    return ranked


def tailor(master: dict, job_description: str, max_projects: int = DEFAULT_MAX_PROJECTS,
           *, headline: str | None = None, summary: str | None = None) -> dict:
    """Create a tailored copy while preserving fixed identity and URL fields."""
    tailored = deepcopy(master)
    tailored["section_order"] = SECTION_ORDER.copy()
    if headline:
        tailored["headline"] = headline
    if summary:
        tailored["professional_summary"] = summary
    job_words = keywords(job_description)
    tailored["tailoring"] = {
        "source": "data/master_resume.json",
        "job_description": "data/job_description.txt" if job_description else None,
        "notes": [
            "Identity/contact fields and URL fields are copied from the master resume.",
            "Tailoring is limited to summary, skill order, project selection/order, and approved bullet wording.",
            "The full master project library is preserved; excluded projects are kept with included=false.",
        ],
        "max_included_projects": max_projects,
    }

    if job_words:
        tailored["skills"] = reorder_skills(master.get("skills", {}), job_words)
        tailored["featured_projects"] = select_projects(master.get("featured_projects", []), job_words, max_projects)
    else:
        tailored["featured_projects"] = select_projects(master.get("featured_projects", []), set(), max_projects)

    return tailored


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Create tailored resume JSON from master resume JSON.")
    parser.add_argument("--master", type=Path, default=DEFAULT_MASTER)
    parser.add_argument("--job", type=Path, default=DEFAULT_JOB)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--max-projects", type=int, default=DEFAULT_MAX_PROJECTS)
    parser.add_argument("--headline", help="Reviewed job-target headline; defaults to the current master headline.")
    parser.add_argument("--summary", help="Reviewed, fact-supported job-target summary; defaults to the current master summary.")
    args = parser.parse_args()

    master = read_json(args.master)
    job_description = read_text(args.job)
    tailored = tailor(master, job_description, max_projects=args.max_projects, headline=args.headline, summary=args.summary)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(tailored, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
