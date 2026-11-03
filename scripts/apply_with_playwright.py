from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from application_helpers import (
    DEFAULT_JOB_LINKS,
    DEFAULT_JOB_TRACKER,
    DEFAULT_PROFILE,
    DEFAULT_RESUME,
    ROOT,
    SAFE_FIELD_MAP,
    append_tracker,
    application_log_row,
    ensure_profile,
    is_blocked_label,
    load_profile,
    profile_value,
    resolve_path,
    safe_url,
    select_job,
)

SITE_HANDLERS = []
APPLICATIONS_DIR = ROOT / "Applications"
MASTER_RESUME_PATH = ROOT / "data" / "master_resume.json"


def run_site_handlers(page, job: dict, profile: dict, resume_path: Path) -> list[str]:
    """Run optional site-specific handlers added later.

    Handlers should accept (page, job, profile, resume_path), return a list of
    notes, and must never submit the application.
    """
    notes: list[str] = []
    for handler in SITE_HANDLERS:
        notes.extend(handler(page, job, profile, resume_path) or [])
    return notes


def field_label(locator) -> str:
    try:
        return locator.evaluate(
            """el => {
                const bits = [];
                if (el.labels) for (const label of el.labels) bits.push(label.innerText || label.textContent || '');
                bits.push(el.getAttribute('aria-label') || '');
                bits.push(el.getAttribute('placeholder') || '');
                bits.push(el.getAttribute('name') || '');
                bits.push(el.getAttribute('id') || '');
                return bits.filter(Boolean).join(' ');
            }""",
            timeout=700,
        )
    except Exception:
        return ""


def fill_single(locator, value: str) -> bool:
    try:
        if locator.count() == 0:
            return False
        target = locator.first
        tag_name = target.evaluate("el => el.tagName.toLowerCase()", timeout=700)
        input_type = (target.get_attribute("type", timeout=700) or "").lower()
        label = field_label(target)
        if is_blocked_label(label):
            return False
        if tag_name == "input" and input_type in {"file", "submit", "button", "checkbox", "radio", "password", "hidden"}:
            return False
        target.fill(value, timeout=1200)
        return True
    except Exception:
        return False


def fill_blank_single(locator, value: str) -> bool:
    try:
        if locator.count() == 0:
            return False
        target = locator.first
        tag_name = target.evaluate("el => el.tagName.toLowerCase()", timeout=700)
        input_type = (target.get_attribute("type", timeout=700) or "").lower()
        label = field_label(target)
        if is_blocked_label(label):
            return False
        if tag_name == "input" and input_type in {"file", "submit", "button", "checkbox", "radio", "password", "hidden"}:
            return False
        try:
            current = target.input_value(timeout=400)
        except Exception:
            current = ""
        if current.strip():
            return False
        target.fill(value, timeout=1200)
        return True
    except Exception:
        return False


def fill_safe_fields(page, profile: dict) -> list[str]:
    filled: list[str] = []
    for key, labels in SAFE_FIELD_MAP.items():
        value = profile_value(profile, key)
        if not value:
            continue
        for label in labels:
            if fill_single(page.get_by_label(label, exact=False), value):
                filled.append(key)
                break
            if fill_single(page.get_by_placeholder(label, exact=False), value):
                filled.append(key)
                break
            css = f"input[name*='{label.replace(' ', '')}' i], input[id*='{label.replace(' ', '')}' i]"
            if fill_single(page.locator(css), value):
                filled.append(key)
                break
    return sorted(set(filled))


def load_master_experience(path: Path = MASTER_RESUME_PATH) -> list[dict]:
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    return [item for item in data.get("professional_experience", []) if item.get("role") and item.get("organization")]


def experience_description(item: dict) -> str:
    bullets = [str(bullet).strip() for bullet in item.get("bullets", []) if str(bullet).strip()]
    return "\n".join(f"- {bullet}" for bullet in bullets[:4])


def field_matches(label: str, patterns: tuple[str, ...]) -> bool:
    lowered = re.sub(r"\s+", " ", label or "").strip().lower()
    return any(re.search(pattern, lowered) for pattern in patterns)


def fill_experience_locator_group(page, selector: str, patterns: tuple[str, ...], values: list[str], field_name: str) -> list[str]:
    filled: list[str] = []
    fields = page.locator(selector)
    value_index = 0
    for index in range(min(fields.count(), len(values) * 3)):
        field = fields.nth(index)
        label = field_label(field)
        if not label or is_blocked_label(label) or not field_matches(label, patterns):
            continue
        while value_index < len(values) and not values[value_index]:
            value_index += 1
        if value_index >= len(values):
            break
        if fill_blank_single(field, values[value_index]):
            filled.append(f"{field_name}:{value_index + 1}")
            value_index += 1
    return filled


def fill_experience_fields(page, experience: list[dict]) -> list[str]:
    if not experience:
        return []
    try:
        body = page.locator("body").inner_text(timeout=1200).lower()
    except Exception:
        body = ""
    if not any(term in body for term in ["work experience", "employment history", "professional experience", "experience", "employer"]):
        return []

    roles = [item.get("role", "") for item in experience]
    organizations = [item.get("organization", "") for item in experience]
    locations = [item.get("location", "") for item in experience]
    starts = [item.get("start", "") for item in experience]
    ends = [item.get("end", "") for item in experience]
    descriptions = [experience_description(item) for item in experience]

    filled: list[str] = []
    text_selector = "input:not([type='file']):not([type='hidden']):not([type='checkbox']):not([type='radio']), textarea"
    filled.extend(fill_experience_locator_group(page, text_selector, (r"\bjob title\b", r"\bposition title\b", r"\bposition\b"), roles, "experience_title"))
    filled.extend(fill_experience_locator_group(page, text_selector, (r"\bemployer\b", r"\bcompany\b", r"\borganization\b"), organizations, "experience_employer"))
    filled.extend(fill_experience_locator_group(page, text_selector, (r"\blocation\b", r"\bcity\b"), locations, "experience_location"))
    filled.extend(fill_experience_locator_group(page, text_selector, (r"\bstart date\b", r"\bfrom\b", r"\bbegin\b"), starts, "experience_start"))
    filled.extend(fill_experience_locator_group(page, text_selector, (r"\bend date\b", r"\bto\b"), ends, "experience_end"))
    filled.extend(
        fill_experience_locator_group(
            page,
            "textarea",
            (r"\bdescription\b", r"\bresponsibilities\b", r"\bduties\b", r"\bsummary\b"),
            descriptions,
            "experience_description",
        )
    )
    return filled


def upload_resume(page, resume_path: Path) -> list[str]:
    uploaded: list[str] = []
    file_inputs = page.locator("input[type='file']")
    count = file_inputs.count()
    for index in range(count):
        target = file_inputs.nth(index)
        label = field_label(target)
        lowered = label.lower()
        accept = (target.get_attribute("accept", timeout=700) or "").lower()
        looks_like_resume = any(term in lowered for term in ["resume", "cv", "curriculum"]) or ".pdf" in accept
        if not looks_like_resume:
            continue
        try:
            target.set_input_files(str(resume_path), timeout=3000)
            uploaded.append(label or f"file input {index + 1}")
        except Exception:
            continue
    return uploaded


def detect_manual_review_items(page) -> list[str]:
    items: list[str] = []
    fields = page.locator("input, textarea, select")
    for index in range(min(fields.count(), 80)):
        field = fields.nth(index)
        label = field_label(field)
        if not label or is_blocked_label(label):
            continue
        try:
            value = field.input_value(timeout=300)
        except Exception:
            value = ""
        if not value.strip():
            items.append(label[:120])
    return sorted(set(items))[:20]


def detect_security_or_login(page) -> list[str]:
    terms = ["captcha", "verify you are human", "sign in", "log in", "password", "multi-factor", "authentication"]
    try:
        body = page.locator("body").inner_text(timeout=1200).lower()
    except Exception:
        return []
    return [term for term in terms if term in body]


def wait_for_page(page) -> None:
    try:
        page.wait_for_load_state("domcontentloaded", timeout=10000)
    except Exception:
        pass


def navigate_back_to_job(page, job_url: str) -> None:
    if job_url not in page.url:
        print(f"Returning to application page: {job_url}")
        page.goto(job_url, wait_until="domcontentloaded", timeout=60000)
    wait_for_page(page)


def pause_for_manual_login_if_needed(page, job_url: str) -> list[str]:
    security_items = detect_security_or_login(page)
    login_terms = {"sign in", "log in", "password", "multi-factor", "authentication"}
    if not any(item in login_terms for item in security_items):
        return security_items

    print("\nLOGIN PAUSE: This site appears to require manual login or authentication.")
    print("Log in manually in the visible browser. The assistant will not enter passwords or bypass security checks.")
    input("After you finish logging in, press Enter here to continue the application helper workflow. ")
    navigate_back_to_job(page, job_url)
    return detect_security_or_login(page)


def pause_for_application_ready(page, job_url: str) -> None:
    """Give the user a clear mid-flow checkpoint before form automation starts."""
    print("\nAPPLICATION READY PAUSE:")
    print("If the browser is asking you to log in, click Apply, choose an account, or continue to the application form, do that manually now.")
    print("Do not submit the application. The assistant will continue with field detection after this pause.")
    input("Press Enter here only when the application form is open and ready for the helper to continue. ")
    wait_for_page(page)
    if job_url not in page.url and not has_application_form_signals(page):
        navigate_back_to_job(page, job_url)


def click_application_start(page) -> list[str]:
    """Click a safe application-start control, never a submit control."""
    names = [
        r"^apply$",
        r"^apply manually$",
        r"^start application$",
        r"^continue application$",
    ]
    clicked: list[str] = []
    for pattern in names:
        for role in ["button", "link"]:
            try:
                locator = page.get_by_role(role, name=re.compile(pattern, re.I)).first
                if locator.count() == 0 or not locator.is_visible(timeout=1000):
                    continue
                label = field_label(locator) or locator.inner_text(timeout=1000)
                if "submit" in label.lower():
                    continue
                locator.click(timeout=3000)
                wait_for_page(page)
                clicked.append(label.strip() or pattern)
                return clicked
            except Exception:
                continue
    return clicked


def has_application_form_signals(page) -> bool:
    try:
        fields = page.locator("input, textarea, select").count()
        uploads = page.locator("input[type='file']").count()
        return fields > 3 or uploads > 0
    except Exception:
        return False


def page_title(page) -> str:
    try:
        return page.title()
    except Exception:
        return ""


def slugify(value: str) -> str:
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", value.lower())).strip("-")


def application_answers_path(job: dict) -> Path | None:
    company_slug = slugify(job.get("company", ""))
    role_slug = slugify(job.get("job_title", ""))
    candidates = [
        APPLICATIONS_DIR / f"{company_slug}-{role_slug}" / "application-answers.md",
        APPLICATIONS_DIR / role_slug / "application-answers.md",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate

    role_parts = [part for part in role_slug.split("-") if part]
    company_parts = [part for part in company_slug.split("-") if part]
    for directory in APPLICATIONS_DIR.iterdir() if APPLICATIONS_DIR.exists() else []:
        if not directory.is_dir():
            continue
        name = directory.name.lower()
        role_match = role_parts and all(part in name for part in role_parts)
        company_match = not company_parts or any(part in name for part in company_parts)
        candidate = directory / "application-answers.md"
        if role_match and company_match and candidate.exists():
            return candidate
    return None


def load_answer_bank(job: dict) -> list[tuple[str, str]]:
    path = application_answers_path(job)
    if not path:
        return []
    text = path.read_text(encoding="utf-8")
    sections = re.split(r"(?m)^##\s+", text)
    answers: list[tuple[str, str]] = []
    for section in sections[1:]:
        title, _, body = section.partition("\n")
        body = body.strip()
        if title.strip() and body:
            answers.append((title.strip(), body))
    return answers


def answer_score(question: str, title: str) -> int:
    question_words = set(re.findall(r"[a-z]{4,}", question.lower()))
    title_words = set(re.findall(r"[a-z]{4,}", title.lower()))
    score = len(question_words & title_words)
    synonyms = [
        (("interest", "interested", "why"), ("interested", "role", "company")),
        (("experience", "background", "qualified"), ("experience", "relevant")),
        (("stress", "stressful", "pressure", "volume"), ("high-volume", "stressful")),
        (("strength", "effective"), ("strength", "effective")),
        (("priority", "priorities", "change", "changing"), ("changing", "priorities")),
    ]
    for question_terms, title_terms in synonyms:
        if any(term in question.lower() for term in question_terms) and any(term in title.lower() for term in title_terms):
            score += 3
    return score


def suggest_answer(question: str, answer_bank: list[tuple[str, str]]) -> str | None:
    if not answer_bank or is_blocked_label(question):
        return None
    ranked = sorted(((answer_score(question, title), title, answer) for title, answer in answer_bank), reverse=True)
    if not ranked or ranked[0][0] <= 0:
        return None
    return ranked[0][2]


def detect_custom_text_questions(page, answer_bank: list[tuple[str, str]]) -> list[dict]:
    suggestions: list[dict] = []
    textareas = page.locator("textarea")
    for index in range(min(textareas.count(), 20)):
        field = textareas.nth(index)
        label = field_label(field)
        if not label or is_blocked_label(label):
            continue
        try:
            value = field.input_value(timeout=300)
        except Exception:
            value = ""
        if value.strip():
            continue
        answer = suggest_answer(label, answer_bank)
        suggestions.append({"index": index, "question": label[:300], "answer": answer})
    return suggestions


def approve_and_fill_custom_answers(page, suggestions: list[dict]) -> list[str]:
    if not suggestions:
        return []

    print("\nCustom text questions detected. Suggested answers are drafts only:")
    for number, item in enumerate(suggestions, start=1):
        print(f"\n[{number}] {item['question']}")
        print(item["answer"] or "(No matching saved answer found. Review manually.)")

    approval = input("\nType YES to fill suggested answers with matches. Press Enter to leave them blank for manual review. ").strip()
    if approval != "YES":
        return []

    filled: list[str] = []
    textareas = page.locator("textarea")
    for item in suggestions:
        answer = item.get("answer")
        if not answer:
            continue
        try:
            textareas.nth(item["index"]).fill(answer, timeout=2000)
            filled.append(item["question"][:120])
        except Exception:
            continue
    return filled


def run_helper_pass(page, job: dict, profile: dict, resume_path: Path) -> dict:
    handler_notes = run_site_handlers(page, job, profile, resume_path)
    filled = fill_safe_fields(page, profile)
    filled_experience = fill_experience_fields(page, load_master_experience())
    uploads = upload_resume(page, resume_path)
    review_items = detect_manual_review_items(page)
    security_items = detect_security_or_login(page)
    answer_bank = load_answer_bank(job)
    answer_suggestions = detect_custom_text_questions(page, answer_bank)
    filled_answers = approve_and_fill_custom_answers(page, answer_suggestions)
    if filled_answers:
        review_items = detect_manual_review_items(page)

    print("\nFilled safe fields:", ", ".join(filled) if filled else "none")
    print("Filled experience fields:", ", ".join(filled_experience) if filled_experience else "none")
    print("Uploaded resume fields:", ", ".join(uploads) if uploads else "none found")
    print("Filled approved custom answers:", ", ".join(filled_answers) if filled_answers else "none")
    if handler_notes:
        print("Site handler notes:", " | ".join(handler_notes))
    if security_items:
        print("\nSecurity/login checks detected. The assistant will not bypass these:")
        for item in security_items:
            print(f"- {item}")
    if review_items:
        print("\nManual review fields/questions detected:")
        for item in review_items:
            print(f"- {item}")

    return {
        "handler_notes": handler_notes,
        "filled": filled,
        "filled_experience": filled_experience,
        "uploads": uploads,
        "review_items": review_items,
        "security_items": security_items,
        "answer_suggestions": answer_suggestions,
        "filled_answers": filled_answers,
    }


def run_application(job: dict, profile: dict, resume_path: Path, tracker_path: Path) -> None:
    from playwright.sync_api import sync_playwright

    job_url = job.get("job_url", "").strip()
    if not safe_url(job_url):
        raise ValueError(f"Invalid job URL: {job_url}")
    if not resume_path.exists():
        raise FileNotFoundError(f"Resume PDF not found: {resume_path}")

    playwright = sync_playwright().start()
    browser = playwright.chromium.launch(headless=False, slow_mo=80)
    title = ""
    handler_notes: list[str] = []
    filled: list[str] = []
    uploads: list[str] = []
    review_items: list[str] = []
    security_items: list[str] = []
    clicked_start: list[str] = []
    answer_suggestions: list[dict] = []
    filled_answers: list[str] = []
    filled_experience_all: list[str] = []

    page = browser.new_page()
    print(f"Opening application page: {job_url}")
    page.goto(job_url, wait_until="domcontentloaded", timeout=60000)

    security_items = pause_for_manual_login_if_needed(page, job_url)
    clicked_start = click_application_start(page)
    pause_for_application_ready(page, job_url)
    security_items = detect_security_or_login(page)
    if any(item in {"sign in", "log in", "password", "multi-factor", "authentication"} for item in security_items):
        print("\nThe page still appears to require login or authentication.")
        input("Finish that step manually, then press Enter to continue. ")
        navigate_back_to_job(page, job_url)

    if clicked_start:
        print("Application start controls clicked:", ", ".join(clicked_start))

    pass_count = 0
    while True:
        pass_count += 1
        print(f"\nAPPLICATION HELPER PASS {pass_count}")
        results = run_helper_pass(page, job, profile, resume_path)
        handler_notes.extend(results["handler_notes"])
        filled.extend(results["filled"])
        filled_experience_all.extend(results["filled_experience"])
        uploads.extend(results["uploads"])
        review_items = results["review_items"]
        security_items = results["security_items"]
        answer_suggestions.extend(results["answer_suggestions"])
        filled_answers.extend(results["filled_answers"])

        print("\nSAFETY PAUSE: This assistant never clicks Submit.")
        print("Review the current application page manually. If Workday reveals another page or more fields, complete what needs your judgment first.")
        next_step = input("Press Enter to run the helper again on the current page. Type close only when you are ready to close the browser. ").strip().lower()
        if next_step == "close":
            break
        wait_for_page(page)

    input("Application helper is paused. Review the application manually. Press Enter only when you are ready to close the browser. ")

    title = page_title(page)
    browser.close()
    playwright.stop()

    notes = []
    if filled:
        notes.append(f"filled={';'.join(filled)}")
    if filled_experience_all:
        notes.append(f"experience_fields_filled={';'.join(filled_experience_all)}")
    if uploads:
        notes.append("resume_uploaded=true")
    else:
        notes.append("resume_uploaded=false")
    if review_items:
        notes.append("manual_review_required=true")
    if answer_suggestions:
        notes.append(f"custom_questions_detected={len(answer_suggestions)}")
    if filled_answers:
        notes.append(f"approved_answers_filled={len(filled_answers)}")
    if security_items:
        notes.append("security_or_login_detected=true")
    if clicked_start:
        notes.append("application_start_clicked=true")
    if handler_notes:
        notes.append("site_handler_notes=" + ";".join(handler_notes))
    if title:
        notes.append(f"page_title={title}")

    append_tracker(
        application_log_row(
            {
                **job,
                "job_title": job.get("job_title") or title,
            },
            resume_path,
            "reviewed_not_submitted_by_assistant",
            " | ".join(notes),
        ),
        tracker_path,
    )
    print(f"Logged application review to {tracker_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Open and semi-fill a job application in a visible Playwright browser.")
    parser.add_argument("--url", help="Job application URL. If omitted, --index is read from data/job_links.csv.")
    parser.add_argument("--index", type=int, default=1, help="1-based row index in data/job_links.csv when --url is omitted.")
    parser.add_argument("--profile", type=Path, default=DEFAULT_PROFILE)
    parser.add_argument("--job-links", type=Path, default=DEFAULT_JOB_LINKS)
    parser.add_argument("--tracker", type=Path, default=DEFAULT_JOB_TRACKER)
    parser.add_argument("--resume", type=Path, help="Resume PDF path. Overrides profile/job_links resume path.")
    args = parser.parse_args()

    if args.profile.exists():
        profile = load_profile(args.profile)
    else:
        profile = ensure_profile(args.profile)

    job = select_job(args.url, args.index, args.job_links)
    resume_value = args.resume or job.get("resume_path") or profile.get("resume_path") or DEFAULT_RESUME
    resume_path = resolve_path(resume_value)
    run_application(job, profile, resume_path, args.tracker)


if __name__ == "__main__":
    main()
