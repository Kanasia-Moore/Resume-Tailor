# Standard Resume Style

The default US Letter layout uses `templates/resume.html` and `templates/resume.css`. The main column contains the name, one headline, approved contact links, the professional summary, and chronological experience. The royal purple sidebar contains education and certifications, technical skills, featured projects, and strengths, in that order.

- Keep body text selectable and preserve the main-column-first document reading order.
- Use the approved spacing and typography. Aim for one page by prioritizing evidence and using short display descriptions. Review any longer export for clean page breaks.
- Preserve verified contact and project URLs. Project arrows carry the links, and strengths icons are decorative.
- Use three distinct featured projects and three evidence-backed strengths by default. Tailor them and the displayed technical skills to the posting.
- Use `scripts/render_resume_preview.py` to render the approved general example. Use `resume-pipeline` or `render-resume-pdf` for tailored application output.
- Use `render-resume-pdf --ats` for the original single-column layout in `templates/ats/`. It uses the same tailored evidence and contact preferences, with text links and the original section order.

`data/original_resume.pdf` and `templates/approved-reference/resume.pdf` are historical references. The master JSON, YAML, and supporting evidence remain the source for qualifications and experience.
