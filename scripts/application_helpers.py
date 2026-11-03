from __future__ import annotations

import csv
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DEFAULT_PROFILE = DATA_DIR / "applicant_profile.json"
DEFAULT_JOB_LINKS = DATA_DIR / "job_links.csv"
DEFAULT_JOB_TRACKER = DATA_DIR / "job_tracker.csv"
DEFAULT_RESUME = ROOT / "output" / "tailored_resume.pdf"

SAFE_PROFILE_FIELDS = {
    "first_name",
    "last_name",
    "email",
    "location",
    "linkedin_url",
    "portfolio_url",
    "tableau_url",
    "resume_path",
}

BLOCKED_FIELD_TERMS = {
    "password",
    "passcode",
    "ssn",
    "social security",
    "date of birth",
    "birth date",
    "birthdate",
    "dob",
    "street address",
    "address line",
    "apt",
    "apartment",
    "zip",
    "postal",
    "demographic",
    "gender",
    "race",
    "ethnicity",
    "disability",
    "veteran",
    "sponsorship",
    "authorization",
    "legally authorized",
    "attestation",
    "signature",
    "captcha",
}

SAFE_FIELD_MAP = {
    "first_name": ("first name", "given name"),
    "last_name": ("last name", "family name", "surname"),
    "email": ("email", "email address"),
    "location": ("location", "city"),
    "linkedin_url": ("linkedin", "linkedin profile", "linkedin url"),
    "portfolio_url": ("portfolio", "website", "github", "personal website"),
    "tableau_url": ("tableau", "tableau profile"),
}


def resolve_path(path_value: str | Path) -> Path:
    path = Path(path_value)
    if not path.is_absolute():
        path = ROOT / path
    return path.resolve()


def safe_url(value: str) -> bool:
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def ensure_profile(path: Path = DEFAULT_PROFILE) -> dict:
    """Create a minimal safe applicant profile if none exists."""
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        profile = {
            "first_name": "Kanasia",
            "last_name": "Moore",
            "email": "moorek526@gmail.com",
            "location": "New York, NY",
            "linkedin_url": "http://www.linkedin.com/in/kanasia-moore",
            "portfolio_url": "https://github.com/Kanasia-Moore",
            "tableau_url": "https://public.tableau.com/app/profile/kanasia.moore/vizzes",
            "resume_path": "output/tailored_resume.pdf",
        }
        path.write_text(json.dumps(profile, indent=2), encoding="utf-8")
    return load_profile(path)


def load_profile(path: Path = DEFAULT_PROFILE) -> dict:
    profile = json.loads(path.read_text(encoding="utf-8"))
    unknown = sorted(set(profile) - SAFE_PROFILE_FIELDS)
    if unknown:
        raise ValueError(f"Unsafe applicant_profile.json field(s): {', '.join(unknown)}")
    if "phone" in json.dumps(profile).lower():
        raise ValueError("applicant_profile.json must not include a phone field or phone value.")
    return profile


def ensure_csv(path: Path, headers: list[str]) -> None:
    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        csv.DictWriter(handle, fieldnames=headers).writeheader()


def load_job_links(path: Path = DEFAULT_JOB_LINKS) -> list[dict]:
    ensure_csv(path, ["company", "job_title", "job_url", "resume_path", "notes"])
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def select_job(job_url: str | None, index: int, links_path: Path = DEFAULT_JOB_LINKS) -> dict:
    if job_url:
        return {"company": "", "job_title": "", "job_url": job_url, "resume_path": "", "notes": ""}

    links = [row for row in load_job_links(links_path) if row.get("job_url")]
    if not links:
        raise ValueError(f"No job URL provided and no links found in {links_path}")
    if index < 1 or index > len(links):
        raise ValueError(f"--index must be between 1 and {len(links)}")
    return links[index - 1]


def tracker_headers() -> list[str]:
    return ["date", "company", "job_title", "job_url", "resume_path", "status", "notes"]


def append_tracker(row: dict, tracker_path: Path = DEFAULT_JOB_TRACKER) -> None:
    ensure_csv(tracker_path, tracker_headers())
    with tracker_path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=tracker_headers())
        writer.writerow({key: row.get(key, "") for key in tracker_headers()})


def normalize_label(value: str | None) -> str:
    return re.sub(r"\s+", " ", value or "").strip().lower()


def is_blocked_label(label: str) -> bool:
    lowered = normalize_label(label)
    return any(term in lowered for term in BLOCKED_FIELD_TERMS)


def profile_value(profile: dict, key: str) -> str | None:
    value = profile.get(key)
    return str(value).strip() if value else None


def application_log_row(job: dict, resume_path: Path, status: str, notes: str) -> dict:
    return {
        "date": date.today().isoformat(),
        "company": job.get("company", ""),
        "job_title": job.get("job_title", ""),
        "job_url": job.get("job_url", ""),
        "resume_path": str(resume_path.relative_to(ROOT)) if resume_path.is_relative_to(ROOT) else str(resume_path),
        "status": status,
        "notes": notes,
    }
