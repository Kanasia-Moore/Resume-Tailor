from __future__ import annotations

import html
import json
import re
import subprocess
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import parse_qs, quote_plus, unquote, urlparse

import markdown as markdown_lib
import requests
import typer
import yaml
from bs4 import BeautifulSoup
from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate, Spacer
from rich.console import Console
from rich.table import Table

app = typer.Typer(help="Job search, resume tailoring, ATS review, and PDF export helper.")
console = Console()

ROOT = Path(__file__).resolve().parents[1]
JOBS_DIR = ROOT / "jobs"
APPLICATIONS_DIR = ROOT / "Applications"
PROFILE_FILE = ROOT / "profile" / "profile.md"
RESUME_TEMPLATE = ROOT / "templates" / "resume-template.md"
COVER_TEMPLATE = ROOT / "templates" / "cover-letter-template.md"
CONFIG_DIR = ROOT / "config"
SEARCHES_FILE = CONFIG_DIR / "job-searches.md"
TRACKER_FILE = ROOT / "application-tracker.md"
APPLICANT_INFO_FILE = CONFIG_DIR / "applicant-info.md"
MASTER_RESUME_FILE = ROOT / "data" / "master_resume.yaml"
MASTER_RESUME_JSON = ROOT / "data" / "master_resume.json"
TAILORED_RESUME_JSON = ROOT / "data" / "tailored_resume.json"
JOB_DESCRIPTION_TXT = ROOT / "data" / "job_description.txt"
OUTPUT_DIR = ROOT / "output"
OUTPUT_RESUME_HTML = OUTPUT_DIR / "tailored_resume.html"
OUTPUT_RESUME_PDF = OUTPUT_DIR / "tailored_resume.pdf"
OUTPUT_HYPERLINK_REPORT = OUTPUT_DIR / "hyperlink_report.json"
SCRIPT_DIR = ROOT / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))
from tailor_resume import tailor as tailor_for_job, skill_catalog, analyze_job, matches_term
from interview_prep import write_guide

STOPWORDS = {
    "about", "above", "after", "again", "against", "also", "and", "any", "are",
    "because", "been", "being", "below", "between", "both", "but", "can", "did",
    "does", "doing", "during", "each", "few", "for", "from", "further", "had",
    "has", "have", "having", "her", "here", "hers", "him", "his", "how", "into",
    "its", "itself", "job", "more", "most", "not", "off", "once", "only", "our",
    "ours", "out", "over", "own", "per", "role", "same", "she", "should", "some",
    "such", "than", "that", "the", "their", "them", "then", "there", "these",
    "they", "this", "those", "through", "too", "under", "until", "very", "was",
    "were", "what", "when", "where", "which", "while", "who", "why", "will",
    "with", "work", "would", "you", "your",
}

PHRASE_PATTERNS = [
    "project management", "data analysis", "customer service", "stakeholder management",
    "problem solving", "communication skills", "microsoft excel", "google sheets",
    "salesforce", "sql", "python", "tableau", "power bi", "crm", "research",
    "operations", "process improvement", "cross-functional", "social media",
    "content creation", "administrative", "reporting", "analytics",
]


def slugify(value: str) -> str:
    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-") or "job"


def ensure_dirs() -> None:
    JOBS_DIR.mkdir(exist_ok=True)
    APPLICATIONS_DIR.mkdir(exist_ok=True)
    CONFIG_DIR.mkdir(exist_ok=True)


def fetch_url_text(url: str) -> str:
    response = requests.get(
        url,
        timeout=20,
        headers={"User-Agent": "Mozilla/5.0 job-application-helper"},
    )
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    text = soup.get_text("\n")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return "\n".join(lines)


def clean_result_url(url: str) -> str:
    if "duckduckgo.com/l/" in url:
        parsed = urlparse(url)
        uddg = parse_qs(parsed.query).get("uddg")
        if uddg:
            return unquote(uddg[0])
    return url


def web_search(query: str, limit: int = 10) -> list[tuple[str, str, str]]:
    url = f"https://duckduckgo.com/html/?q={quote_plus(query)}"
    response = requests.get(url, timeout=20, headers={"User-Agent": "Mozilla/5.0"})
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    results = []
    for item in soup.select(".result"):
        title = item.select_one(".result__title")
        link = item.select_one(".result__a")
        snippet = item.select_one(".result__snippet")
        if title and link:
            results.append(
                (
                    html.unescape(title.get_text(" ", strip=True)),
                    clean_result_url(link.get("href", "")),
                    html.unescape(snippet.get_text(" ", strip=True)) if snippet else "",
                )
            )
        if len(results) >= limit:
            break
    return results


def extract_keywords(text: str, limit: int = 30) -> list[tuple[str, int]]:
    lowered = text.lower()
    words = re.findall(r"[a-z][a-z0-9+#.-]{2,}", lowered)
    counts = Counter(word for word in words if word not in STOPWORDS and len(word) > 2)

    for phrase in PHRASE_PATTERNS:
        count = lowered.count(phrase)
        if count:
            counts[phrase] += count + 2

    return counts.most_common(limit)


def read_file(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write_file(path: Path, content: str) -> None:
    path.parent.mkdir(exist_ok=True)
    path.write_text(content, encoding="utf-8")


def load_yaml(path: Path) -> dict:
    return yaml.safe_load(read_file(path)) or {}


def infer_company_role(job_file: Path, text: str) -> tuple[str, str]:
    stem = job_file.stem.replace("-", " ").title()
    company = "Company Name"
    role = stem
    for line in text.splitlines()[:30]:
        clean = line.strip("#:- ")
        if clean.lower().startswith("company"):
            company = clean.split(":", 1)[-1].strip() or company
        if clean.lower().startswith("role"):
            role = clean.split(":", 1)[-1].strip() or role
    return company, role


def find_source_url(text: str) -> str | None:
    for line in text.splitlines()[:40]:
        if line.lower().startswith("source:"):
            source = line.split(":", 1)[1].strip()
            if source.startswith("http://") or source.startswith("https://"):
                return source
    match = re.search(r"https?://\S+", text)
    return match.group(0).rstrip(").,") if match else None


def load_applicant_info() -> dict[str, str]:
    if not APPLICANT_INFO_FILE.exists():
        return {}
    info: dict[str, str] = {}
    for line in read_file(APPLICANT_INFO_FILE).splitlines():
        clean = line.strip().lstrip("-").strip()
        if ":" not in clean or clean.startswith("#"):
            continue
        key, value = clean.split(":", 1)
        value = value.strip()
        if value and not value.startswith("["):
            info[key.strip().lower()] = value
    return info


def applicant_value(info: dict[str, str], *keys: str) -> str | None:
    for key in keys:
        value = info.get(key.lower())
        if value:
            return value
    return None


def fill_locator(locator, value: str) -> bool:
    try:
        if locator.count() == 0:
            return False
        target = locator.first
        tag_name = target.evaluate("el => el.tagName.toLowerCase()", timeout=800)
        input_type = target.get_attribute("type", timeout=800) or ""
        if tag_name == "input" and input_type.lower() in {"file", "submit", "button", "checkbox", "radio", "password"}:
            return False
        target.fill(value, timeout=1200)
        return True
    except Exception:
        return False


def fill_basic_application_fields(page, info: dict[str, str]) -> list[str]:
    fields = [
        (("first name", "given name"), applicant_value(info, "first name")),
        (("last name", "family name", "surname"), applicant_value(info, "last name")),
        (("full name", "name"), applicant_value(info, "full name")),
        (("email", "email address"), applicant_value(info, "email")),
        (("city",), applicant_value(info, "city")),
        (("state",), applicant_value(info, "state")),
        (("location",), applicant_value(info, "location")),
        (("linkedin", "linkedin profile"), applicant_value(info, "linkedin")),
        (("github", "github profile"), applicant_value(info, "github")),
        (("portfolio", "website"), applicant_value(info, "portfolio", "website")),
        (("salary", "desired salary", "compensation"), applicant_value(info, "salary", "salary expectation")),
    ]
    filled: list[str] = []
    for labels, value in fields:
        if not value:
            continue
        for label in labels:
            if fill_locator(page.get_by_label(label, exact=False), value):
                filled.append(label)
                break
            if fill_locator(page.get_by_placeholder(label, exact=False), value):
                filled.append(label)
                break
    return filled


def is_resume_file(path: Path) -> bool:
    return "resume" in path.stem.lower()


def run_script(script_name: str, *args: str) -> None:
    command = [sys.executable, str(SCRIPT_DIR / script_name), *args]
    subprocess.run(command, check=True, cwd=str(ROOT))


def build_resume_pdf(markdown_file: Path, output: Path) -> None:
    text = read_file(markdown_file)
    html_text = markdown_lib.markdown(text)
    soup = BeautifulSoup(html_text, "html.parser")

    doc = SimpleDocTemplate(
        str(output),
        pagesize=LETTER,
        title=markdown_file.stem,
        leftMargin=0.65 * inch,
        rightMargin=0.65 * inch,
        topMargin=0.45 * inch,
        bottomMargin=0.5 * inch,
    )

    styles = {
        "name": ParagraphStyle(
            "ResumeName",
            fontName="Helvetica-Bold",
            fontSize=18,
            leading=21,
            alignment=1,
            spaceAfter=4,
        ),
        "links": ParagraphStyle(
            "ResumeLinks",
            fontName="Helvetica",
            fontSize=9,
            leading=11,
            alignment=1,
            textColor=colors.HexColor("#0f4aa3"),
            spaceAfter=8,
        ),
        "body": ParagraphStyle(
            "ResumeBody",
            fontName="Helvetica",
            fontSize=9.2,
            leading=11.2,
            spaceAfter=4,
        ),
        "bullet": ParagraphStyle(
            "ResumeBullet",
            fontName="Helvetica",
            fontSize=9.1,
            leading=10.8,
            leftIndent=12,
            firstLineIndent=-8,
            spaceAfter=2.5,
        ),
        "section": ParagraphStyle(
            "ResumeSection",
            fontName="Helvetica-Bold",
            fontSize=10.5,
            leading=12,
            alignment=1,
            spaceBefore=6,
            spaceAfter=4,
        ),
        "subhead": ParagraphStyle(
            "ResumeSubhead",
            fontName="Helvetica-Bold",
            fontSize=9.5,
            leading=11.2,
            spaceBefore=4,
            spaceAfter=2,
        ),
    }

    story = []
    seen_first_paragraph = False
    for element in soup.find_all(["h1", "h2", "h3", "p", "li"]):
        content = element.get_text(" ", strip=True)
        if not content:
            continue

        if element.name == "h1":
            story.append(Paragraph(content, styles["name"]))
            continue

        if element.name == "h2":
            story.append(Spacer(1, 3))
            story.append(HRFlowable(width="100%", thickness=0.6, color=colors.black, spaceBefore=1, spaceAfter=3))
            story.append(Paragraph(content.upper(), styles["section"]))
            story.append(HRFlowable(width="100%", thickness=0.6, color=colors.black, spaceBefore=1, spaceAfter=4))
            continue

        if element.name == "h3":
            story.append(Paragraph(content, styles["subhead"]))
            continue

        if element.name == "li":
            story.append(Paragraph(f"- {content}", styles["bullet"]))
            continue

        if element.name == "p":
            # The first paragraph after the name is usually the centered link row.
            if not seen_first_paragraph and ("linkedin" in content.lower() or "github" in content.lower() or "tableau" in content.lower()):
                story.append(Paragraph(content, styles["links"]))
            else:
                story.append(Paragraph(content, styles["body"]))
            seen_first_paragraph = True

    doc.build(story)


def markdown_results(title: str, query: str, results: list[tuple[str, str, str]]) -> str:
    lines = [f"## {title}", "", f"Query: `{query}`", ""]
    for index, (result_title, link, snippet) in enumerate(results, start=1):
        lines.append(f"{index}. [{result_title}]({link})")
        if snippet:
            lines.append(f"   - {snippet}")
    lines.append("")
    return "\n".join(lines)


def print_results(title: str, query: str, results: list[tuple[str, str, str]]) -> None:
    table = Table(title=title)
    table.add_column("#", justify="right")
    table.add_column("Title")
    table.add_column("URL")
    table.add_column("Snippet")
    for index, (result_title, link, snippet) in enumerate(results, start=1):
        table.add_row(str(index), result_title, link, snippet)
    console.print(table)


def build_application_package(job_file: Path, include_research: bool = True) -> Path:
    ensure_dirs()
    job_text = read_file(job_file)
    profile = read_file(PROFILE_FILE) if PROFILE_FILE.exists() else ""
    company, role = infer_company_role(job_file, job_text)
    base = slugify(f"{company}-{role}")
    package_dir = APPLICATIONS_DIR / base
    package_dir.mkdir(exist_ok=True)
    agent_dir = package_dir / "_agent"
    agent_dir.mkdir(exist_ok=True)
    contextual = tailor_for_job(json.loads(read_file(MASTER_RESUME_JSON)), job_text)
    write_file(agent_dir / "matching-review.json", json.dumps(contextual["tailoring"].get("matching_review", {}), indent=2, ensure_ascii=False))
    matched_skills = ", ".join(skill for values in contextual["skills"].values() for skill in values)
    keywords = extract_keywords(job_text, 35)
    keyword_text = ", ".join(keyword for keyword, _ in keywords[:20])

    resume = f"""# {company} - {role} Tailored Resume Draft

> Draft guidance: preserve the existing header and professional links exactly; do not add contact information. Use exactly one dynamically generated job-targeted headline with the summary directly beneath it.

## Target Keywords

{keyword_text}

## Role Priorities

- Supported job-specific skills to prioritize: {matched_skills}
- Use `_agent/matching-review.json` for required/preferred distinctions, evidence citations, involvement levels, and gaps. Keyword counts are only a secondary reference.
- Education handling: Western Governors University; Bachelor of Science in Data Analytics; Expected Graduation: December 2027. Preserve existing certifications and do not imply degree completion.
- Layout and positioning: follow `config/ats-tailoring-rules.md` and the current general resume baseline in `data/master_resume.json`; for every role, select at least three distinct relevant projects and order technical skills, projects, experience, education. Tailor confident headline and summary wording from the current master baseline.

## Resume Draft Workspace

Use the profile below and the resume template to produce the final tailored resume.

Important resume tailoring rule: keep Kanasia's resume compact and visually close to her original resume. Do not create a longer resume just to add keywords. Prefer small phrase-level changes to existing summary, skills, project bullets, and experience bullets. Keep the summary to one paragraph and keep most entries to 3-4 bullets. Add a bullet only when a major job requirement cannot be covered truthfully in an existing line.

### Profile Source

{profile}

### Template

{read_file(RESUME_TEMPLATE)}
"""

    cover = f"""# {company} - {role} Cover Letter Draft

## Target Angle

Use the job description, profile, documented motivations, experience library, and project evidence to connect the employer's needs with Kanasia's interests and contribution. Follow templates/cover-letter-template.md: use a warm, role-specific expression of interest, connect personal curiosity to employer needs, and weave professional mindset into evidence of potential contribution. Use the approved integrated narrative rather than a fixed opening or a separate personality paragraph. No fixed word-count target; prefer one page while retaining meaningful content. Show how she works and why this opportunity fits her direction. Do not repeat motivations or resume summaries, inventory tools and metrics, or fabricate personal stories or employer admiration. Adapt employment versus project emphasis to relevance. Keep preparation notes out of the letter.

Use only 1-2 strong examples. Show what Kanasia noticed, what she did, how she thought about the problem or responsibility, and why that matters for this employer. Clearly distinguish professional experience from portfolio or simulated project work. Avoid generic openings such as "I am excited to apply," "I would bring strong...," or qualification lists.

## Keywords and Themes

{keyword_text}

## Draft Workspace

{read_file(COVER_TEMPLATE)}
"""

    ats_lines = [
        "# ATS-Style Review",
        "",
        f"Job: {company} - {role}",
        "",
        "## Job Description Parsing",
        "",
        "Parse the entire job description and review matching-review.json. Do not begin with keyword frequency or an arbitrary ATS score.",
        "",
        "### Core Responsibilities",
        "",
        "- High Priority:",
        "- Medium Priority:",
        "- Low Priority:",
        "",
        "### Required Skills & Competencies",
        "",
        "- High Priority:",
        "- Medium Priority:",
        "- Low Priority:",
        "",
        "### Preferred Skills",
        "",
        "- Preferred / nice-to-have items:",
        "",
        "### Tools & Technologies",
        "",
        "- Required tools/platforms/languages:",
        "- Preferred tools/platforms/languages:",
        "",
        "### Qualifications",
        "",
        "- Required:",
        "- Preferred:",
        "- Optional:",
        "",
        "## Requirement Evidence Comparison",
        "",
        "For each high- and medium-priority requirement, classify resume evidence as: Clearly Demonstrates It, Demonstrates It Using Different Language, Possibly Demonstrates It but Needs Clarification, or Does Not Currently Demonstrate It.",
        "",
        "| Priority | Requirement | Evidence Classification | Resume Evidence | Notes |",
        "| --- | --- | --- | --- | --- |",
        "",
        "## Evidence-Based Fit Assessment",
        "",
        "Describe supported strengths, partial matches, and unresolved requirements. Do not invent an ATS score.",
        "",
        "### Priority and Evidence Review",
        "",
        "- Required responsibilities and skills: supported / partial / not demonstrated / needs clarification.",
        "- Preferred qualifications: distinguish from essentials.",
        "- Involvement levels: familiarity, applying, performing, analyzing, developing, managing.",
        "",
        "## Strongest Areas of Alignment",
        "",
        "- ",
        "",
        "## Resume Communication Gaps",
        "",
        "- Capabilities Kanasia genuinely has but the resume does not communicate clearly enough.",
        "- ",
        "",
        "## Actual Experience Gaps",
        "",
        "- Requirements not currently demonstrated by verified background. Do not fix these by inserting keywords.",
        "- ",
        "",
        "## High-Priority Keywords or Concepts To Represent More Clearly",
        "",
        "- ",
        "",
        "## Sections or Bullets That Need Stronger Alignment",
        "",
        "- ",
        "",
        "## ATS Formatting or Parsing Issues",
        "",
        "- ",
        "",
        "## Final Recommendation",
        "",
        "Use one: Strong Apply, Apply, Apply With Tailoring, Stretch Opportunity, Low-Priority Application.",
        "",
        "## Keyword Reference",
        "",
        "Use exact terminology only when supported by evidence. Do not optimize toward a numerical ATS score.",
        "",
    ]
    for keyword, count in keywords:
        ats_lines.append(f"- {keyword} ({count})")

    brief = f"""# Research Brief and Interview Prep: {company} - {role}

## Role Summary

- Role:
- Team:
- Location:
- Main responsibilities:
- Top required skills:
- Best resume angle:
- Apply status:

## Company Research

- What the company does:
- Customers/users:
- Why this role matters:
- Useful company language:
- Recent/company context to review before applying:
  - Official site:
  - Careers:
  - Newsroom:
- Culture/work style:
- Risks or concerns:

## Interview Prep

- Why this role:
- Why this company:
- Relevant stories to use:
- Questions to ask:
  - How does this team measure success?
  - What operational or workforce problems would this person help solve first?
  - What data tools and reporting workflows does the team use?

## Job Keywords

{keyword_text}
"""

    task_prompt = f"""# Codex Task Prompt: {company} - {role}

Use this package to create polished application materials.

## Instructions

1. Read `profile/profile.md`.
2. Read `profile/voice-and-answer-style.md`.
3. Read `{job_file}`.
4. Read the files in this package.
5. Produce a polished tailored resume and cover letter for Kanasia.
6. Preserve the existing header and professional links exactly; do not add contact information. Keep exactly one dynamically generated job-targeted headline and the summary directly beneath it.
7. List Western Governors University, Bachelor of Science in Data Analytics, Expected Graduation: December 2027. Preserve existing certifications and do not imply degree completion.
8. Emphasize operations analytics, workforce analytics, people analytics, process improvement, systems-building, SQL, Tableau, reporting, and workflow improvement when they match the job.
9. For the resume, prioritize ATS/job-screening match first: exact role language, required skills, tools, and top-third alignment.
10. Preserve existing styling and compact bullet density. Follow `config/ats-tailoring-rules.md`: every resume uses technical skills, projects, experience, education after the header and summary, with at least three distinct relevant projects. Use the current general resume baseline from `data/master_resume.json` and present a developing analyst with established operational experience; tailor entry-level summaries to practical capabilities and contributions.
11. Tailor by editing existing wording first. Add new lines only for high-priority requirements that cannot fit into existing bullets.
12. For the cover letter and application answers, preserve more of Kanasia's voice while still using important role keywords.
13. Avoid obviously AI-generated language in all final materials.
14. Run an ATS-style review and revise once before final export.

## Output Files To Create

- Top level: `final-resume.pdf`, `final-cover-letter.pdf`, `application-answers.md`, `research-brief.md`, `interview-prep.md`.
- Agent folder: Markdown source files, drafts, ATS reviews, checklists, submission logs, prompts, raw research, HTML, JSON, and hyperlink reports.
"""

    write_file(agent_dir / "resume-draft.md", resume)
    write_file(agent_dir / "cover-letter-draft.md", cover)
    write_file(agent_dir / "ats-review.md", "\n".join(ats_lines))
    write_file(package_dir / "research-brief.md", brief)
    write_file(agent_dir / "codex-task-prompt.md", task_prompt)
    write_guide(job_text, company, role, package_dir)

    if include_research:
        research_text = research_company_text(company, role)
        write_file(agent_dir / "company-web-research.md", research_text)

    return package_dir


def build_apply_prep(job_file: Path) -> Path:
    package_dir = build_application_package(job_file, include_research=True)
    agent_dir = package_dir / "_agent"
    job_text = read_file(job_file)
    company, role = infer_company_role(job_file, job_text)

    checklist = f"""# Apply Checklist: {company} - {role}

Use this before submitting the application.

## Scam and Safety Check

- [ ] Company name matches a real website and careers page.
- [ ] Application URL is on the company site or a trusted job platform.
- [ ] No request for payment, gift cards, banking login, SSN, or full identity documents before an offer.
- [ ] Recruiter email domain looks legitimate.
- [ ] Pay range and requirements seem realistic.
- [ ] No pressure to move immediately to WhatsApp, Telegram, Signal, or personal email.

## Materials

- [ ] Final resume reviewed.
- [ ] Final cover letter reviewed, if required.
- [ ] Research brief reviewed.
- [ ] ATS review checked.
- [ ] Resume header follows privacy preference: New York, NY, email, selected links, no phone number by default.

## Application Form

- [ ] Contact information entered intentionally.
- [ ] Work authorization answers reviewed.
- [ ] Education answers are accurate and do not imply a completed degree.
- [ ] Salary expectation is aligned with $60,000+ preference.
- [ ] Voluntary demographic questions answered or skipped according to comfort.
- [ ] Custom questions answered using `application-answers.md`.
- [ ] Final preview reviewed before clicking submit.

## After Submit

- [ ] Save confirmation page or email.
- [ ] Update `application-tracker.md`.
- [ ] Add follow-up reminder.
"""

    answers = f"""# Application Answers: {company} - {role}

Use these as starting points. Edit before pasting into a job application.

Voice rule: keep answers clear, grounded, human, and specific. Use keywords naturally, but do not make answers sound robotic.

## Why are you interested in this role?

I am interested in this role because it connects directly to my focus on operations, workforce analytics, and process improvement. I enjoy working with data to identify patterns, solve practical problems, and create clearer systems that help teams work more effectively.

## Why are you interested in this company?

[Use details from `research-brief.md` and `company-web-research.md`. Mention what the company does, who it serves, and why the role's work matters.]

## Tell us about your relevant experience.

My background includes high-volume operational environments where accuracy, consistency, and clear communication are critical. In claims processing, I analyze 200+ healthcare claims daily while supporting data accuracy, eligibility validation, and policy compliance. I have also worked on analytics and automation projects involving fulfillment workflows, workforce structures, root-cause analysis, Tableau, SQL, Python, spreadsheets, and n8n workflow automation.

## What are your salary expectations?

My target compensation is $60,000+ depending on the full scope of the role, benefits, and work arrangement.

## Education wording

Google Data Analytics Certificate, Merit America. Enrolled at Western Governors University. Prior college coursework completed; no completed degree at this time.

## Work arrangement

Open to remote, hybrid, or on-site roles in New York, NY or remote-friendly teams.

## Short professional summary

Data analyst with a focus on operations, workforce, and people analytics, with experience analyzing high-volume workflows, improving process consistency, and translating data into actionable insights. Skilled in SQL, Python, Tableau, spreadsheets, reporting, and workflow automation.
"""

    log = f"""# Submission Log: {company} - {role}

- Company: {company}
- Role: {role}
- Date started: {date.today().isoformat()}
- Application URL:
- Submitted date:
- Status: Preparing
- Login/account used:
- Confirmation number or email:
- Follow-up date:
- Notes:
"""

    write_file(agent_dir / "apply-checklist.md", checklist)
    write_file(package_dir / "application-answers.md", answers)
    write_file(agent_dir / "submission-log.md", log)
    return package_dir


def applicant_info_template() -> str:
    return """# Applicant Info

This file is private and ignored by Git. Fill only what you are comfortable using for browser-assisted applications.

- First name:
- Last name:
- Full name:
- Email:
- City: New York
- State: NY
- Location: New York, NY
- LinkedIn: http://www.linkedin.com/in/kanasia-moore
- GitHub: https://github.com/Kanasia-Moore
- Tableau: https://public.tableau.com/app/profile/kanasia.moore/vizzes
- Portfolio:
- Salary expectation: 60000+

# Do not store SSN, banking info, passwords, identity documents, or other sensitive personal information here.
"""


def research_company_text(company: str, role: str | None = None, limit: int = 6) -> str:
    searches = [
        (f"{company} official website", "Official Website"),
        (f"{company} company overview what does it do", "Company Overview"),
        (f"{company} recent news", "Recent News"),
        (f"{company} careers {role or ''}".strip(), "Careers and Role Context"),
    ]
    sections = [f"# Company Web Research: {company}", "", f"Generated: {date.today().isoformat()}", ""]
    for query, title in searches:
        try:
            results = web_search(query, limit)
        except requests.RequestException as exc:
            sections.extend([f"## {title}", "", f"Search failed: {exc}", ""])
            continue
        sections.append(markdown_results(title, query, results))
    sections.extend(
        [
            "## Research Notes To Fill In",
            "",
            "- What the company does:",
            "- Who it serves:",
            "- Why this role matters:",
            "- Useful company language for cover letter:",
            "- Interview questions:",
        ]
    )
    return "\n".join(sections)


@app.command()
def search(
    query: str,
    limit: int = 10,
    save: bool = typer.Option(False, help="Save results to Applications/job-search-results.md."),
) -> None:
    """Search public web results for job postings."""
    full_query = f"{query} job posting"
    results = web_search(full_query, limit)
    print_results(f"Search results for: {query}", full_query, results)
    if save:
        ensure_dirs()
        content = f"# Job Search Results\n\nGenerated: {date.today().isoformat()}\n\n"
        content += markdown_results(f"Search: {query}", full_query, results)
        write_file(APPLICATIONS_DIR / "job-search-results.md", content)
        console.print(f"[green]Saved:[/green] {APPLICATIONS_DIR / 'job-search-results.md'}")


@app.command("search-plan")
def search_plan(limit: int = 5) -> None:
    """Run the saved job-search queries from config/job-searches.md."""
    ensure_dirs()
    if not SEARCHES_FILE.exists():
        raise typer.BadParameter(f"Missing {SEARCHES_FILE}.")
    queries = [
        line[2:].strip()
        for line in read_file(SEARCHES_FILE).splitlines()
        if line.startswith("- ") and line[2:].strip()
    ]
    content = f"# Job Search Plan Results\n\nGenerated: {date.today().isoformat()}\n\n"
    for query in queries:
        results = web_search(f"{query} job posting", limit)
        print_results(f"Search: {query}", query, results)
        content += markdown_results(f"Search: {query}", f"{query} job posting", results)
    write_file(APPLICATIONS_DIR / "job-search-plan-results.md", content)
    console.print(f"[green]Saved:[/green] {APPLICATIONS_DIR / 'job-search-plan-results.md'}")


@app.command("add-job")
def add_job(
    company: str = typer.Option(..., help="Company name."),
    role: str = typer.Option(..., help="Role title."),
    url: str | None = typer.Option(None, help="Job posting URL."),
    file: Path | None = typer.Option(None, help="Plain text job description file."),
) -> None:
    """Save a job posting from a URL or text file."""
    ensure_dirs()
    if not url and not file:
        raise typer.BadParameter("Provide --url or --file.")

    if url:
        body = fetch_url_text(url)
        source = url
    else:
        body = read_file(file)  # type: ignore[arg-type]
        source = str(file)

    path = JOBS_DIR / f"{slugify(company)}-{slugify(role)}.md"
    content = f"""# {company} - {role}

Company: {company}
Role: {role}
Source: {source}
Saved: {date.today().isoformat()}

## Job Posting

{body}
"""
    write_file(path, content)
    console.print(f"[green]Saved job posting:[/green] {path}")


@app.command()
def analyze(job_file: Path, limit: int = 30) -> None:
    """Analyze role requirements against verified skills and transferable evidence."""
    result = tailor_for_job(json.loads(read_file(MASTER_RESUME_JSON)), read_file(job_file))
    review = result["tailoring"].get("matching_review", {})
    write_file(OUTPUT_DIR / "matching_review.json", json.dumps(review, indent=2, ensure_ascii=False))
    table = Table(title=f"Contextual requirements: {job_file.name}")
    table.add_column("Priority")
    table.add_column("Requirement")
    table.add_column("Evidence matches")
    for requirement in review.get("job_analysis", {}).get("requirements", [])[:limit]:
        matches = "; ".join(m["skill"] + ": " + m["status"] for m in requirement["matches"]) or "Needs human evidence review"
        table.add_row(requirement["priority"], requirement["text"], matches)
    console.print(table)
    console.print("Evidence, omissions, and gaps saved to output/matching_review.json; no ATS score assigned.")


@app.command()
def draft(job_file: Path) -> None:
    """Create first-pass resume, cover letter, and research brief drafts."""
    ensure_dirs()
    job_text = read_file(job_file)
    profile = read_file(PROFILE_FILE) if PROFILE_FILE.exists() else ""
    company, role = infer_company_role(job_file, job_text)
    keywords = ", ".join(keyword for keyword, _ in extract_keywords(job_text, 18))
    base = slugify(f"{company}-{role}")

    resume = f"""# Tailored Resume Draft: {company} - {role}

> First draft created by the local helper. Review and replace bracketed placeholders before submitting.

## Target Keywords

{keywords}

## Source Profile Notes

{profile}

## Resume Draft

Tailoring rule: keep this close to Kanasia's original resume. Make targeted wording swaps for the job posting instead of adding more and more text.

{read_file(RESUME_TEMPLATE)}
"""
    cover = f"""# Cover Letter Draft: {company} - {role}

> First draft created by the local helper. Review and replace bracketed placeholders before submitting.

## Target Keywords and Themes

{keywords}

## Cover Letter Draft

{read_file(COVER_TEMPLATE)}
"""
    brief = f"""# Research Brief and Interview Prep: {company} - {role}

## Role Summary

- Role:
- Team:
- Location:
- Main responsibilities:
- Top required skills:
- Best resume angle:
- Apply status:

## Company Research

- What the company does:
- Customers/users:
- Why this role matters:
- Useful company language:
- Recent/company context to review before applying:
  - Official site:
  - Careers:
  - Newsroom:
- Culture/work style:
- Risks or concerns:

## Interview Prep

- Why this role:
- Why this company:
- Relevant stories to use:
- Questions to ask:
  - How does this team measure success?
  - What operational or workflow problems would this person help solve first?
  - What systems, tools, or reporting workflows does the team use?

## Job Keywords

{keywords}
"""
    draft_dir = APPLICATIONS_DIR / base
    agent_dir = draft_dir / "_agent"
    agent_dir.mkdir(parents=True, exist_ok=True)
    contextual = tailor_for_job(json.loads(read_file(MASTER_RESUME_JSON)), job_text)
    write_file(agent_dir / "matching-review.json", json.dumps(contextual["tailoring"].get("matching_review", {}), indent=2, ensure_ascii=False))
    resume += "\n\n## Contextual starting point\n\n" + contextual["professional_summary"] + "\n\nUse matching-review.json for selected skills, evidence, and gaps; do not copy the entire master skills list.\n"
    write_file(agent_dir / "resume-draft.md", resume)
    write_file(agent_dir / "cover-letter-draft.md", cover)
    write_file(draft_dir / "research-brief.md", brief)
    write_guide(job_text, company, role, draft_dir)
    console.print(f"[green]Drafts created in:[/green] {draft_dir}")


@app.command("interview-prep")
def interview_prep_command(
    job_file: Path,
    application_dir: Path = typer.Option(..., help="Application folder containing the resume and cover letter."),
    company: str = typer.Option(..., help="Employer name."),
    role: str = typer.Option(..., help="Position title."),
    refresh: bool = typer.Option(False, help="Generate a separate review proposal; preserve the active guide and personal edits."),
) -> None:
    """Prepare interview questions without modifying resumes or cover letters."""
    path = write_guide(read_file(job_file), company, role, application_dir, refresh=refresh)
    console.print(f"Interview guide: {path}")


@app.command("research-company")
def research_company(
    company: str,
    role: str | None = typer.Option(None, help="Optional role title for career/team context."),
) -> None:
    """Search the web and create a company research brief in Applications."""
    ensure_dirs()
    content = research_company_text(company, role)
    path = APPLICATIONS_DIR / f"{slugify(company)}-company-research.md"
    write_file(path, content)
    console.print(f"[green]Saved company research:[/green] {path}")


@app.command("package")
def package(
    job_file: Path,
    pdf: bool = typer.Option(False, help="Export _agent/final-resume.md and _agent/final-cover-letter.md to top-level PDFs if they exist."),
    no_research: bool = typer.Option(False, help="Skip web research."),
) -> None:
    """Create a full application package for a saved job."""
    package_dir = build_application_package(job_file, include_research=not no_research)
    if pdf:
        agent_dir = package_dir / "_agent"
        for name in ["final-resume.md", "final-cover-letter.md"]:
            markdown_file = agent_dir / name
            if markdown_file.exists():
                export_pdf(markdown_file, package_dir / Path(name).with_suffix(".pdf").name)
    console.print(f"[green]Application package created:[/green] {package_dir}")


@app.command("apply-prep")
def apply_prep(job_file: Path) -> None:
    """Prepare human-reviewed application submission materials."""
    package_dir = build_apply_prep(job_file)
    console.print(f"[green]Apply prep created:[/green] {package_dir}")
    console.print("Review _agent/apply-checklist.md before submitting anything.")


@app.command("init-applicant-info")
def init_applicant_info() -> None:
    """Create the private applicant info file used by browser assist."""
    ensure_dirs()
    if APPLICANT_INFO_FILE.exists():
        console.print(f"[yellow]Already exists:[/yellow] {APPLICANT_INFO_FILE}")
        return
    write_file(APPLICANT_INFO_FILE, applicant_info_template())
    console.print(f"[green]Created private applicant info file:[/green] {APPLICANT_INFO_FILE}")


@app.command("apply-browser")
def apply_browser(
    job_file: Path,
    url: str | None = typer.Option(None, help="Application URL. Defaults to Source URL in the job file."),
    fill_basic: bool = typer.Option(False, help="Fill basic fields from config/applicant-info.md. Never clicks submit."),
) -> None:
    """Open a visible browser for human-reviewed application submission."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        console.print("[red]Playwright is not installed.[/red] Run: python -m pip install -r requirements.txt")
        raise typer.Exit(1)

    package_dir = build_apply_prep(job_file)
    job_text = read_file(job_file)
    target_url = url or find_source_url(job_text)
    if not target_url:
        raise typer.BadParameter("No URL found. Pass --url with the application page URL.")

    info = load_applicant_info()
    if fill_basic and not info:
        console.print(f"[yellow]No applicant info found.[/yellow] Run: python src/job_agent.py init-applicant-info")
        console.print("Then fill config/applicant-info.md and rerun with --fill-basic.")
        fill_basic = False

    console.print(f"[green]Opening browser:[/green] {target_url}")
    console.print(f"[green]Application folder:[/green] {package_dir}")
    console.print("Safety rule: this tool never clicks Submit. Review every field yourself.")

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=False, slow_mo=75)
        page = browser.new_page()
        page.goto(target_url, wait_until="domcontentloaded", timeout=60000)
        if fill_basic:
            filled = fill_basic_application_fields(page, info)
            if filled:
                console.print("[green]Filled basic fields:[/green] " + ", ".join(filled))
            else:
                console.print("[yellow]No basic fields were filled. The site may use custom form controls.[/yellow]")
        console.print("Use the browser window to review/fill the application. Press Enter here when finished to close it.")
        input()
        browser.close()


@app.command("validate-master")
def validate_master(master_file: Path = MASTER_RESUME_FILE) -> None:
    """Validate the structured master resume source-of-truth file."""
    if not master_file.exists():
        raise typer.BadParameter(f"Missing master resume file: {master_file}")

    data = load_yaml(master_file)
    required_top = ["candidate", "targets", "verified_skills", "projects", "experience", "education"]
    missing = [key for key in required_top if key not in data]

    table = Table(title=f"Master Resume Validation: {master_file.name}")
    table.add_column("Check")
    table.add_column("Result")

    if missing:
        table.add_row("Required sections", f"Missing: {', '.join(missing)}")
    else:
        table.add_row("Required sections", "OK")

    candidate = data.get("candidate", {})
    table.add_row("Candidate name", candidate.get("name") or "Missing")
    table.add_row("Employment status", candidate.get("employment_status") or "Missing")

    skills = data.get("verified_skills", {})
    tools = skills.get("tools_languages", [])
    table.add_row("Verified tools/languages", str(len(tools)))

    projects = data.get("projects", [])
    in_progress = [p.get("name", "Unnamed") for p in projects if p.get("status") == "in progress"]
    table.add_row("Projects", str(len(projects)))
    table.add_row("In-progress projects", ", ".join(in_progress) if in_progress else "None")

    experience = data.get("experience", [])
    unconfirmed_dates = [
        f"{item.get('organization', 'Unknown')} ({item.get('end')})"
        for item in experience
        if "confirm" in str(item.get("end", "")).lower() or "[" in str(item.get("end", ""))
    ]
    table.add_row("Experience entries", str(len(experience)))
    table.add_row("Dates to confirm", ", ".join(unconfirmed_dates) if unconfirmed_dates else "None")

    education = data.get("education", [])
    incomplete_degrees = [
        item.get("institution", "Unknown")
        for item in education
        if item.get("completed_degree") is False
    ]
    table.add_row("Education entries", str(len(education)))
    table.add_row("Incomplete degrees clearly marked", ", ".join(incomplete_degrees) if incomplete_degrees else "None")

    console.print(table)


@app.command("track")
def track(
    company: str,
    role: str,
    status: str = typer.Option("Interested", help="Interested, Applied, Interviewing, Rejected, Offer, Closed."),
    url: str | None = typer.Option(None, help="Job posting or application URL."),
) -> None:
    """Add an application to the tracker."""
    if not TRACKER_FILE.exists():
        write_file(
            TRACKER_FILE,
            "# Application Tracker\n\n| Date | Company | Role | Status | URL | Notes |\n|---|---|---|---|---|---|\n",
        )
    with TRACKER_FILE.open("a", encoding="utf-8") as handle:
        handle.write(f"| {date.today().isoformat()} | {company} | {role} | {status} | {url or ''} |  |\n")
    console.print(f"[green]Updated tracker:[/green] {TRACKER_FILE}")


@app.command()
def ats(job_file: Path, resume_file: Path, limit: int = 30) -> None:
    """Review evidence-backed requirement communication without an ATS score."""
    job_text = read_file(job_file)
    if resume_file.suffix.lower() == ".pdf":
        from pypdf import PdfReader
        resume_text = "\n".join(page.extract_text() or "" for page in PdfReader(resume_file).pages)
    else:
        resume_text = read_file(resume_file)
    catalog = skill_catalog(json.loads(read_file(MASTER_RESUME_JSON)))
    analysis = analyze_job(job_text, catalog)
    table = Table(title="Evidence and resume communication — no numerical ATS score")
    table.add_column("Priority")
    table.add_column("Requirement")
    table.add_column("Assessment")
    for requirement in [r for r in analysis["requirements"] if r["weight"] > 0][:limit]:
        supported = [m for m in requirement["matches"] if m["status"] == "supported"]
        communicated = [m for m in supported if any(matches_term(resume_text, term) for e in catalog if e["skill"] == m["skill"] for term in e.get("terms", [e["skill"]]))]
        status = "Supported evidence is communicated" if communicated else "Supported evidence needs clearer wording" if supported else "Gap or clarification needed"
        if any(m["status"] != "supported" for m in requirement["matches"]):
            status += "; additional partial/unsupported elements need review"
        table.add_row(requirement["priority"], requirement["text"], status)
    console.print(table)
    console.print("Terminology presence is not proof of full proficiency. Review involvement levels and every required qualification.")


@app.command("export-pdf")
def export_pdf(markdown_file: Path, output: Path | None = None) -> None:
    """Export a markdown file to a simple ATS-friendly PDF."""
    output = output or markdown_file.with_suffix(".pdf")
    if is_resume_file(markdown_file):
        build_resume_pdf(markdown_file, output)
        console.print(f"[green]Exported PDF:[/green] {output}")
        return

    text = read_file(markdown_file)
    html_text = markdown_lib.markdown(text)
    soup = BeautifulSoup(html_text, "html.parser")
    styles = getSampleStyleSheet()
    is_cover_letter = "cover-letter" in markdown_file.stem
    if is_cover_letter:
        styles["BodyText"].leading = 15
    story = []
    for element in soup.find_all(["h1", "h2", "h3", "p", "li"]):
        for text_node in element.find_all(string=True):
            text_node.replace_with(" ".join(text_node.split()))
        for line_break in element.find_all("br"):
            line_break.replace_with("\n")
        content = element.get_text(" ", strip=False).strip()
        if not content:
            continue
        style_name = {"h1": "Title", "h2": "Heading2", "h3": "Heading3"}.get(element.name, "BodyText")
        if element.name == "li":
            content = f"- {content}"
        lines = content.splitlines()
        paragraph = "<br/>".join(line.strip().replace("&", "&amp;") for line in lines if line.strip())
        story.append(Paragraph(paragraph, styles[style_name]))
        story.append(Spacer(1, 10 if is_cover_letter else 8))
    doc = SimpleDocTemplate(str(output), pagesize=LETTER, title=markdown_file.stem)
    doc.build(story)
    console.print(f"[green]Exported PDF:[/green] {output}")


@app.command("parse-resume-json")
def parse_resume_json(
    source: Path = typer.Option(ROOT / "data" / "original_resume.pdf", help="Original resume PDF."),
    output: Path = typer.Option(MASTER_RESUME_JSON, help="Output master resume JSON."),
) -> None:
    """Parse the original resume into structured master JSON with preserved links."""
    run_script("parse_resume_to_json.py", "--source", str(source), "--output", str(output))


@app.command("tailor-resume-json")
def tailor_resume_json(
    master: Path = typer.Option(MASTER_RESUME_JSON, help="Master resume JSON."),
    job: Path = typer.Option(JOB_DESCRIPTION_TXT, help="Job description text file."),
    output: Path = typer.Option(TAILORED_RESUME_JSON, help="Output tailored resume JSON."),
    headline: str | None = typer.Option(None, help="Reviewed job-target headline."),
    summary: str | None = typer.Option(None, help="Reviewed job-target summary supported by verified facts."),
    max_projects: int = typer.Option(3, min=3, help="Number of distinct relevant projects to select (minimum 3)."),
) -> None:
    """Create tailored resume JSON without changing fixed identity/contact URLs."""
    args = ["--master", str(master), "--job", str(job), "--output", str(output), "--max-projects", str(max_projects)]
    if headline:
        args.extend(["--headline", headline])
    if summary:
        args.extend(["--summary", summary])
    run_script("tailor_resume.py", *args)


@app.command("validate-resume-json")
def validate_resume_json(
    master: Path = typer.Option(MASTER_RESUME_JSON, help="Master resume JSON."),
    tailored: Path = typer.Option(TAILORED_RESUME_JSON, help="Tailored resume JSON."),
    html: Path | None = typer.Option(None, help="Rendered HTML file."),
    pdf: Path | None = typer.Option(None, help="Rendered PDF file."),
) -> None:
    """Validate required fields, URLs, bullets, anchors, and generated outputs."""
    args = ["--master", str(master), "--tailored", str(tailored)]
    if html:
        args.extend(["--html", str(html)])
    if pdf:
        args.extend(["--pdf", str(pdf)])
    run_script("validate_resume.py", *args)


@app.command("render-resume-pdf")
def render_resume_pdf(
    master: Path = typer.Option(MASTER_RESUME_JSON, help="Master resume JSON."),
    tailored: Path = typer.Option(TAILORED_RESUME_JSON, help="Tailored resume JSON."),
    html: Path = typer.Option(OUTPUT_RESUME_HTML, help="Output HTML file."),
    pdf: Path = typer.Option(OUTPUT_RESUME_PDF, help="Output PDF file."),
    report: Path = typer.Option(OUTPUT_HYPERLINK_REPORT, help="Output hyperlink report."),
) -> None:
    """Render tailored JSON through HTML/CSS to a clickable-link PDF via Playwright."""
    run_script("render_pdf.py", "--master", str(master), "--tailored", str(tailored), "--html", str(html), "--pdf", str(pdf), "--report", str(report))


@app.command("resume-pipeline")
def resume_pipeline(
    source: Path = typer.Option(ROOT / "data" / "original_resume.pdf", help="Original resume PDF."),
    job: Path = typer.Option(JOB_DESCRIPTION_TXT, help="Job description text file."),
) -> None:
    """Run original resume PDF -> master JSON -> tailored JSON -> HTML -> PDF."""
    run_script("parse_resume_to_json.py", "--source", str(source), "--output", str(MASTER_RESUME_JSON))
    run_script("tailor_resume.py", "--master", str(MASTER_RESUME_JSON), "--job", str(job), "--output", str(TAILORED_RESUME_JSON))
    run_script("render_pdf.py", "--master", str(MASTER_RESUME_JSON), "--tailored", str(TAILORED_RESUME_JSON), "--html", str(OUTPUT_RESUME_HTML), "--pdf", str(OUTPUT_RESUME_PDF), "--report", str(OUTPUT_HYPERLINK_REPORT))


if __name__ == "__main__":
    try:
        app()
    except requests.HTTPError as exc:
        console.print(f"[red]Web request failed:[/red] {exc}")
        sys.exit(1)
