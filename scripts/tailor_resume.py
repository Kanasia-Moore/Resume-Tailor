from __future__ import annotations

import json
import re
import unicodedata
from copy import deepcopy
from pathlib import Path

from validate_resume import REQUIRED_SECTION_ORDER

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DEFAULT_MASTER = DATA_DIR / "master_resume.json"
DEFAULT_JOB = DATA_DIR / "job_description.txt"
DEFAULT_OUTPUT = DATA_DIR / "tailored_resume.json"
DEFAULT_MAX_PROJECTS = 3
SECTION_ORDER = REQUIRED_SECTION_ORDER
EXPERIENCE_BULLET_LIMITS = {"AmeriCorps Member": 2, "Enumerator": 2}
EXPERIENCE_SIGNALS_PATH = DATA_DIR / "resume_experience_signals.json"
FOUNDATIONAL_TOOLS = ("SQL", "Python", "Excel", "Tableau", "BigQuery", "Pandas")
FUNCTIONAL_AREAS = (
    ("Inventory & Operations", ("inventory", "stock levels", "receiving", "stock control")),
    ("Distribution & Logistics", ("distribution", "logistics", "supply chain", "freight", "fulfillment")),
    ("Workforce & Resource Planning", ("workforce", "staffing", "resource planning", "capacity planning", "people analytics")),
    ("Finance & Reporting", ("financial", "finance", "financial reporting", "budgeting", "forecasting")),
    ("Business Operations", ("operations", "operational", "process improvement", "workflow")),
)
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
    return path.read_text(encoding="utf-8-sig") if path.exists() else ""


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


def normalize_text(value: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", value).casefold().replace("–", "-").replace("—", "-").replace("’", "'")).strip()


def resolve_evidence(master: dict, pointer: str):
    """Resolve a local JSON pointer; missing evidence never grants a skill."""
    value = master
    try:
        for piece in pointer.strip("/").split("/"):
            piece = piece.replace("~1", "/").replace("~0", "~")
            value = value[int(piece)] if isinstance(value, list) else value[piece]
        return value
    except (KeyError, IndexError, ValueError, TypeError):
        return None


def skill_catalog(master: dict) -> list[dict]:
    """Use verified master skills plus explicitly sourced transferable capabilities."""
    catalog = {}
    for category, labels in normalize_skills(master.get("skills", {})).items():
        for index, label in enumerate(labels):
            category_pointer = category.replace("/", "~1")
            terms = [label]
            if category == "Software/Platforms" and label.startswith("Microsoft "):
                terms.append(label.removeprefix("Microsoft "))
            catalog[label] = {"skill": label, "category": category,
                              "sources": [f"/skills/{category_pointer}/{index}"],
                              "terms": terms, "level": "verified", "group": label.casefold()}
    for entry in master.get("skill_evidence", []):
        base = catalog.get(entry["skill"], {})
        catalog[entry["skill"]] = {**base, **deepcopy(entry)}
    for entry in catalog.values():
        entry["evidence"] = [{"source": source, "text": resolve_evidence(master, source)}
                             for source in entry.get("sources", []) if resolve_evidence(master, source)]
    return list(catalog.values())


def matches_term(text: str, term: str) -> bool:
    # Terms are literal aliases, never regex supplied by a job posting.
    return bool(re.search(r"(?<!\w)" + re.escape(normalize_text(term)) + r"(?!\w)", normalize_text(text)))


def analyze_job(description: str, catalog: list[dict]) -> dict:
    """Recognize requirement sections and semantic aliases, not title-based buckets."""
    requirements = []
    section_priority = "responsibility"
    purpose = []
    for raw in description.splitlines():
        line = raw.strip().lstrip("#*- ").strip()
        if not line or line.startswith(("http", "Application:", "Reviewed ", "Canonical posting:")):
            continue
        normalized = normalize_text(line)
        if normalized.startswith(("representative test case", "test case:", "kanasia ", "candidate notes:", "location:", "compensation:", "salary:")):
            continue
        if re.fullmatch(r"(?:[\w/&.,-]+\s+){0,9}(?:analyst|intern|coordinator|specialist)(?:\s+\([^)]*\))?", normalized):
            continue
        if normalized in {"about the role", "your role", "the role", "role overview", "what you'll do", "what you will do"}:
            section_priority = "responsibility"
            continue
        if len(normalized) < 85 and re.fullmatch(r"(?:minimum |required |essential |preferred |optional |desired |nice.to.have |core |key |technical )?(?:qualifications|requirements|skills|responsibilities|duties)(?: include)?[: ]*", normalized):
            section_priority = "preferred" if re.search(r"preferred|optional|desired|nice.to.have", normalized) else "responsibility" if re.search(r"responsibilities|duties", normalized) else "required"
            continue
        if normalized in {"about us", "about the company", "benefits", "compensation"}:
            section_priority = "context"
            continue
        for sentence in re.split(r"(?<=[.!?;])\s+", line):
            text = normalize_text(sentence)
            if re.search(r"not required|no (?:experience|proficiency|knowledge) (?:in .+ )?(?:is )?required|no need for", text):
                priority = "optional"
            elif re.search(r"preferred|nice.to.have|optional|a plus|desirable", text):
                priority = "preferred"
            elif re.search(r"\brequired\b|\bmust\b|\bminimum\b|\bessential\b", text):
                priority = "required"
            else:
                priority = section_priority
            if priority == "responsibility" and len(purpose) < 3:
                purpose.append(sentence)
            matches = []
            for entry in catalog:
                terms = [term for term in entry.get("terms", [entry["skill"]]) if matches_term(sentence, term)]
                if not terms:
                    continue
                ownership_gap = entry.get("level") == "applying" and entry["skill"] in {"SOP Adherence", "Regulatory Compliance", "Procedural Consistency"} and bool(re.search(r"\b(?:author|design|develop|creat|manag|own|lead|writ|draft)\w*\b.{0,45}\b(?:sops?|procedures?|compliance programs?)\b", text))
                level_gap = entry.get("level") != "advanced" and bool(re.search(r"\badvanced\b|\bexpert\b|\bmastery\b", text))
                technique_gap = entry["skill"] == "SQL" and any(matches_term(sentence, term) for term in ["window functions", "window function"]) and not any(e["skill"] == "SQL Window Functions" and e["evidence"] for e in catalog)
                matches.append({"skill": entry["skill"], "terms": terms,
                                "status": "not_demonstrated" if not entry["evidence"] else "partial" if ownership_gap or level_gap or technique_gap else "supported",
                                "note": "Applying procedures does not establish authorship or program ownership." if ownership_gap else "Recent familiarity does not establish advanced proficiency." if level_gap and entry.get("level") == "recent_familiarity" else "Verified use does not establish advanced proficiency." if level_gap else "SQL familiarity does not establish window-function experience." if technique_gap else ""})
            requirements.append({"text": sentence, "priority": priority,
                                 "weight": {"required": 6, "responsibility": 4, "preferred": 2, "context": 0, "optional": 0}[priority],
                                 "manual_review": "Check the exact duration, credential, and completion status against verified facts; matching a skill does not establish this qualification." if re.search(r"\b\d+\+?\s*(?:months?|years?)\b|\bdegree\b|\bbachelor|\bcertification\b", text) else "",
                                 "matches": matches})
    # Repeated text may strengthen confidence, but cannot inflate ranking without bound.
    unique = list({(r["text"].casefold(), r["priority"]): r for r in requirements}.values())
    return {"purpose_and_duties": purpose, "requirements": unique,
            "method": "Section-aware literal/alias matching against verified evidence; weights are relevance ranks, not ATS scores."}


def select_contextual_skills(master: dict, analysis: dict, catalog: list[dict]) -> tuple[dict, list[dict]]:
    selected = {category: [] for category in SKILL_CATEGORY_ORDER}
    decisions = []
    technical_quality = any(any(m["skill"] == "Data Validation" and m["status"] == "supported" for m in r["matches"]) and re.search(r"\bsql\b|\bschema\b|\bjoins?\b|\bdatasets?\b", r["text"], re.I) for r in analysis["requirements"] if r["weight"] > 0)
    record_quality = any(any(m["skill"] in {"Record Verification", "Data Accuracy"} and m["status"] == "supported" for m in r["matches"]) and re.search(r"\bclaims?\b|\brecords?\b|\beligibility\b|\bforms?\b", r["text"], re.I) for r in analysis["requirements"] if r["weight"] > 0)
    for entry in catalog:
        hits = [(requirement, match) for requirement in analysis["requirements"] for match in requirement["matches"] if match["skill"] == entry["skill"] and requirement["weight"] > 0]
        supported = [(r, m) for r, m in hits if m["status"] == "supported"]
        exact = any(matches_term(r["text"], entry["skill"]) for r, _ in supported)
        relevance = max((r["weight"] for r, _ in supported), default=0) + (1 if exact else 0)
        group = entry.get("group", entry["skill"].casefold())
        separate_scopes = group == "data_quality" and technical_quality and record_quality
        if separate_scopes:
            group += ":technical" if entry["skill"] == "Data Validation" else ":records"
        decisions.append({"skill": entry["skill"], "category": entry["category"],
                          "group": group,
                          "scope_note": "This job separately requests technical dataset validation and procedural record verification." if separate_scopes else "",
                          "level": entry.get("level", "verified"), "evidence": entry["evidence"],
                          "requirements": [r["text"] for r, _ in hits], "rank": relevance,
                          "selected": False, "reason": "No supported job-specific requirement."})
    limits = {"Strengths": 4, "Tools/Languages": 6, "Data Management": 6, "Software/Platforms": 3}
    groups = set()
    for decision in sorted(decisions, key=lambda d: d["rank"], reverse=True):
        category = decision["category"]
        if not decision["rank"] or not decision["evidence"]:
            continue
        if decision["group"] in groups:
            decision["reason"] = "Equivalent competency is already represented by a stronger or more exact match."
        elif len(selected[category]) >= limits[category]:
            decision["reason"] = "Stronger matches fill the category; additional keywords would add little value."
        else:
            decision["selected"] = True
            decision["reason"] = "Supported by cited master evidence and a prioritized job requirement."
            selected[category].append(decision["skill"])
            groups.add(decision["group"])
    tools = selected["Tools/Languages"]
    by_skill = {decision["skill"]: decision for decision in decisions}
    for label in FOUNDATIONAL_TOOLS:
        decision = by_skill.get(label)
        if not decision or not decision["evidence"] or decision["selected"] or decision["requirements"]:
            continue
        if decision["group"] in groups:
            continue
        tools.append(label)
        groups.add(decision["group"])
        decision.update(selected=True, reason="Retained as a verified foundational analytics tool.")
    return selected, decisions


def contextual_score(text: str, analysis: dict, catalog: list[dict]) -> int:
    weights = {}
    for requirement in analysis["requirements"]:
        if not requirement["weight"]:
            continue
        relevant = [e for e in catalog if any(m["skill"] == e["skill"] and m["status"] == "supported" for m in requirement["matches"])]
        for entry in relevant:
            if any(matches_term(text, term) for term in entry.get("terms", [entry["skill"]])):
                group = entry.get("group", entry["skill"])
                weights[group] = max(weights.get(group, 0), requirement["weight"])
    return sum(weights.values())


def rank_experience(experience: list[dict], analysis: dict, catalog: list[dict]) -> None:
    """Prioritize a complementary set of verified bullets across the resume."""
    signals = read_json(EXPERIENCE_SIGNALS_PATH)
    skill_groups = {entry["skill"]: entry["group"] for entry in catalog}
    demand = {}
    for requirement in analysis["requirements"]:
        for match in requirement["matches"]:
            if match["status"] == "supported":
                group = skill_groups[match["skill"]]
                demand[group] = max(demand.get(group, 0), requirement["weight"])

    # Reserve the Census competencies that will appear regardless of job rank.
    covered = set()
    if any(item["role"] == "Enumerator" and item.get("included") is not False for item in experience):
        covered.update(("data_collection", "data_quality"))
    for item in experience:
        if item.get("included") is False:
            continue
        role = item["role"]
        role_signals = signals.get(role, {})
        ranked = []
        for index, bullet in enumerate(item.get("bullets", [])):
            signal = role_signals.get(str(index), {})
            groups = signal.get("groups", [])
            semantic = max((demand.get(group, 0) for group in groups), default=0)
            direct = min(contextual_score(bullet, analysis, catalog), 6)
            score = semantic + 0.5 * direct + 2 * signal.get("strength", 0)
            ranked.append((bullet, groups, score))

        selected = []
        for _ in range(min(len(ranked), EXPERIENCE_BULLET_LIMITS.get(role, 3))):
            def selection_score(candidate):
                _, groups, score = candidate
                primary = groups[0] if groups else ""
                return score - (5 if primary in covered else 0)

            best = max(ranked, key=selection_score)
            ranked.remove(best)
            bullet, groups, _ = best
            selected.append(bullet)
            if groups and role != "Enumerator":
                covered.add(groups[0])

        item["bullets"] = selected + [
            bullet for bullet, _, _ in sorted(ranked, key=lambda candidate: candidate[2], reverse=True)
        ]


def target_headline(description: str, analysis: dict) -> str:
    """Describe the candidate's discipline and the target work, without claiming the title."""
    title = ""
    for line in [line for line in description.splitlines() if line.strip()][:6]:
        line = re.sub(r"^(?:role|title|job title):\s*", "", line.strip().lstrip("# "), flags=re.I)
        if len(line) < 85 and re.search(r"\b(?:analyst|intern|coordinator|specialist|associate)\b", line, re.I):
            title = line
            break

    def relevance(area):
        _, terms = area
        title_matches = sum(matches_term(title, term) for term in terms)
        duty_weight = max(
            (item["weight"] for item in analysis["requirements"]
             if any(matches_term(item["text"], term) for term in terms)),
            default=0,
        )
        return title_matches, duty_weight

    area = max(FUNCTIONAL_AREAS, key=relevance)
    focus = area[0] if relevance(area) != (0, 0) else "Business & Operational Insights"
    return f"Data Analyst | {focus}"


def contextual_summary(master: dict, skills: dict) -> str:
    opening = master.get("tailoring_profile", {}).get("summary_opening") or master.get("professional_summary", "").split(". ")[0] + "."
    analytical_focus = {
        "Data Validation": "data validation",
        "Data Cleaning": "data preparation",
        "Exploratory Data Analysis": "exploratory analysis",
        "Record Verification": "record verification",
        "Operations Analysis": "operations analysis",
        "Process Improvement": "operational problem-solving",
        "Root-Cause Analysis": "root-cause analysis",
        "Workforce Analytics": "workforce analysis",
        "KPI Reporting": "KPI reporting",
        "Dashboard Development": "dashboard development",
    }
    applied_tools = {
        "Excel": "Excel-based analysis",
        "SQL": "SQL analysis",
        "BigQuery": "SQL analysis",
        "Python": "Python-based analysis",
        "Pandas": "Python-based analysis",
        "Google Sheets": "spreadsheet modeling",
        "Tableau": "Tableau reporting",
    }
    focus = next((analytical_focus[label] for label in skills["Data Management"] if label in analytical_focus), "")
    if not focus and "Data Validation" in normalize_skills(master.get("skills", {}))["Data Management"]:
        focus = analytical_focus["Data Validation"]
    tool = next((applied_tools[label] for label in skills["Tools/Languages"] if label in applied_tools), "")
    value = " and ".join(dict.fromkeys(filter(None, (focus, tool))))
    return f"{opening} Skilled in {value}." if value else opening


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


def select_projects(projects: list[dict], job_words: set[str], max_projects: int,
                    *, analysis: dict | None = None, catalog: list[dict] | None = None) -> list[dict]:
    """Rank projects for a target job while preserving the full project library."""
    if max_projects < 3:
        raise ValueError("Every resume requires at least three distinct verified projects; --max-projects must be 3 or more.")
    def project_score(project: dict) -> int:
        if analysis is not None:
            text = " ".join([project.get("title", ""), *project.get("tools", []), *project.get("themes", []), *project.get("bullets", [])])
            return contextual_score(text, analysis, catalog or [])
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
    catalog = skill_catalog(master)
    analysis = analyze_job(job_description, catalog) if job_description.strip() else None
    decisions = []
    if analysis:
        tailored["skills"], decisions = select_contextual_skills(master, analysis, catalog)
        tailored["professional_summary"] = contextual_summary(master, tailored["skills"])
        tailored["headline"] = target_headline(job_description, analysis)
    if headline:
        tailored["headline"] = re.sub(r"\s*\((?:entry.level|junior|senior)\)\s*", "", headline, flags=re.I).strip()
    if summary:
        tailored["professional_summary"] = summary
    job_words = keywords(job_description)
    tailored["tailoring"] = {
        "source": "data/master_resume.json",
        "job_description": "data/job_description.txt" if job_description else None,
        "notes": [
            "Identity/contact fields and URL fields are copied from the master resume.",
            "Job-matched skills lead, followed by verified foundational analytics tools.",
            "Experience and project bullets may be reordered, but no factual text is automatically rewritten.",
            "The full master project library is preserved; excluded projects are kept with included=false.",
        ],
        "max_included_projects": max_projects,
    }

    if analysis:
        tailored["featured_projects"] = select_projects(master.get("featured_projects", []), job_words, max_projects, analysis=analysis, catalog=catalog)
        rank_experience(tailored["professional_experience"], analysis, catalog)
        for entry in tailored["featured_projects"]:
            entry["bullets"] = sorted(entry.get("bullets", []), key=lambda bullet: contextual_score(bullet, analysis, catalog), reverse=True)
            if entry.get("status", "").casefold() in {"in progress", "in development", "planned"} and "in progress" not in entry.get("context", "").casefold():
                entry["context"] = entry.get("context", "") + " — In Progress"
        review = {"job_analysis": analysis, "skill_decisions": decisions,
                  "gaps_or_clarifications": [{"requirement": r["text"], "priority": r["priority"],
                      "matches": [m for m in r["matches"] if m["status"] != "supported"],
                      "note": r["manual_review"] or ("Unrecognized requirement needs human evidence review." if not r["matches"] else "Review partial or unsupported requirements; do not add them as skills.")}
                      for r in analysis["requirements"] if r["priority"] in {"required", "responsibility", "preferred"} and (r["manual_review"] or not r["matches"] or any(m["status"] != "supported" for m in r["matches"]))],
                  "project_selection": [{"title": p["title"], "included": p["included"],
                      "reason": "Ranked by supported job requirements; minimum three distinct verified projects retained."} for p in tailored["featured_projects"]],
                  "experience_policy": "Prioritized job relevance, strength of verified evidence, and complementary competencies. Original bullets are preserved."}
        for decision in decisions:
            entry = next(e for e in catalog if e["skill"] == decision["skill"])
            decision["represented_in"] = []
            for section, label in [("featured_projects", "Featured Projects"), ("professional_experience", "Professional Experience")]:
                corpus = " ".join(b for item in tailored[section] if item.get("included") is not False for b in item.get("bullets", []))
                if any(matches_term(corpus, term) for term in entry.get("terms", [entry["skill"]])):
                    decision["represented_in"].append(label)
        tailored["tailoring"]["matching_review"] = review
        from select_resume_strengths import default_strength_ids, select_strengths

        tailored["strength_ids"] = [
            strength["id"] for strength in select_strengths(master, default_strength_ids(), job_description)
        ]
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
    parser.add_argument("--review", type=Path, default=ROOT / "output/matching_review.json", help="Local evidence and requirement review (no ATS score).")
    args = parser.parse_args()

    master = read_json(args.master)
    job_description = read_text(args.job)
    tailored = tailor(master, job_description, max_projects=args.max_projects, headline=args.headline, summary=args.summary)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(tailored, indent=2, ensure_ascii=False), encoding="utf-8")
    args.review.parent.mkdir(parents=True, exist_ok=True)
    args.review.write_text(json.dumps(tailored.get("tailoring", {}).get("matching_review", {"note": "General resume; no job supplied."}), indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
