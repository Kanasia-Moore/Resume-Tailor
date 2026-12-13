# ATS Tailoring Rules

Use these rules when creating resumes and application materials.

## Resume Strategy

- Use `Data Analyst | Operations & Workforce Analytics` for the general resume. For tailored resumes, keep the Data Analyst professional identity and adapt the functional focus. Preserve historical employment titles.
- Keep at least two distinct bullets for the U.S. Census Bureau Enumerator role. Show household data collection or documentation separately from resolving missing or inconsistent responses.
- Show Western Governors University as Present and leave the projected graduation date out of the resume.
- General resume summary baseline (adapt to the opportunity): "Data Analytics undergraduate at Western Governors University with professional experience in transportation operations, quality assurance, and high-volume workflows. Developing practical skills in SQL, Python, Excel, and data visualization through projects focused on operational performance, workforce planning, and business decision-making. Ready to contribute analytical and operational skills while continuing to learn in a collaborative environment."
- Use a hybrid chronological structure for career transition roles.
- Use `data/master_resume.json` and the synchronized YAML and supporting evidence for verified content. Use the approved royal purple two-column template for new resumes. Read the main column first (header, summary, experience), then the sidebar (education, technical skills, featured projects, strengths). Select at least three distinct relevant projects and three evidence-backed strengths by default. Retain the complete project library in tailored JSON. Use one confident job-target headline and preserve approved contact visibility.
- For internships, present Kanasia as a developing analyst transitioning from an established operational background into analytics. Emphasize technical skills, relevant projects, transferable professional experience, and willingness to learn without implying senior or established analyst experience or diminishing her professional background. For entry-level roles, tailor the summary to practical capabilities and professional contributions. Continue matching the existing single job-targeted headline and summary to each job description; never add another headline, subtitle, or position label.
- Keep tailored summaries to about three or four lines. Pair established professional experience with verified analytical capabilities and a relevant application of those capabilities.
- Prioritize existing experience bullets using transferable competencies, initiative, measurable outcomes, and the contribution each bullet makes alongside the rest of the resume. Keep evidence with distinct value and favor complementary competencies across roles. The reviewed signals in `data/resume_experience_signals.json` reference zero-based master experience bullet positions and need review when source bullets are reordered.
- Professional experience should show accurate responsibility, ownership, independent judgment, and contribution: use supported verbs for overseeing operations, coordinating workflows, resolving discrepancies, training colleagues, evaluating information, and making decisions. Aim for 3-4 distinct, substantive bullets per major role; allow flexibility for relevant evidence and do not remove meaningful scope merely to shorten the resume. Retain verified metrics, operational details, documentation, and examples of initiative.
- Ground experience wording in the original resume and verified experience notes. Explain why work mattered only when supported; attribute shared outcomes accurately. Do not invent authority, metrics, responsibilities, tools, or analytical software use. Kanasia is developing her technical analytics career, not beginning her professional career; internship and entry-level positioning must preserve the value of her established professional experience.
- Review employment and project bullets for clear scope, individual contribution, and supported impact or purpose. Prioritize the strongest evidence for the employer's actual needs. Highlight initiative, problem-solving, coordination, and leadership-related responsibilities only where documented; distinguish coordination or informal peer support from formal management. If a measured outcome is unavailable, explain the supported purpose without presenting an intended benefit as an achieved result. Not every bullet needs a metric or every element of a fixed formula.
- Keep bullets concise, natural, and easy to scan. Remove repetition and unnecessary formality without stripping meaningful scope or technical evidence. Preserve bullets that already communicate the contribution effectively. Integrate relevant ATS terms naturally when supported by the work; never keyword-stuff, inflate proficiency, or sacrifice clarity to match a posting. These checks apply to future tailoring and do not trigger automatic rewrites of existing application documents.
- Reduce repetitive wording and overlapping displayed skills without oversimplifying responsibilities. Keep the full project library and project selection logic; distinguish proposed or simulated outcomes from measured professional results.
- Keep the approved two-column resume selectable, with the main column preceding the sidebar in the document reading order.
- Use standard headings:
  - FEATURED PROJECTS
  - PROFESSIONAL EXPERIENCE
  - TECHNICAL SKILLS
  - EDUCATION
- Preserve the user's preferred visual style when a template is provided.
- Keep the tailored resume close to the user's original length and visual density.
- Make targeted wording swaps before adding new content.
- Keep the summary to one compact paragraph.
- Where relevant, state that Kanasia is pursuing a B.S. in Data Analytics while independently developing analytical projects. Tailor the tools and analytical applications to the employer's needs and verified project evidence. Preserve the strengths-led opening and professional experience connection, and do not relabel guided or externship work as independent projects.
- Use plain, direct, confident language in summaries and experience/project bullets. Keep the strengths-led approach, but favor concrete actions and clear contributions over corporate abstractions or elaborate wording. Tailor the evidence to employer needs without sacrificing readability or authenticity. Do not rewrite effective, natural wording merely to make it sound more sophisticated. Follow `profile/voice-and-answer-style.md` for resume tone.
- For tailored summaries, lead with one or two demonstrated professional strengths selected for the employer's actual needs, alongside relevant experience. Connect qualities to evidence rather than stacking adjectives: accuracy-focused work may favor attention to detail and problem-solving; coordination-heavy work may favor communication, collaboration, and adaptability. Do not reuse a fixed strengths list across applications. Retain relevant technical capabilities and a concrete contribution, with concise, confident wording appropriate to the verified experience level. This governs adaptation of the general baseline; it does not require layout or other-section changes.
- Keep most entries to 3-4 bullets; use 5 bullets only when there is strong proof and the original resume had room for it.

## Formatting Safety

- Use standard fonts when generating designed documents: Calibri, Arial, or Tahoma.
- Use the typography, margins, section dividers, and icon styles in `templates/resume.css`. Keep text in normal flow and avoid tables, rating bars, and timelines.
- Avoid headers/footers for important contact information.
- Use plain ASCII hyphen bullets when maximum parser safety matters.
- Use bold for section headings and primary names/titles only. Do not bold secondary details.
- Use italics for secondary details when useful, such as project type, employer/location/date, certificate detail, or program status.
- Keep the existing skill categories in tailored JSON. Group selected technical skills in the sidebar and render three strengths from the verified strengths library in a separate section.
- Never fabricate a skill, strength, tool, platform, competency, responsibility, result, leadership experience, or project outcome solely because it appears in a job description.
- Skills may be supported by the master resume, professional experience, project evidence, profile notes, or direct user updates. Do not restrict skill matching only to items already named in the master resume's skills list.
- Treat projects as evidence of applied professional capability while clearly distinguishing project work from paid professional experience.

## Keyword Strategy

- Pair Data Analyst with a concise functional focus. Keep the full posting title in job notes.

- Use exact terms from the job posting when truthful.
- Put high-priority terms in the summary, skills, projects, and relevant bullets.
- Do not repeat the same keyword cluster in every bullet. Spread important terms naturally across summary, skills, and the most relevant proof points.
- Do not list tools unless they are verified in `data/master_resume.yaml`, `profile/`, `profile/projects/`, or direct user updates.
- Pair tools with proof: a project, bullet, or concrete use case.
- Prefer semantic clusters:
  - SQL near data cleaning, queries, BigQuery, reporting, analysis.
  - Operations near workflow, process improvement, throughput, compliance, documentation.
  - Workforce analytics near capacity, staffing, trend analysis, productivity, interventions.

## ATS Reviewer Behavior

Before evaluating a resume, parse the full job description and identify what the employer is actually prioritizing. Do not begin with simple keyword comparison.

### Job Description Parsing

Identify and organize:

- Core responsibilities: major duties, ownership areas, analysis, operations, projects, process improvement, leadership, workforce planning, stakeholder communication, decision-making, and repeated or emphasized responsibilities.
- Required skills: functional, analytical, operational, project-management, leadership or coordination, communication, collaboration, and technical capabilities.
- Preferred skills: nice-to-have qualifications separated from true requirements. Do not weigh preferred qualifications the same as required qualifications.
- Tools and technologies: software, platforms, programming or query languages, reporting tools, business systems, collaboration tools, and technical environments. Distinguish required tools from preferred tools.
- Professional competencies: explicit and implied competencies such as attention to detail, adaptability, analytical thinking, problem solving, communication, collaboration, organization, decision-making, leadership, project management, stakeholder management, team coordination, and results orientation.
- Qualifications: education, years of experience, certifications, industry experience, management experience, and other eligibility requirements. Classify each as required, preferred, or optional.

### Priority Ranking

Rank requirements after parsing the posting:

- High Priority: central to performing the role and likely important during recruiter or ATS screening.
- Medium Priority: relevant and valuable, but not defining requirements.
- Low Priority: nice-to-have, peripheral, or lightly emphasized qualifications.

Do not treat every keyword as equally important. Recognize equivalent concepts even when wording differs, such as workforce planning/capacity planning/staffing optimization, process improvement/process optimization/continuous improvement, and cross-functional collaboration/stakeholder communication/team coordination.

### Resume Comparison

For each high- and medium-priority requirement, classify the resume evidence as:

- Clearly Demonstrates It
- Demonstrates It Using Different Language
- Possibly Demonstrates It but Needs Clarification
- Does Not Currently Demonstrate It

When the resume demonstrates a requirement using different terminology, recognize the legitimate match rather than marking it missing. Treat that as a resume communication gap, not an actual experience gap.

### Evidence-based fit assessment

Do not invent or optimize toward a numerical ATS or job-fit score. Compare responsibilities, required skills, preferred capabilities, and exact qualifications using source-backed evidence. Label unsupported claims and unclear involvement levels explicitly. Repeated keywords are not proof of importance or proficiency.

### Gap Analysis

Separate gaps into:

- Resume Communication Gaps: capabilities Kanasia genuinely possesses but the resume does not communicate strongly or explicitly enough, including missing skills-section terms, strong experience buried in weak bullets, equivalent terminology that should be updated, leadership or project-management evidence not being recognized, or relevant projects not being leveraged.
- Actual Experience Gaps: requirements the employer is seeking that Kanasia's verified background does not currently demonstrate.

Never treat an actual experience gap as something to fix by inserting a keyword.

### Final ATS Review Output

Every ATS review should conclude with:

1. Evidence-Based Fit Assessment
2. Required and Preferred Priorities
3. Source-Backed Evidence Comparison
4. Strongest Areas of Alignment
5. Resume Communication Gaps
6. Actual Experience Gaps
7. High-Priority Keywords or Concepts That Should Be Represented More Clearly
8. Sections or Bullets That Need Stronger Alignment
9. Any ATS Formatting or Parsing Issues
10. Final Recommendation

Use one final recommendation:

- Strong Apply
- Apply
- Apply With Tailoring
- Stretch Opportunity
- Low-Priority Application

The goal is not to maximize keyword density. The goal is to determine how well Kanasia genuinely fits the role, how clearly the resume communicates that fit, and what truthful changes would improve the application.

## Transferable Skill Translation

- Claims processing can map to data validation, exception handling, compliance review, data quality, and process reliability.
- TSA screening operations can map to throughput optimization, bottleneck analysis, risk assessment, compliance, and real-time operational decisions.
- City Year data tracking can map to cohort analysis, attendance/behavior trend identification, intervention planning, and reporting.
- Workflow automation can map to trigger logic, system integration, process standardization, API-supported workflows, and manual-effort reduction.

## Guardrails

### Standing tailoring requirements (confirmed December 2, 2026)

- Prioritize ATS compatibility while maintaining factual accuracy and natural, professional language. Improve discoverability and communicate verified qualifications without inflating candidacy.
- Identify relevant job-description keywords, technical skills, competencies, and responsibilities; match them against verified professional experience, education, skills, and portfolio projects before editing.
- Incorporate relevant terminology only where it accurately reflects existing evidence. Never fabricate qualifications, responsibilities, accomplishments, metrics, certifications, or technical proficiency.
- Clearly distinguish professional experience from academic and independent portfolio projects; retain guided-project, simulation, proposed-outcome, and in-progress labels where applicable.
- Flag unmet requirements explicitly rather than disguising them. Distinguish confirmed gaps from requirements needing clarification.
- Preserve the established resume structure and ensure the exported document remains ATS-readable.
- After every resume revision, provide a brief user-facing summary of changes made and remaining keyword or qualification gaps. Distinguish missing wording for supported experience from missing experience; do not insert unsupported keywords to close a gap. State when no additional gaps were identified.
- These standing instructions do not authorize rewriting previously generated applications without a request.

- Never invent completed degrees, job titles, companies, tools, certifications, metrics, or project outcomes.
- Mark unfinished projects as in progress.
- If a role requires a missing skill, name it as a gap or learning target instead of claiming it.
- Keep cover letters and application answers human; make resumes ATS-first.

## Contextual matching implementation

`skill_evidence` in the synchronized YAML/JSON master defines verified capabilities, literal semantic aliases, source pointers, involvement levels, and equivalence groups. Default master skills remain available, but tailored resumes display only supported job-relevant selections. Required requirements outrank preferred mentions; repeated text does not inflate relevance indefinitely. Equivalent labels are represented once, and empty categories are not padded.

Use the matching review to inspect selected and excluded skills, evidence, partial matches, and unknown requirements. The matcher is deliberately conservative: it does not infer regulatory expertise from a government job title or infer SOP authorship from adherence. Confidentiality, specific techniques, ownership, advanced proficiency, and experience durations require their own evidence. Recent Power BI familiarity does not establish advanced Power BI experience or a completed distribution project.

Project ranking uses prioritized requirements and supported capabilities. Keep at least three distinct verified projects, but identify lower-relevance selections when the library has limited domain-specific evidence. Use the approved two-column layout. Tailor summaries to actual matched skills, and reorder original experience/project bullets before considering sourced wording changes.

## Employer-needs reasoning

Before tailoring, separate the posting's explicit objectives and responsibilities from reasonable inferences. Do not invent a specific internal failure, vacancy cause, or performance target. Rank verified experience and projects by how they support those needs, explaining the connection rather than merely matching keywords. Keep authority limits, shared outcomes, simulations, and developing skills clear. Preserve effective existing wording. The approved example in `templates/approved-reference/` illustrates this approach; it does not replace the master profile or require its specific examples in every application.


## Confirmed summary preference   November 18, 2026

Use only one or two strengths in the summary opening. Do not stack three descriptors such as "detail-oriented problem-solver and clear communicator." This is a limit on stacked strengths, not a request to shorten the overall summary. Preserve useful context about professional experience, studies, relevant capabilities, and contribution. Do not redo existing materials solely to apply this preference unless requested.
