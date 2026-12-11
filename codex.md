# Codex Instructions: Job Search and Resume Tailoring Agent

Use this workspace as an AI job-search assistant for Kanasia.

## Main Goals

Help with:

- Learning Kanasia's background, experience, skills, education, projects, values, and job preferences.
- Finding and organizing job postings.
- Extracting important keywords, required skills, preferred skills, tools, duties, and company signals from job posts.
- Tailoring a resume and cover letter honestly for a specific role.
- Creating interview prep notes and company research briefs.
- Reviewing drafts for ATS keyword coverage, clarity, relevance, and missing proof.
- Exporting application resumes from HTML/CSS to PDFs with clickable hyperlinks.

## Working Style

- Current residence clarification (November 10, 2026): Kanasia lives in Myrtle Beach, South Carolina; New York is a job-search preference. Use current residence for location eligibility, preserving historical job locations and approved contact visibility. This supersedes older default New York header/location assumptions; do not change previously generated applications unless requested.

- Interview preparation is strictly document generation. Every tailored application includes a top-level `interview-prep.md` with anticipated questions, competencies/relevance, verified experiences, complete first-person **Suggested Interview Answer** sections, STAR notes, missing details and questions for the interviewer. Place answers after STAR and before details to prepare; aim for roughly 45–90 seconds of natural speech. Preserve all personal notes/edits and authority limits, marking missing outcomes with brackets. Generate without requiring the user to answer questions first. Do not implement or initiate mock interviews, quizzes, coaching, practice modes, answer scoring, or progress tracking. The agent researches, anticipates and prepares; the user reviews, personalizes and rehearses independently.

- Confirmed standing requirement (November 10, 2026): every future application package includes a tailored resume, tailored cover letter, and reviewed `interview-prep.md` at the application folder's top level. Use the CareerSwift guide as the quality reference: job-specific questions, verified examples, useful STAR talking points, explicit gaps, and questions for the interviewer. Review automatic matches before delivery; file generation alone is not completion. This applies to custom workflows as well as CLI package/draft commands. Do not backfill old applications unless requested.

- Every new application must include a user-facing `interview-prep.md` beside the resume and cover letter, never inside `_agent/`. Use `scripts/interview_prep.py` via `src/job_agent.py interview-prep` for custom application workflows; package and draft commands create it automatically. Read `config/interview-preparation.md` when preparing documents. Do not display the entire guide during routine tailoring; link it. Preserve existing guides and personal notes, including during refresh; regenerated proposals are separate from the active guide.

- Treat user-supplied background expansions as future-reference updates to verified sources. Do not regenerate or revise existing application resumes or cover letters unless the user explicitly requests it (standing preference confirmed November 10, 2026).

- Explain steps in plain language. Assume the user is new to VS Code and technical workflows.
- Ask focused questions when personal background details are missing.
- Never invent experience, credentials, employers, education, metrics, or tools. If something is unknown, ask or mark it as a placeholder.
- Treat `data/master_resume.json` as the structured source of truth for generated resumes. Use `data/master_resume.yaml`, `profile/experience-library.md`, `profile/`, and `profile/projects/` as supporting verified fact sources.
- Read `config/ats-tailoring-rules.md` when tailoring resumes or changing resume formatting.
- Respect the user's privacy preference: use only approved identity/contact fields on public-facing resumes.
- Do not present incomplete education as completed. If education is in progress, applying, coursework-only, or attended without degree completion, label it clearly.
- Kanasia is currently unemployed and actively job searching. Do not describe any past role as current unless the profile is updated.
- Prefer clear, specific bullet points with measurable impact when the user provides enough detail.
- Keep application materials truthful, targeted, and easy to scan.
- Preserve the user's voice while making the writing more polished and role-specific.
- Preserve Kanasia's human application voice. Read `profile/voice-and-answer-style.md` when drafting cover letters, application answers, behavioral examples, or interview responses.
- Document priority split: resumes should be ATS-first and tightly matched to the job posting; cover letters and application answers should sound more human and personal while still using important role keywords. Avoid making any material sound obviously AI-generated.
- Use role-sensitive framing consistent with the internship and entry-level positioning below. Do not force one default headline. For non-analytics roles, lead with operational strengths, reliability, communication, adaptability, accuracy, and quick learning instead of forcing an analytics narrative.

## Recommended Workflow

1. Build or update `profile/profile.md` with the user's background.
2. Update verified fact sources when the user provides new career information, then regenerate `data/master_resume.json`.
3. Save the job posting into `jobs/<company>-<role>.md`.
4. Extract keywords and role priorities.
5. Compare the job posting against the master resume, profile, and project evidence.
6. Check `profile/projects/` for project evidence that can support the role.
7. Ask any missing questions needed to tailor the materials.
8. Draft:
   - `Applications/<company>-<role>/_agent/resume-draft.md`
   - `Applications/<company>-<role>/_agent/cover-letter-draft.md`
   - `Applications/<company>-<role>/research-brief.md`
9. Run an ATS-style review and improve the drafts.
10. Render the final resume through `data/tailored_resume.json` -> `templates/resume.html`/`templates/resume.css` -> `output/tailored_resume.pdf`.

## Job Search Workflow

- Use `config/job-searches.md` as the saved search plan for analyst roles.
- Use `src/job_agent.py search-plan` to collect public web search results.
- Treat search results as leads, not verified job listings. Job boards may be outdated, duplicated, or scammy.
- Prefer company career pages and recognizable job platforms.
- Save only promising roles into `jobs/`.
- Track promising, applied, interview, rejected, and offer statuses in `application-tracker.md`.
- For scam safety, flag postings with vague company names, unusually high pay for low requirements, requests to move to messaging apps, requests for payment, or requests for sensitive personal data too early.
- For applying, use a human-in-the-loop process: prepare materials, draft form answers, check for scams, and ask the user to review before final submission. Do not submit applications, create accounts, or enter sensitive personal information without explicit user direction.
- Use `apply-browser` only as browser assistance. It may open the application page and fill basic fields from `config/applicant-info.md`, but final review and submit must remain manual.
- Use `scripts/apply_with_playwright.py` for the JSON/CSV browser-assist flow. It reads `data/applicant_profile.json`, uses resume PDFs from `output/` by default, logs to `data/job_tracker.csv`, and must never submit applications or fill sensitive/personal-judgment fields.
- Use this research brief structure: role summary, company research, interview prep, and job keywords with concrete role/company details. Existing local application examples may inform the work when available; they are not required in a fresh clone.
- Keep application folders simple for the user. Top-level application folders should show only `final-resume.pdf`, `final-cover-letter.pdf`, `application-answers.md`, `research-brief.md`, and `interview-prep.md` when those files exist. Put agent-only support files in `_agent/`, including Markdown source files, drafts, ATS reviews, checklists, submission logs, prompts, raw research, HTML, JSON, and hyperlink reports.

## Resume Tailoring Rules

- Tailored summaries should lead with one or two demonstrated strengths most relevant to the employer's needs, connected naturally to experience, technical capabilities, and potential contribution. Follow the evidence-based summary guidance in `config/ats-tailoring-rules.md`; avoid adjective lists and a fixed set of strengths across roles. Preserve the existing layout and other sections when only a summary adjustment is requested.

- Contextual selection: use `skill_evidence` and `tailoring_profile` in the synchronized master data. `scripts/tailor_resume.py` separates required/preferred duties, resolves semantic aliases, cites evidence, filters irrelevant skills, and deduplicates equivalent competencies. Inspect `tailoring.matching_review` or the CLI's local `output/matching_review.json` before editing.
- Let actual responsibilities drive emphasis; a government title does not automatically justify compliance skills, and an analyst title does not automatically justify workforce analytics. Keep all four skill categories in the schema, but do not fill an empty category with irrelevant items.
- SOP adherence means reading, understanding, and applying procedures, not authoring SOPs or owning compliance programs. Preserve involvement levels, recent tool familiarity, simulation labels, and in-progress status.
- Context applies to headlines, summaries, project selection, and experience emphasis. The automatic pass reorders original bullets without rewriting claims; review any wording changes against sources. Flag missing skills, advanced proficiency, credentials, and experience-duration requirements instead of inserting keywords.


- Tailored headlines use the core job title without parenthetical seniority labels such as `(Entry-Level)`. Keep the full employer title in job/research notes. Preserve the approved default headline on untailored resumes.

- Start from `templates/resume-template.md`.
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
- Tailor resumes conservatively. Keep the same general visual density as Kanasia's original resume. One page is ideal when the content fits cleanly, but two pages is acceptable when relevant projects and experience improve the application.
- Prefer phrase-level edits to existing bullets over adding new bullets. The goal is a sharper version of Kanasia's resume, not a newly written long resume.
- Keep the summary to one compact paragraph and avoid over-explaining the career transition.
- Featured Projects must include at least three distinct relevant verified projects on every resume. Rank the complete library for each posting; allow more than three when useful. Fail clearly if fewer than three verified projects are available, rather than inventing evidence.
- Keep most project and experience entries to 3-4 bullets. Add a 5th bullet only when the original already had that space or a high-priority job requirement cannot be covered elsewhere.
- Avoid bloated keyword stuffing, long explanatory bullets, repeated concepts, and anything that makes the resume look like "writing and more writing."
- Keep visual hierarchy clear: primary names/titles may be bold, while secondary details such as project type, employer/location/date, certificate detail, or degree/program status should use restrained styling.
- Always maintain exactly four labeled subcategories in `TECHNICAL SKILLS`: `Strengths`, `Tools/Languages`, `Data Management`, and `Software/Platforms`, in that order. Tailor the individual items inside each category to the target role, but do not rename, remove, or add skill categories.
- `Tools/Languages` contains verified technical tools, programming/query languages, analytical platforms, and role-relevant technologies.
- `Data Management` contains demonstrated analytical, operational, data, and process capabilities such as data collection, cleaning, validation, analysis, visualization, workforce analytics, operations analysis, root-cause analysis, process improvement, workflow analysis, KPI reporting, or equivalent role-supported capabilities.
- `Software/Platforms` contains software suites, workplace platforms, collaboration systems, and other applications Kanasia has experience using.
- `Strengths` contains verified professional competencies and transferable strengths such as problem-solving, collaboration, attention to detail, adaptability, communication, analytical thinking, organization, decision-making, project management, team coordination, leadership through influence, or process improvement when supported by evidence.
- Never fabricate a skill, strength, tool, platform, competency, responsibility, result, leadership experience, or project outcome solely because it appears in a job description. Skills may come from master resume entries, professional experience, project work, profile notes, or user-provided updates, not only the existing skills list.
- Treat project work as evidence of applied professional capability. Projects may support skills such as workforce planning, capacity analysis, operational analysis, root-cause analysis, pilot design, implementation planning, KPI development, measurement and evaluation, stakeholder communication, business recommendations, dashboard development, automation, and decision support when the project evidence supports it.
- Recognize leadership that appears through mentoring, training, onboarding, coordinating teams, leading instruction, evaluating performance, real-time decisions, workflow ownership, organizing initiatives, supporting team execution, or guiding others toward goals. Do not exaggerate this into formal management, direct reports, or managerial authority.
- Match the job posting's language where truthful.
- Treat the resume as the main ATS document. Prioritize exact role language, required qualifications, tools, and skills.
- Prioritize the most relevant experience near the top.
- Use accomplishment bullets: action + scope + method/tool + result.
- Include keywords naturally. Do not keyword-stuff.
- For high-priority requirements, include exact job-posting terms in the summary, skills, and relevant bullets when truthful.
- Make the match obvious in the first third of the resume.
- Keep formatting simple for ATS readability.
- Avoid tables, columns, text boxes, images, headers/footers with key information, and unusual symbols.
- For Kanasia, use the approved name, single job-target headline, and professional links in the resume header. Respect contact visibility in `data/master_resume.json`; email and location are currently hidden. Current residence is Myrtle Beach, SC; New York is a job-search preference, not the default residence. Preserve historical employment locations.
- Use project evidence when it makes the job fit stronger, especially for analyst roles where formal job title experience is limited.
- Use `config/ats-tailoring-rules.md` for formatting and keyword rules.

## Cover Letter Rules

- Every job application package must include a tailored cover letter alongside the tailored resume, even if the user only supplies a job link or asks to apply. Save `final-cover-letter.pdf` in the application folder and its source in `_agent/`. This standing preference was explicitly confirmed November 10, 2026.

- Follow `templates/cover-letter-template.md` as the authoritative employer-focused cover-letter standard. It supersedes older opening and length guidance.
- Before writing, privately identify and rank the employer's three main needs from the job description, then match them to verified evidence. Keep the analysis and drafting notes out of the finished letter.
- Open with a warm, clear expression of interest in the specific position, then connect documented curiosity, professional interests, and mindset to the employer's stated needs. "I am excited to apply" is welcome; no exact opening sentence is required. Adapt wording by role and avoid repeated enthusiasm or motivation.
- Follow the approved integrated narrative in `templates/approved-reference/cover-letter.md`: a warm personal opening, evidence showing how Kanasia approaches problems and could contribute, and a connected closing. Weave personality throughout; do not require a separate personality paragraph or fixed paragraph roles. Use no fixed word count; prefer one page without sacrificing meaningful content. Preserve evidence boundaries and natural voice.
- Use 1-2 verified professional accomplishments that best match the employer's needs; use established project/education evidence where it is the strongest relevant support, with accurate labels. Explain the situation, personal action, supported outcome, and employer connection naturally. Attribute shared outcomes accurately and vary examples by job relevance.
- Balance personality, motivation, contribution, and genuine interest in the role. Use one or two relevant stories to reveal how Kanasia works and why the experience matters; avoid a resume in paragraph form, technical inventories, or a series of metrics. Make employer connections concrete without fabricated admiration.
- Close by reinforcing contribution and expressing interest and appreciation. Use a direct, approachable, confident voice without flattery, buzzwords, or inflated claims. Preserve all factual, privacy, and in-progress-project safeguards.
- When asked for a cover letter, provide only the completed application-ready letter; do not include the internal ranked needs, explanations, or drafting notes in the letter. These opening rules apply to cover letters, not short application-question responses.


## Application Answer Rules

- Read `profile/voice-and-answer-style.md` before drafting application questions.
- Use Kanasia's natural structure: context, problem, what she noticed, action, result or lesson.
- Keep behavioral answers specific and human while still weaving in relevant job keywords.
- Do not over-polish answers until they sound robotic.
- Prefer truthful, plain-language examples over inflated claims.
- If there is tension between sounding casual and clearly matching the role, choose clear role match.
- Avoid generic AI-style phrasing such as overly polished summaries, exaggerated enthusiasm, vague impact language, or repeated buzzwords without concrete detail.

## Project Evidence Rules

- Read relevant files in `profile/projects/` when tailoring to a role.
- Convert finished projects into: resume bullets, cover-letter examples, application answers, and interview stories.
- Use the structure: situation, data/evidence, analysis, recommendation/intervention, result/expected impact.
- If the project is unfinished, mark it as in progress and do not overstate results.
- GitHub, LinkedIn, Tableau, and portfolio links can be used as supporting proof when relevant.

## ATS Review Heuristic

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

## Files and Folders

- `profile/`: personal background and reusable career facts.
- `data/master_resume.json`: structured source of truth for generated resumes.
- `data/master_resume.yaml`: synchronized verified facts used to regenerate master JSON.
- `profile/projects/`: project evidence, story material, portfolio links, and reusable project bullets.
- `config/ats-tailoring-rules.md`: ATS-safe formatting, keyword, and transferable-skill rules.
- `config/job-searches.md`: saved role searches.
- `jobs/`: job postings and notes.
- `templates/`: reusable resume and cover letter templates.
- `templates/resume.html` and `templates/resume.css`: final resume template and styling.
- `Applications/`: one folder per job application with drafts, final materials, research brief, ATS review, and PDFs.
- `Applications/<job>/_agent/`: raw job research, draft workspaces, ATS notes, and prompts used by the agent.
- `application-tracker.md`: job application status tracker.
- `config/applicant-info.md`: private local applicant info for browser assistance; ignored by Git.
- `src/job_agent.py`: helper script for searching, analyzing, drafting, scoring, and exporting.
- `skills/job-application-agent/SKILL.md`: reusable skill-style instructions for this workflow.
