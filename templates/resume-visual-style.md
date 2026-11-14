# Resume Visual Style

Use this file to describe or reference Kanasia's preferred resume look.

Visual reference file:

- `data/original_resume.pdf`

Preserve the general look when generating future resumes, but prioritize clean text flow over exact template matching.

Important: avoid fixed-slot document templates for tailored resumes. They can overlap when the content length changes. Use the JSON -> HTML/CSS -> Playwright PDF pipeline for application resumes.

- Best: render `data/tailored_resume.json` through `templates/resume.html` and `templates/resume.css` into `output/tailored_resume.pdf`.
- Avoid: Canva/Figma-only PDF exports for final ATS submissions because they can produce less reliable text extraction.

- Header layout:
- Font style or general feel:
- Section divider style:
- Spacing:
- Bullet style:
- Link placement:
- One-page or two-page preference:
- Anything to avoid:

Current preference:

- Preserve the overall look of Kanasia's submitted resume when possible.
- Goal: polished, readable, ATS-safe resume with similar visual feel.
- Keep the structure ATS-readable.
- Do not use fixed text boxes, columns, or slot-based replacement templates.

## Observed Style

- Standard letter-size PDF.
- Clean single-column layout.
- Centered name at the top.
- Centered contact row under the name.
- Centered role-applied-to headline under the link row.
- Thin divider between the headline and summary.
- Compact professional summary under the header.
- All-caps section headings.
- Thin horizontal divider lines around major sections.
- Featured projects appear before professional experience.
- Professional experience uses compact role/company/date lines and bullet lists.
- Skills section uses labeled inline groups in this order: `Strengths`, `Tools/Languages`, `Data Management`, and `Software/Platforms`.
- Use `data/original_resume.pdf` (the November 3, 2026 reference supplied as `Kanasia-resume(4).pdf`) as the authoritative content and visual reference, synchronized with `data/master_resume.yaml` and `data/master_resume.json`. Preserve HTML/CSS styling and professional links. Required order for every role: header with one job-target headline and professional links, summary, TECHNICAL SKILLS, FEATURED PROJECTS, PROFESSIONAL EXPERIENCE, EDUCATION (including certifications). Use `section_order`: `skills`, `featured_projects`, `professional_experience`, `education`. Always dynamically select at least three distinct relevant verified projects; never count duplicate versions of a project. Retain unselected projects in the library. Tailor headline and summary from the updated general baseline; use confident, accurate positioning and never an Aspiring headline. Explicit user requirements override the PDF headline and section order.
- Minimal color, mostly black text.
- No decorative icons, columns, text boxes, charts, or skill ratings.
- Dense but readable spacing.

## Rendering Rules

- Keep resume exports single-column.
- Use a standard system font feel, closest to Calibri/Arial.
- Keep headings bold and all caps.
- Use compact bullets and restrained spacing.
- Do not add phone number unless explicitly requested.
- Keep important content out of headers/footers.
- Preserve exactly one existing dynamically generated role-applied-to headline, with the professional summary directly beneath it. Do not add a subtitle or position label, or alter the existing header or contact fields.
- Render skill phrases in title case for readability.
# Section heading size

Use 11 pt for both the position headline and section headings. Keep the position headline in title case and section headings in ALL CAPS (TECHNICAL SKILLS, FEATURED PROJECTS, PROFESSIONAL EXPERIENCE, EDUCATION). This is the user-approved default for future resumes; preserve the remaining layout and typography.


Approved visual and wording reference: `templates/approved-reference/resume.pdf` and its editable `resume.json`. This is a role-specific example, not the master factual source or a fixed summary to reuse. Continue selecting evidence and strengths for each employer.
