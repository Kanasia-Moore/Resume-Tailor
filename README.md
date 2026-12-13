# AI Job Search and Resume Tailoring Workspace

This folder is your workspace for building a job-search assistant with Codex.

The assistant can help you:

- Build a profile of your background and experience.
- Save job postings you want to apply to.
- Pull out important job keywords.
- Draft tailored resumes and cover letters.
- Create company and interview prep notes.
- Review job requirements against verified evidence and resume wording.
- Export application resumes from HTML/CSS to PDFs with clickable hyperlinks.

## Folder Map

- `codex.md`: instructions Codex should follow in this workspace.
- `data/original_resume.pdf`: historical resume used for factual reference and hyperlink extraction.
- `data/master_resume.json`: structured resume source generated from the original resume and verified facts.
- `data/tailored_resume.json`: job-specific resume data generated from the master JSON.
- `data/applicant_profile.json`: safe browser-assist profile fields only; no phone number, passwords, or sensitive identity fields.
- `data/job_links.csv`: optional application links for the Playwright assistant.
- `data/job_tracker.csv`: application assistant activity log.
- `data/master_resume.yaml`: synchronized verified facts used to regenerate master JSON.
- `profile/profile.md`: career background, strengths, interests, and demonstrated versus developing capabilities.
- `profile/experience-library.md`: consolidated job evidence, detailed responsibilities, examples, and authority limits; replaces separate employer reference files.
- `profile/voice-and-answer-style.md`: examples and rules for keeping applications sounding like you.
- `profile/projects/`: project evidence that can become resume bullets, cover-letter examples, application answers, and interview stories.
- `config/ats-tailoring-rules.md`: ATS-safe formatting and tailoring rules.
- `config/job-searches.md`: saved searches for analyst roles you want.
- `jobs/`: saved job descriptions.
- `templates/`: resume and cover-letter templates.
- `templates/resume.html`: HTML resume template for final resumes.
- `templates/resume.css`: CSS for the approved royal purple two-column resume.
- `Applications/`: one folder per job application. Top-level files are for you; `_agent/` files are background work for Codex.
- `application-tracker.md`: lightweight tracker for jobs you find and apply to.
- `src/job_agent.py`: helper script for repeatable tasks.
- `skills/job-application-agent/SKILL.md`: portable skill instructions for this workflow.

## Portable GitHub snapshot audit

The repository is for the core agent and reusable personal sources. Keep it private because the profile and master resume contain personal information. Historical applications and generated materials stay on each computer; they do not belong in the clean GitHub snapshot.

| Include in the clean snapshot | Purpose |
|---|---|
| `src/`, `scripts/`, `requirements.txt` | CLI, tailoring, parsing, validation, browser assistance, and PDF generation |
| `templates/` | Existing HTML/CSS, Markdown templates, section order, and visual rules |
| `codex.md`, `skills/`, `config/` except private applicant info | Codex workflow, ATS rules, saved search configuration, and safe form-fill example |
| `data/master_resume.json`, `data/master_resume.yaml` | Verified resume facts and the complete dynamically selected project library |
| `data/original_resume.pdf` | Original user-supplied parsing input and hyperlink reference; this is not a generated application resume |
| `data/applicant_profile.json` | Approved identity/link fields for browser assistance; no credentials |
| `profile/`, `profile/projects/` | Reusable career facts, voice, experience evidence, and analytical project evidence |
| `.gitignore`, this README, `data/README.md` | Exclusion rules, audit, and setup instructions |
| `Applications/.gitkeep`, `jobs/.gitkeep` | Preserve required empty working directories |

The source files are organized by purpose rather than a fixed file count. `Applications/` and `jobs/` contain only their placeholders in the portable copy. `output/` and runtime tracker files are created by existing commands when needed, so they need no placeholder.

| Keep local; exclude from the snapshot | Examples |
|---|---|
| All previous applications | Everything under `Applications/` except `.gitkeep`: PDFs, cover letters, application answers, research, drafts, HTML, tailored JSON, and reports |
| Saved job postings and search results | Everything under `jobs/` except `.gitkeep`; root `_agent/` artifacts |
| Generated output and previews | `output/`, `pdf_checks/`, generated resumes and cover letters |
| Current job inputs and logs | `data/tailored_resume.json`, `data/job_description.txt`, `data/job_links.csv`, `data/job_tracker.csv`, `application-tracker.md` |
| Machine-specific or sensitive files | `.venv/`, Python caches, `.env*` except an example, `config/applicant-info.md`, private keys, credentials, and browser session files |

This folder is the clean snapshot, copied from the separate original working archive without its `.git` directory or application history. Only the 36 reviewed core files belong here. The original archive still contains its local application history and commits; never merge or push that old history into this clean repository.

### Clean snapshot preparation and publication

Preparation of this separate repository and one initial root commit was approved. Publication remains unapproved: no push has been performed. The original working folder and its Git history are preserved separately.

1. Keep this original working folder and its Git history as the local archive. Make an additional local backup before any later history or publication work.
2. After approval, copy only the reviewed core file selection above into a separate folder. Do not copy `.git`, previous applications, job postings, generated materials, credentials, or logs.
3. Only after approval, initialize Git in that separate folder and create one new root commit. Confirm the root commit has no parents, inspect every tracked path, and verify no old application files or historical commits are reachable. Check for credentials before publication.
4. Recheck `origin` on the existing private `Kanasia-Moore/Resume-Tailor` repository. The read-only audit found no advertised branches or tags. If it is still empty, request publication approval and push only the clean `main` branch from the separate folder. Do not push from the original archive or use `--all` or `--mirror`.
5. If the remote has any commits by then, stop and review its branches/tags. Replacing remote history would require separate explicit approval; do not force-push or merge in the old local history.
6. Clone the resulting clean repository on other computers. Never push the original archive's history into it later. The clean snapshot preserves the agent, not synchronization of application history; transfer any desired local-only history separately.

References: [Git ignore behavior](https://git-scm.com/docs/gitignore), [Git push behavior](https://git-scm.com/docs/git-push), and [GitHub history-cleanup considerations](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository).

### Windows portability verification

The audited core-only copy contains 36 files and starts without historical applications, job postings, generated output, trackers, or Git metadata. On this Windows computer, from a separate path containing spaces, the existing Python environment passed CLI loading, YAML validation, tailoring, full PDF/YAML regeneration, HTML/PDF rendering, dynamic project swaps, offline package creation, application preparation with research stubbed, and runtime tracker creation. The resulting two-page PDF retained all five rendered hyperlink targets. The installed environment also passed `pip check`.

Three small pre-existing blockers were corrected without changing the architecture: carry the approved header contact visibility through master regeneration; retain approved project URLs and the GitHub display label rather than overwriting them from older parser inputs; and define the existing `_agent` path used by application preparation. No historical application content or generated resume was changed.

This is a relocated Windows source-copy test using the existing installed Python/dependencies, not a test on a second physical computer or a fresh dependency installation. Live web search and real application forms were not validated. The original archive tracks 89 excluded historical/runtime files; all remain unchanged there. This clean copy contains only the 36 reviewed core files and must have exactly one root commit before publication, with no original archive commits or application files in its history.

### Setup on another Windows computer

Install Git for Windows, Python, and the Codex environment used for this workflow. The core copy is tested here with Python 3.14.6 on Windows; current installed dependencies require Python 3.10 or later. Package constraints in `requirements.txt` are minimum versions, not a lockfile.

After the clean snapshot has actually been published, use PowerShell:

```powershell
git clone -c core.autocrlf=input https://github.com/Kanasia-Moore/Resume-Tailor.git
Set-Location Resume-Tailor
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe src/job_agent.py --help
.\.venv\Scripts\python.exe src/job_agent.py validate-master
```

These commands call the virtual environment directly and do not require changing PowerShell's execution policy. Windows Git uses `core.autocrlf=input` to avoid converting line endings inside the original PDF. Browser binaries must be installed on each computer; `.venv/` and browser caches are not portable dependencies to copy.

Open the cloned folder in Codex and have it read `codex.md`. The portable styling and research instructions stand alone; references to past applications are optional local examples. The code resolves runtime paths from its own project location rather than the original user's desktop path.

For a new application, create a local job posting such as `jobs/company-role.md`. Then:

```powershell
.\.venv\Scripts\python.exe src/job_agent.py package "jobs/company-role.md" --no-research
.\.venv\Scripts\python.exe src/job_agent.py tailor-resume-json --job "jobs/company-role.md"
.\.venv\Scripts\python.exe src/job_agent.py render-resume-pdf
```

The tailored headline, summary, skills, and approved bullet wording are refined through the existing Codex workflow. The helper ranks/selects projects and orders skills; it is not a replacement for that job-specific review. `render-resume-pdf` recreates the ignored HTML, PDF, and hyperlink report in `output/`. Use `resume-pipeline --job "jobs/company-role.md"` only when you intend to regenerate the master from its original PDF/YAML inputs as well.

`data/job_description.txt` is intentionally absent from the snapshot: pass `--job` explicitly or create it locally. CSV job links and browser-assist logs are initialized by the existing helpers when used; the application tracker is created on the first `track` command. Create private form-fill information with `init-applicant-info` or copy it separately if needed. Credentials and browser sessions are configured separately on each computer and remain excluded.

Web search, live job retrieval, and actual application forms require network access and were not exercised by the offline portability checks. No applications are submitted automatically.

## Beginner Setup in VS Code

1. Open this folder in VS Code.
2. Open the terminal:
   - Top menu: `Terminal` > `New Terminal`
3. Check whether Python is installed:

```powershell
python --version
```

If Windows says Python was not found, install Python from:

```text
https://www.python.org/downloads/windows/
```

During installation, check the box that says `Add python.exe to PATH`. Then close and reopen VS Code.

4. Create a Python virtual environment:

```powershell
python -m venv .venv
```

5. Turn it on:

```powershell
.\.venv\Scripts\Activate.ps1
```

6. Install the helper packages:

```powershell
python -m pip install -r requirements.txt
```

7. Install the browser used for application assistance:

```powershell
python -m playwright install chromium
```

## First Things to Do

Start by filling out:

```text
profile/profile.md
```

You do not need to make it perfect. Rough notes are useful. Codex can ask follow-up questions and clean it up with you.

For projects, copy:

```text
profile/projects/project-evidence-template.md
```

into a new project file, then add links, context, tools, analysis, recommendations, and results.

## Useful Commands

Show help:

```powershell
python src/job_agent.py --help
```

Search the public web for jobs:

```powershell
python src/job_agent.py search "entry level data analyst remote"
```

Search using your saved analyst search plan:

```powershell
python src/job_agent.py search-plan
```

Save a job from a URL:

```powershell
python src/job_agent.py add-job --url "https://example.com/job-posting" --company "Company Name" --role "Role Title"
```

Save a job from pasted text:

```powershell
python src/job_agent.py add-job --file "path\to\job-description.txt" --company "Company Name" --role "Role Title"
```

Analyze a saved job:

```powershell
python src/job_agent.py analyze "jobs/company-name-role-title.md"
```

Create the structured master resume JSON from the original resume:

```powershell
python src/job_agent.py parse-resume-json
```

Create a tailored resume JSON from the master JSON and `data/job_description.txt`:

```powershell
python src/job_agent.py tailor-resume-json
```

Render the tailored JSON through HTML/CSS to a clickable-link PDF:

```powershell
python src/job_agent.py render-resume-pdf
```

Run the full resume pipeline:

```powershell
python src/job_agent.py resume-pipeline
```

Validate the legacy structured master resume:

```powershell
python src/job_agent.py validate-master
```

Create first drafts:

```powershell
python src/job_agent.py draft "jobs/company-name-role-title.md"
```

Create a full application package:

```powershell
python src/job_agent.py package "jobs/company-name-role-title.md"
```

Prepare to apply:

```powershell
python src/job_agent.py apply-prep "jobs/company-name-role-title.md"
```

This adds one user-facing application prep file and stores agent-only planning files in `_agent`:

- `application-answers.md`
- `_agent/apply-checklist.md`
- `_agent/submission-log.md`

Create your private applicant info file:

```powershell
python src/job_agent.py init-applicant-info
```

Then fill in `config/applicant-info.md`. This file is ignored by Git so private contact details do not get versioned.

Open a browser-assisted application:

```powershell
python src/job_agent.py apply-browser "jobs/company-name-role-title.md"
```

Open the browser and fill basic fields from your private applicant info:

```powershell
python src/job_agent.py apply-browser "jobs/company-name-role-title.md" --fill-basic
```

The browser assistant never clicks submit. Review every field yourself before submitting.

Each application folder should stay clean. The only top-level user-facing files should be:

- `research-brief.md`
- `application-answers.md`
- `final-resume.pdf`
- `final-cover-letter.pdf`

Agent support files live in `_agent/` inside the application folder:

- `_agent/resume-draft.md`
- `_agent/cover-letter-draft.md`
- `_agent/ats-review.md`
- `_agent/company-web-research.md`
- `_agent/codex-task-prompt.md`
- `_agent/apply-checklist.md`
- `_agent/submission-log.md`
- `_agent/final-resume.md`
- `_agent/final-cover-letter.md`
- `_agent/final-resume.html`
- `_agent/tailored_resume.json`
- `_agent/hyperlink_report.json`

Research a company:

```powershell
python src/job_agent.py research-company "Company Name" --role "Operations Analyst"
```

Run an ATS-style review:

```powershell
python src/job_agent.py ats "jobs/company-name-role-title.md" "Applications/company-name-role-title/_agent/final-resume.md"
```

Legacy Markdown PDF export for non-resume documents:

```powershell
python src/job_agent.py export-pdf "Applications/company-name-role-title/_agent/final-cover-letter.md" --output "Applications/company-name-role-title/final-cover-letter.pdf"
```

New resume work should use `resume-pipeline`, which writes `output/tailored_resume.html` and `output/tailored_resume.pdf`.

Open the semi-automated Playwright application assistant with a direct URL:

```powershell
python scripts/apply_with_playwright.py --url "https://company.example/apply"
```

Or use a row from `data/job_links.csv`:

```powershell
python scripts/apply_with_playwright.py --index 1
```

Use a specific resume PDF when needed:

```powershell
python scripts/apply_with_playwright.py --index 1 --resume "Applications/company-role/final-resume.pdf"
```

Add a job to the tracker:

```powershell
python src/job_agent.py track "Company Name" "Operations Analyst" --status "Applied" --url "https://example.com/job"
```

## Recommended Workflow

0. Keep verified facts in `data/master_resume.json`; regenerate it with `parse-resume-json` when the source resume or verified facts change.
1. Run `python src/job_agent.py search-plan`.
2. Open the search-plan results path printed by the command.
3. Pick promising roles and save them with `add-job`.
4. Run `python src/job_agent.py package "jobs/company-role.md"`.
5. Ask Codex to turn the package drafts into polished resume and cover-letter versions.
6. Run an ATS-style review.
7. Run `python src/job_agent.py apply-prep "jobs/company-role.md"`.
8. Optional: run `python src/job_agent.py apply-browser "jobs/company-role.md"`.
9. Render the tailored resume JSON to HTML and PDF with `resume-pipeline`.
10. Add the job to `application-tracker.md`.

## How to Work With Codex

Example requests you can paste into Codex:

```text
Read codex.md and help me fill out profile/profile.md by asking me questions one section at a time.
```

```text
Analyze jobs/company-role.md, pull out the top keywords, and tell me what experience from profile/profile.md we should emphasize.
```

```text
Create a full application package for jobs/company-role.md: company research, tailored resume, cover letter, ATS review, and interview prep.
```

```text
Run an ATS-style review on my draft and suggest improvements.
```

## Important Notes

This workspace helps you prepare applications, but you should review every draft before submitting. The helper provides evidence and communication checks rather than a numerical ATS score.

Final resumes should use the JSON -> HTML/CSS -> Playwright PDF pipeline. Research briefs, ATS notes, and agent support files can stay as Markdown.

The browser assistant is designed for review-first applying. It can open the application page and optionally fill basic fields, but it will not submit applications for you.

The Playwright application assistant reads `data/applicant_profile.json`, fills only safe repeatable fields, uploads the selected resume PDF when it finds a resume/CV upload field, flags custom or sensitive questions for manual review, pauses before submission, and logs activity in `data/job_tracker.csv`. It does not store or request phone numbers, passwords, SSN, date of birth, street address, demographic responses, disability status, veteran status, legal attestations, or other fields requiring personal judgment.

The resume-as-code layer uses `data/master_resume.json` to reduce hallucinations. If a tool, degree, job, project, URL, or metric is not in the master resume, `profile/`, `profile/projects/`, or a direct user update, the agent should not claim it.

`data/master_resume.json` is a resume content library. Add new projects there without deleting older projects. The tailoring step ranks the project library for the target job, marks selected projects with `included: true`, and keeps unselected projects in `data/tailored_resume.json` with `included: false`.

### Preview and export the standard resume

From the repository root with the project's Python environment active, generate the standalone HTML preview:

```powershell
python scripts/render_resume_preview.py --preview-only
Start-Process output/resume_preview.html
```

The regular `resume-pipeline` and `render-resume-pdf` commands use this design for tailored resumes. The renderer keeps the original bullets in JSON and uses a compact selection and short project descriptions in the PDF. Set `display_description` on an included project to supply reviewed, job-specific display copy.

For the original single-column ATS layout, run `python src/job_agent.py render-resume-pdf --ats`. It uses the same tailored JSON and contact preferences. Supply different `--html` and `--pdf` destinations to keep both exports.

Run `python scripts/render_resume_preview.py` to generate both the preview and `output/resume_preview.pdf`. Pass `--html` or `--pdf` to choose different destinations.

Edit `templates/resume.html` and `templates/resume.css` for layout and style. Edit `data/resume_preview.json` for the summary, projects, strengths, and experience selection. Experience bullet numbers start at zero and refer to the corresponding role's bullets in `data/master_resume.json`. Review those selections after reordering source bullets.

Choose and reorder the strength IDs in the selection file, or pass three or more distinct IDs as repeated `--strength` options. Find the available IDs, descriptions, matching terms, and evidence references in `data/resume_strengths.json`. Use three strengths for the one-page layout and check the PDF if you add more.

```powershell
python scripts/render_resume_preview.py --strength data-interpretation --strength resource-allocation --strength quality-assurance
```

To rank strengths automatically, pass a saved job posting instead. This uses the same requirement weighting as resume tailoring. The configured selection supplies the number of strengths and the fallback order when relevance scores tie. In the preview command, job-based ranking applies only to Strengths. In the full tailoring workflow, the ordered selection is written to `strength_ids` in tailored JSON and can be reviewed or reordered before export.

```powershell
python scripts/render_resume_preview.py --job-description data/job_description.txt
```

Hyperlinks are protected data. The tailoring step must copy actual URL values from `data/master_resume.json`; it may adjust display labels or surrounding wording only when appropriate. Before PDF export, the renderer writes `output/hyperlink_report.json` listing master links, tailored links, rendered HTML links, intentionally excluded links, and missing or changed links that must be fixed before export.

## Current resume reference and layout

- Use `data/master_resume.json` and the synchronized YAML and supporting evidence for verified content. Use the approved royal purple two-column template for new resumes. Read the main column first (header, summary, experience), then the sidebar (education, technical skills, featured projects, strengths). Select at least three distinct relevant projects and three evidence-backed strengths by default. Retain the complete project library in tailored JSON. Use one confident job-target headline and preserve approved contact visibility.

## Contextual skill matching

The YAML/JSON to HTML/CSS to PDF pipeline prioritizes job-matched skills and retains foundational analytics tools with verified evidence. The tailored headline pairs Data Analyst with the target function. Keep the approved name, LinkedIn, GitHub, Tableau, and Myrtle Beach, SC in the header. Source-backed `skill_evidence` entries define aliases, involvement levels, and equivalence groups. Required skills outrank preferred ones, overlapping labels are deduplicated, and unknown requirements are flagged.

`analyze` and `ats` show evidence-based requirements without an ATS score. `tailor-resume-json` also writes `output/matching_review.json` with selected/omitted skills, evidence pointers, and gaps. Optional reviewed headline/summary overrides remain available. The automatic pass can tailor the headline and summary, rank projects, and reorder original bullets; it does not invent or automatically rewrite accomplishments.

Run `python scripts/test_resume_pipeline.py` for regression checks, then `python scripts/test_resume_pipeline.py --render-samples` to generate three representative job-category samples and a comparison under ignored `output/contextual-validation/`. These are test cases, not job applications. Preserve the confirmed skills-before-projects order and minimum three-project requirement.
# Interview preparation

Each anticipated question now includes a first-person **Suggested Interview Answer**, between STAR notes and details to prepare. Reviewed examples use the professional profile and role references; missing facts remain clearly bracketed. Existing sections, personal notes, and edited answers are preserved. Run `python scripts/interview_answers.py --all` to add missing answers to existing guides (with backups). This upgrade does not modify resumes or cover letters. Automatic drafts still receive question-by-question review before delivery.

New `package` and `draft` workflows also create `interview-prep.md` in the application folder beside the resume and cover letter. Guides contain common and job-specific predicted questions, source-linked experience, STAR prompts, priorities, interviewer questions and missing details. They are preparation aids, not verified employer interview questions. Existing guides are preserved.

For an application prepared through a custom workflow:

```powershell
.\.venv\Scripts\python.exe src/job_agent.py interview-prep jobs/example.md --application-dir Applications/example --company "Example" --role "Coordinator"
```

Interview preparation generates documents only: no interactive mock interview, coaching, quizzes, answer scoring or progress tracking. Open the Markdown file to review, personalize and rehearse independently. See `config/interview-preparation.md` and `config/interview-questions.yaml` for the workflow and reusable question library.

