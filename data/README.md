# Data

This folder stores structured source-of-truth data for resume generation.

- `original_resume.pdf`: current authoritative general resume (supplied as `Kanasia-resume(4).pdf`), used for content, visual reference, and hyperlink extraction.
- `master_resume.json`: normalized master resume data used for tailoring and rendering.
- `tailored_resume.json`: job-specific resume data generated from the master resume.
- `job_description.txt`: current job description used by the tailoring step.
- `applicant_profile.json`: safe browser-assist profile fields only.
- `job_links.csv`: optional job URLs for the Playwright application assistant.
- `job_tracker.csv`: application assistant log.
- `master_resume.yaml`: synchronized verified career facts used to regenerate master JSON.

Use `master_resume.json` as a resume content library. Store all projects there, including older projects and future additions. The tailoring step may select, exclude, and reorder projects for a specific job in `tailored_resume.json`, but it must not delete project data from the master library.

Hyperlink URLs are protected data. Do not rewrite, remove, guess, or hallucinate URL values. The renderer creates `output/hyperlink_report.json` before PDF export so missing, changed, rendered, and intentionally excluded links can be reviewed.

`applicant_profile.json` must not include phone numbers, passwords, SSN, date of birth, street address, demographic responses, disability status, veteran status, legal attestations, or other sensitive fields. The application assistant only fills safe repeatable fields and always pauses before submission.

Use this folder as the factual baseline. The agent can tailor wording, reorder emphasis, and translate experience into analyst language, but it should not invent facts outside this source, `profile/`, `profile/projects/`, or the user's explicit updates.

## Portable snapshot

Include `master_resume.json`, `master_resume.yaml`, `original_resume.pdf`, `applicant_profile.json`, and this README in the private core-agent snapshot. The original PDF is a user-supplied parser input, not a generated application output.

Keep `tailored_resume.json`, `job_description.txt`, `job_links.csv`, and `job_tracker.csv` local. A fresh clone supplies the target job with `--job`; tailoring recreates tailored JSON, and rendering recreates ignored HTML/PDF/report output. CSV helpers create their runtime files when used. Existing local files are preserved by this cleanup.

The master carries the existing header's `render_contact` visibility settings so a new tailored copy validates without adding contact information. Regeneration preserves approved master project URLs instead of replacing them with older fallback YAML links.

## Current resume reference and layout

- Use `data/original_resume.pdf` (the November 3, 2026 reference supplied as `Kanasia-resume(4).pdf`) as the authoritative content and visual reference, synchronized with `data/master_resume.yaml` and `data/master_resume.json`. Preserve HTML/CSS styling and professional links. Required order for every role: header with one job-target headline and professional links, summary, TECHNICAL SKILLS, FEATURED PROJECTS, PROFESSIONAL EXPERIENCE, EDUCATION (including certifications). Use `section_order`: `skills`, `featured_projects`, `professional_experience`, `education`. Always dynamically select at least three distinct relevant verified projects; never count duplicate versions of a project. Retain unselected projects in the library. Tailor headline and summary from the updated general baseline; use confident, accurate positioning and never an Aspiring headline. Explicit user requirements override the PDF headline and section order.

`skill_evidence` and `tailoring_profile` hold sourced transferable-skill metadata, aliases, involvement levels, and contextual summary settings. Keep them synchronized in YAML and JSON; the parser preserves them. A missing evidence pointer never authorizes a skill.

## Resume Source: Kanasia Moore

Authoritative reference: `data/original_resume.pdf` (provided as `Kanasia-resume(4).pdf`, reviewed November 3, 2026; regenerated with the user-approved default headline).

Explicit user overrides: default headline `Data Analytics Undergraduate | Operations, People & Workforce Analytics`; Technical Skills directly after the summary, followed by Featured Projects and Professional Experience; at least three distinct relevant projects on every resume.

### Project library

The three reference projects and updated wording are synchronized in `data/master_resume.yaml` and `data/master_resume.json`. Workflow Automation remains a verified additional selection candidate. The duplicate older Amazon entry is retained for provenance but excluded from selection.

### Experience and education

Use master data for exact titles, dates, metrics, education, and certification details. Western Governors University degree is in progress, expected December 2027. Do not substitute older education claims from historical notes.
