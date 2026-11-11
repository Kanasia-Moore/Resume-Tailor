# Interview preparation documents

## Suggested answers — required by default

Every anticipated question includes **Suggested Interview Answer** after STAR notes and before details to prepare. Write first-person, conversational examples grounded in the profile and experience references, usually around 100–180 words (approximately 45–90 seconds, depending on speaking pace). Combine roles when useful and connect the example to the assessed competency. Use natural STAR flow for behavioral questions and an appropriate narrative for introductions/motivation. Mark unknown outcomes or personal reasons with brackets. If evidence is insufficient, label a draft requiring personal details; never invent an achievement or imply a hypothetical action already happened.

`scripts/interview_answers.py` provides reviewed, source-linked example drafts from `profile/interview-answer-examples.yaml`, selected by question topic. Unmatched questions get explicitly incomplete drafts. This offline first pass is not an unrestricted language model: the assistant must review each answer against the actual question, full sources and voice guide, adapt it to the employer, and replace an unsuitable match before delivery. Add new verified examples as the library grows.

The normal generator includes answers. Existing guides receive missing answer blocks additively, preserving all existing content and answers; a byte-for-byte backup is created before any update. Run `python scripts/interview_answers.py --all` to upgrade existing guides without changing resumes or cover letters. User-edited answers are never overwritten. `--refresh` preserves the active guide and writes regenerated content as a separate review proposal under `_agent/`; it does not replace personal edits. The user-facing guide remains at the application folder's top level.

Written answer examples are required by default. Generate the complete document without requiring the user to answer first. Treat bracketed text as details for independent personalization, not words to read aloud.

Standing requirement confirmed November 10, 2026: include a reviewed interview guide in every future application package, alongside the tailored resume and cover letter. The reviewed CareerSwift guide demonstrates the expected quality. Check relevance, natural question wording, evidence accuracy and useful STAR detail before delivery; do not treat an unreviewed automatic output as finished. Existing applications need not be backfilled unless requested.

For every new job, analyze responsibilities and required/preferred competencies using the existing job analysis. Generate `Applications/<job>/interview-prep.md` alongside the final resume and cover letter. The reusable library is `config/interview-questions.yaml`; it covers ten categories. The offline generator provides 10–13 common and job-specific prompts with source-linked candidate examples, priorities, STAR prompts and documentation gaps.

Before finalizing, review generated matches against the full profile, experience library, specific role references, project evidence and voice guide. Refine question wording and STAR outlines to the role. A lexical match is only a candidate example: distinguish transferable capability from direct experience. Prefer explicit duties and required competencies over boilerplate; preserve preferred status. Do not invent outcomes or interpret missing documentation as a lack of experience. Label common practice prompts and job-description predictions separately. Actual employer questions require credible cited evidence; otherwise make no such claim.

For each question, check competency, relevance, experience, talking points, STAR where useful, priority and missing details. Retain authority limits, shared outcomes, simulation labels and proposals. In particular, City Year movie-night outcomes are unverified; TSA final certification required supervisor approval; PGBA training was informal; Census work was collection rather than formal analysis. The generator deliberately leaves episode-specific tasks/results open unless supported; the assistant should fill only facts demonstrably belonging to that same episode.

## Document-only workflow

Read the job, profile, experience references and voice preferences; produce the Markdown document alongside the tailored resume and cover letter. The user reviews, personalizes and rehearses independently. Do not create or initiate an interactive mock interview, quiz, coaching interface, practice mode, answer-scoring system or practice-progress tracker. Preserve existing preparation sections and personal edits. A missing fact should become a clearly marked placeholder, not a mandatory question that blocks document generation.

The `interview-prep` CLI generates documents only. Background updates do not automatically alter old resumes or cover letters. Updating a guide adds missing answers while preserving existing notes and edited answers.
