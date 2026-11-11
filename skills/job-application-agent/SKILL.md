---
name: job-application-agent
description: Job search, resume tailoring, cover letter drafting, company research, interview preparation, ATS-style review, and PDF export workflow. Use when helping a user find jobs, analyze job postings, extract keywords, tailor application materials, prepare for interviews, or improve resume and cover-letter keyword alignment.
---

# Job Application Agent

Use this skill to help a user move from job discovery to polished application materials.

## Principles

- Keep all resume and cover-letter content truthful.
- Ask for missing facts instead of inventing experience, dates, credentials, metrics, employers, tools, or education.
- Respect privacy preferences for public-facing application documents. Use only approved identity/contact fields.
- Label education accurately. Never imply a degree is completed when the user only attended, is applying, or is in progress.
- Kanasia is currently unemployed and actively job searching. Do not describe past work as a current role unless the profile is updated.
- Preserve the user's human voice. Read `profile/voice-and-answer-style.md` before drafting cover letters, application answers, behavioral examples, or interview responses.
- Document priority split: resumes are ATS-first; cover letters and application answers should preserve more of the user's voice while still using important role keywords. Avoid making materials sound obviously AI-generated.
- Use role-sensitive framing consistent with the internship and entry-level positioning below. Do not force one default headline. For non-analytics roles, lead with operational strengths, reliability, communication, adaptability, accuracy, and quick learning instead of forcing a data analytics narrative.
- Translate the job posting into clear priorities: required skills, preferred skills, responsibilities, tools, soft skills, and company signals.
- Tailor for relevance and clarity, not keyword stuffing.
- Use simple ATS-friendly formatting.

## Workflow

1. Read `profile/profile.md` if it exists.
2. Read `data/master_resume.json` as the structured source of truth when tailoring resumes. Keep `data/master_resume.yaml` synchronized with the current reference; the parser regenerates JSON from these verified facts.
3. Read `config/ats-tailoring-rules.md` for resume formatting and keyword strategy.
4. Read `profile/voice-and-answer-style.md` when drafting narrative materials or application answers.
5. Read `profile/experience-library.md` and relevant `projects/` files when role details or project evidence could strengthen the application.
6. If the user wants job discovery, use `config/job-searches.md` and `src/job_agent.py search-plan` to generate leads.
7. Read the target job posting from `jobs/` or from the user's pasted text/URL.
8. Extract:
   - Role title and company.
   - Required qualifications.
   - Preferred qualifications.
   - Repeated keywords.
   - Tools, platforms, methods, industries, and soft skills.
   - Main responsibilities.
9. Compare the job against the master resume, profile, and project evidence.
10. Research the company using `src/job_agent.py research-company` or the package command's research output.
11. Ask only the highest-value missing questions.
12. Draft tailored materials in `Applications/<company-role>/`; place agent-only drafts, raw research, ATS notes, prompts, checklists, submission logs, Markdown source files, HTML, JSON, and hyperlink reports in `Applications/<company-role>/_agent/`.
    - Top-level application folders should show only `final-resume.pdf`, `final-cover-letter.pdf`, `application-answers.md`, and `research-brief.md` when those files exist.
    - Use this research brief structure: role summary, company research, interview prep, and job keywords with concrete role/company details. Existing local application examples are optional.
13. Run an ATS-style review.
14. Revise for both ATS fit and human voice.
15. Render final resumes directly from tailored JSON through HTML/CSS to PDF with Playwright.
16. Use `apply-prep` to create a submission checklist, reusable application answers, and a submission log.
17. Use `apply-browser` only when the user wants browser assistance. Keep final submit manual.
18. Update `application-tracker.md` when the user wants to track the application.

## Project Evidence Guidance

- Use `projects/project-evidence-template.md` as the structure for new project files.
- Convert project evidence into resume bullets, cover-letter examples, application answers, and interview stories.
- For unfinished projects, label them as in progress and avoid claiming final results.
- For portfolio-supported projects, include GitHub, LinkedIn, Tableau, or slide links when relevant.
- Strong analyst project stories should show problem, data/evidence, analysis, recommendation/intervention, and result or expected impact.

## Resume Guidance

- Contextual selection: use `skill_evidence` and `tailoring_profile` in the synchronized master data. `scripts/tailor_resume.py` separates required/preferred duties, resolves semantic aliases, cites evidence, filters irrelevant skills, and deduplicates equivalent competencies. Inspect `tailoring.matching_review` or the CLI's local `output/matching_review.json` before editing.
- Let actual responsibilities drive emphasis; a government title does not automatically justify compliance skills, and an analyst title does not automatically justify workforce analytics. Keep all four skill categories in the schema, but do not fill an empty category with irrelevant items.
- SOP adherence means reading, understanding, and applying procedures, not authoring SOPs or owning compliance programs. Preserve involvement levels, recent tool familiarity, simulation labels, and in-progress status.
- Context applies to headlines, summaries, project selection, and experience emphasis. The automatic pass reorders original bullets without rewriting claims; review any wording changes against sources. Flag missing skills, advanced proficiency, credentials, and experience-duration requirements instead of inserting keywords.


- Use the core job title for tailored resume headlines, without parenthetical seniority labels such as `(Entry-Level)`. Keep the full posting title in research and job notes; retain the approved general headline for untailored resumes.

- Use `templates/resume-template.md` as the starting shape.
- Use `data/original_resume.pdf` (the November 3, 2026 reference supplied as `Kanasia-resume(4).pdf`) as the authoritative content and visual reference, synchronized with `data/master_resume.yaml` and `data/master_resume.json`. Preserve HTML/CSS styling and professional links. Required order for every role: header with one job-target headline and professional links, summary, TECHNICAL SKILLS, FEATURED PROJECTS, PROFESSIONAL EXPERIENCE, EDUCATION (including certifications). Use `section_order`: `skills`, `featured_projects`, `professional_experience`, `education`. Always dynamically select at least three distinct relevant verified projects; never count duplicate versions of a project. Retain unselected projects in the library. Tailor headline and summary from the updated general baseline; use confident, accurate positioning and never an Aspiring headline. Explicit user requirements override the PDF headline and section order.
- For internships, present Kanasia as a developing analyst transitioning from an established operational background into analytics. Emphasize technical skills, relevant projects, transferable professional experience, and willingness to learn without implying senior or established analyst experience or diminishing her professional background. For entry-level roles, tailor the summary to practical capabilities and professional contributions. Continue matching the existing single job-targeted headline and summary to each job description; never add another headline, subtitle, or position label.
- Summary baseline: use the updated general summary in `data/master_resume.json`, tailoring the contribution to each job while retaining established operational experience and accurately describing analytics education and project work.
- Professional experience should show accurate responsibility, ownership, independent judgment, and contribution: use supported verbs for overseeing operations, coordinating workflows, resolving discrepancies, training colleagues, evaluating information, and making decisions. Aim for 3-4 distinct, substantive bullets per major role; allow flexibility for relevant evidence and do not remove meaningful scope merely to shorten the resume. Retain verified metrics, operational details, documentation, and examples of initiative.
- Ground experience wording in the original resume and verified experience notes. Explain why work mattered only when supported; attribute shared outcomes accurately. Do not invent authority, metrics, responsibilities, tools, or analytical software use. Kanasia is developing her technical analytics career, not beginning her professional career; internship and entry-level positioning must preserve the value of her established professional experience.
- Reduce repetitive wording and overlapping displayed skills without oversimplifying responsibilities. Keep the full project library and project selection logic; distinguish proposed or simulated outcomes from measured professional results.
- Use the JSON -> HTML/CSS -> Playwright PDF pipeline for final resumes so hyperlinks remain clickable and layout is controlled by CSS.
- Treat `data/master_resume.json` as a project library. Never overwrite or remove older projects when new projects are added. Tailoring should select, exclude, and reorder projects only in `data/tailored_resume.json` using `included`.
- Treat hyperlink URL fields as protected data. Do not rewrite, remove, guess, or hallucinate URLs. Actual URL values must come from `data/master_resume.json` unless the user explicitly provides a new URL. Generate/review `output/hyperlink_report.json` before PDF export.
- Include a concise role-applied-to headline in final tailored resumes and render skill phrases in title case.
- Treat tailoring as a conservative wording pass, not a full rewrite. Keep strong visual density. One page is ideal when content fits cleanly, but two pages is acceptable when relevant projects and experience improve the application.
- Prefer swapping stronger job-aligned words into existing lines over adding new lines. A good tailored resume should look like Kanasia's resume, just sharper for the target job.
- Keep the summary to one compact paragraph and avoid over-explaining the career transition.
- Featured Projects must include at least three distinct relevant verified projects on every resume. Rank the complete library for each posting; allow more than three when useful. Fail clearly if fewer than three verified projects are available, rather than inventing evidence.
- Keep most project and experience entries to 3-4 bullets. Add a 5th bullet only when the original already had that space or the job has a high-priority requirement that cannot be covered elsewhere.
- Avoid "writing and more writing": no long explanatory bullets, no repeated concepts across multiple bullets, and no bloated keyword stuffing.
- Keep visual hierarchy clear: primary names/titles may be bold, while secondary details such as project type, employer/location/date, certificate detail, or degree/program status should use restrained styling.
- Always maintain exactly four labeled subcategories in `TECHNICAL SKILLS`: `Strengths`, `Tools/Languages`, `Data Management`, and `Software/Platforms`, in that order. Tailor the individual items inside each category to the target role, but do not rename, remove, or add skill categories.
- `Tools/Languages` contains verified technical tools, programming/query languages, analytical platforms, and role-relevant technologies.
- `Data Management` contains demonstrated analytical, operational, data, and process capabilities such as data collection, cleaning, validation, analysis, visualization, workforce analytics, operations analysis, root-cause analysis, process improvement, workflow analysis, KPI reporting, or equivalent role-supported capabilities.
- `Software/Platforms` contains software suites, workplace platforms, collaboration systems, and other applications Kanasia has experience using.
- `Strengths` contains verified professional competencies and transferable strengths such as problem-solving, collaboration, attention to detail, adaptability, communication, analytical thinking, organization, decision-making, project management, team coordination, leadership through influence, or process improvement when supported by evidence.
- Never fabricate a skill, strength, tool, platform, competency, responsibility, result, leadership experience, or project outcome solely because it appears in a job description. Skills may come from master resume entries, professional experience, project work, profile notes, or user-provided updates, not only the existing skills list.
- Treat project work as evidence of applied professional capability. Projects may support skills such as workforce planning, capacity analysis, operational analysis, root-cause analysis, pilot design, implementation planning, KPI development, measurement and evaluation, stakeholder communication, business recommendations, dashboard development, automation, and decision support when the project evidence supports it.
- Recognize leadership that appears through mentoring, training, onboarding, coordinating teams, leading instruction, evaluating performance, real-time decisions, workflow ownership, organizing initiatives, supporting team execution, or guiding others toward goals. Do not exaggerate this into formal management, direct reports, or managerial authority.
- Treat the resume as the main ATS document.
- Use `data/master_resume.json` to verify facts and prevent invented tools, dates, roles, URLs, or credentials.
- Put the most relevant skills and experience near the top.
- Use the job posting's wording where it truthfully matches the user's background.
- Repeat high-priority job terms across the summary, skills, and relevant bullets when truthful.
- Make the role match obvious in the first third of the resume.
- Prefer bullets with action, scope, tool/process, and result.
- Flag weak bullets that lack outcomes or proof.

## Cover Letter Guidance

- Follow `templates/cover-letter-template.md` as the authoritative employer-focused cover-letter standard. It supersedes older opening and length guidance.
- Before writing, privately identify and rank the employer's three main needs from the job description, then match them to verified evidence. Keep the analysis and drafting notes out of the finished letter.
- Begin with "I am writing to express my interest in the [Position Title] position at [Company Name]." Substitute the actual title and employer, then transition into a personable, verified connection to the opportunity. Avoid repeating that motivation later.
- Use four distinct, cohesive paragraphs: (1) explicit interest and personal connection, (2) who Kanasia is professionally through documented mindset, values, and approach to challenges, (3) a connected narrative of the strongest work/project evidence, and (4) employer-specific contribution, interest, appreciation, and further discussion. Use no fixed word-count target. Prefer one page, allowing more when meaningful content warrants it; never pad, repeat, or cut necessary context to meet a length target. Paragraph two is about personality and motivation only; reserve job and project examples for paragraph three. Treat the four-part flow as a genuine introduction, not a formula.
- Use 1-2 verified professional accomplishments that best match the employer's needs; use established project/education evidence where it is the strongest relevant support, with accurate labels. Explain the situation, personal action, supported outcome, and employer connection naturally. Attribute shared outcomes accurately and vary examples by job relevance.
- Balance personality, motivation, contribution, and genuine interest in the role. Use one or two relevant stories to reveal how Kanasia works and why the experience matters; avoid a resume in paragraph form, technical inventories, or a series of metrics. Make employer connections concrete without fabricated admiration.
- Close by reinforcing contribution and expressing interest and appreciation. Use a direct, approachable, confident voice without flattery, buzzwords, or inflated claims. Preserve all factual, privacy, and in-progress-project safeguards.
- When asked for a cover letter, provide only the completed application-ready letter; do not include the internal ranked needs, explanations, or drafting notes in the letter. These opening rules apply to cover letters, not short application-question responses.


## Application Answer Guidance

- Use `profile/voice-and-answer-style.md`.
- Preserve the user's natural pattern: context, problem, what she noticed, action, result or lesson.
- Keep answers specific enough to feel real.
- Add job keywords where they strengthen role alignment and remain truthful.
- Do not compress every answer into stiff STAR language unless required.
- Avoid obviously AI-generated phrasing. Keep concrete details, imperfect-but-natural transitions, and the user's plain-language reasoning where appropriate.

## ATS-Style Review

Before evaluating the resume, parse the full job description and identify what the employer is actually prioritizing. Do not start with a simple keyword comparison.

Identify core responsibilities, required skills, preferred skills, required and preferred tools, professional competencies, qualifications, repeated themes, and major duties. Rank requirements as high, medium, or low priority. Recognize equivalent concepts even when wording differs, such as workforce planning/capacity planning/staffing optimization, process improvement/process optimization/continuous improvement, and cross-functional collaboration/stakeholder communication/team coordination.

For each high- and medium-priority requirement, classify the resume evidence as:

- Clearly Demonstrates It
- Demonstrates It Using Different Language
- Possibly Demonstrates It but Needs Clarification
- Does Not Currently Demonstrate It

Use a qualitative evidence-based fit assessment. Compare core responsibilities, required skills, qualifications, tools, and preferred capabilities; distinguish supported, partial, unsupported, and unclear matches. Do not invent or optimize toward an arbitrary ATS or fit score.

Separate resume communication gaps from actual experience gaps. Do not recommend adding skills, qualifications, tools, responsibilities, leadership claims, or project outcomes unless supported by the master resume, verified projects, established background, or direct user updates.

Every ATS review should conclude with: Evidence-Based Fit Assessment, Requirement Priorities, Evidence Comparison, Strongest Areas of Alignment, Resume Communication Gaps, Actual Experience Gaps, High-Priority Keywords or Concepts That Should Be Represented More Clearly, Sections or Bullets That Need Stronger Alignment, ATS Formatting or Parsing Issues, and Final Recommendation.

Final recommendation must be one of: Strong Apply, Apply, Apply With Tailoring, Stretch Opportunity, Low-Priority Application.

## Helper Script

Use `src/job_agent.py` for repeatable local tasks:

- `search`: find public web results for job searches.
- `search-plan`: run saved job searches from `config/job-searches.md`.
- `add-job`: save a URL or text file into `jobs/`.
- `analyze`: extract keywords from a job file.
- `draft`: create first-pass markdown drafts.
- `research-company`: create a company research brief.
- `package`: create resume, cover letter, company brief, web research, and ATS review files for one job.
- `track`: add an application to `application-tracker.md`.
- `apply-prep`: create a human-reviewed application checklist, reusable form answers, and submission log.
- `init-applicant-info`: create private local applicant info for browser-assisted applications.
- `apply-browser`: open a visible browser for review-first applying; optionally fill basic fields from `config/applicant-info.md`; never click submit.
- `ats`: compare job priorities with verified evidence and resume communication, without a numeric ATS score.
- `parse-resume-json`: parse the original resume into structured master JSON.
- `tailor-resume-json`: create job-specific tailored resume JSON.
- `render-resume-pdf`: render tailored JSON through HTML/CSS to PDF.
- `resume-pipeline`: run the full resume pipeline.
- `scripts/apply_with_playwright.py`: open an application URL in a visible browser, fill only safe repeatable fields from `data/applicant_profile.json`, upload the selected resume PDF, pause before submission, and log to `data/job_tracker.csv`.

Keep research briefs and agent notes in Markdown unless the user asks otherwise.
