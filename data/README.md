# Data

This folder stores structured source-of-truth data for resume generation.

- `original_resume.pdf`: source resume used for visual reference and hyperlink extraction.
- `master_resume.json`: normalized master resume data used for tailoring and rendering.
- `tailored_resume.json`: job-specific resume data generated from the master resume.
- `job_description.txt`: current job description used by the tailoring step.
- `applicant_profile.json`: safe browser-assist profile fields only.
- `job_links.csv`: optional job URLs for the Playwright application assistant.
- `job_tracker.csv`: application assistant log.
- `master_resume.yaml`: legacy verified career facts used as a parser fallback.

Use `master_resume.json` as a resume content library. Store all projects there, including older projects and future additions. The tailoring step may select, exclude, and reorder projects for a specific job in `tailored_resume.json`, but it must not delete project data from the master library.

Hyperlink URLs are protected data. Do not rewrite, remove, guess, or hallucinate URL values. The renderer creates `output/hyperlink_report.json` before PDF export so missing, changed, rendered, and intentionally excluded links can be reviewed.

`applicant_profile.json` must not include phone numbers, passwords, SSN, date of birth, street address, demographic responses, disability status, veteran status, legal attestations, or other sensitive fields. The application assistant only fills safe repeatable fields and always pauses before submission.

Use this folder as the factual baseline. The agent can tailor wording, reorder emphasis, and translate experience into analyst language, but it should not invent facts outside this source, `profile/`, `projects/`, or the user's explicit updates.

## Portable snapshot

Include `master_resume.json`, `master_resume.yaml`, `original_resume.pdf`, `applicant_profile.json`, and this README in the private core-agent snapshot. The original PDF is a user-supplied parser input, not a generated application output.

Keep `tailored_resume.json`, `job_description.txt`, `job_links.csv`, and `job_tracker.csv` local. A fresh clone supplies the target job with `--job`; tailoring recreates tailored JSON, and rendering recreates ignored HTML/PDF/report output. CSV helpers create their runtime files when used. Existing local files are preserved by this cleanup.

The master carries the existing header's `render_contact` visibility settings so a new tailored copy validates without adding contact information. Regeneration preserves approved master project URLs instead of replacing them with older fallback YAML links.
