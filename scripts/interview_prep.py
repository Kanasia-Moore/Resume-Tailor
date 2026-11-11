"""Offline, evidence-linked interview preparation; never invents employer questions."""
from __future__ import annotations

import json
import re
from pathlib import Path
import yaml
from tailor_resume import analyze_job, skill_catalog
from interview_answers import add_answers, upgrade_file

ROOT = Path(__file__).resolve().parents[1]
STOP = set('the and with for from that this your you have how what work role experience support about would could into'.split())


def words(text):
    tokens = set(re.findall(r'[a-z]{3,}', text.lower())) - STOP
    groups = [
        {'communication','communicated','communicating','communicate','explained','explaining'},
        {'organization','organizational','organized','organizing','organize'},
        {'schedule','schedules','scheduling','availability'},
        {'prioritize','priorities','prioritizing','prioritization','deadlines'},
        {'training','onboarding','trainees','instruction'},
        {'spreadsheets','spreadsheet','excel','sheets'},
        {'independent','independently'},
        {'tasks','task','responsibilities'},
    ]
    for n,group in enumerate(groups):
        if tokens & group:
            tokens -= group
            tokens.add(f'concept{n}')
    return tokens


def evidence(root):
    """Prefer profile evidence; retain source lines and structured master fallback."""
    records = []
    files = [root/'profile/experience-library.md', root/'profile/profile.md']
    files += sorted((root/'projects').glob('*.md'))
    for path in files:
        if not path.exists():
            continue
        heading = path.stem
        for number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
            if line.startswith('## '):
                heading = line.lstrip('# ')
            value = line.removeprefix('- ').strip()
            if not line.startswith('- ') or len(value) < 40 or value.endswith(':'):
                continue
            # Questions, placeholders, instructions and uncertainty are not achievements.
            if re.search(r'\?|unverified|unconfirmed|do not|not claim|not infer|unknown|to confirm|not specified|supersed|not provided|not establish|not explicitly confirmed|user wants|user specifically|onboarding experience is specifically|^(Task|Situation|Themes|Result):', value, re.I):
                continue
            records.append((heading, value, f'{path.relative_to(root).as_posix()}:{number}'))
    master_path = root/'data/master_resume.json'
    master = json.loads(master_path.read_text(encoding='utf-8'))
    for category, values in master.get('skills', {}).items():
        records.append(('Verified '+category, 'Documented tools or skills: '+', '.join(values), f'data/master_resume.json#/skills/{category.replace("/", "~1")}'))
    for section in ['professional_experience', 'featured_projects']:
        for i, entry in enumerate(master.get(section, [])):
            if entry.get('selection_eligible') is False:
                continue
            label = entry.get('organization', entry.get('title', ''))
            for j, bullet in enumerate(entry.get('bullets', [])):
                records.append((label, bullet, f'data/master_resume.json#/{section}/{i}/bullets/{j}'))
    return master, records


def build_guide(job_text, company, role, *, root=ROOT):
    if not job_text.strip():
        raise ValueError('A nonempty job description is required.')
    master, records = evidence(root)
    # Exclude company marketing, benefits and application instructions from duties.
    job_lines = job_text.splitlines()
    headings = {'responsibilities', 'key responsibilities', 'requirements', 'qualifications', 'required skills', 'what we are looking for', 'nice to have', 'preferred qualifications', 'how you\'ll make an impact'}
    starts = [i for i,line in enumerate(job_lines) if line.strip('# :').lower() in headings]
    analyzed_text = job_text
    if starts:
        kept = []
        active = False
        for line in job_lines:
            heading = line.strip('# :').lower()
            if heading in headings:
                active = True
                line = 'Required skills' if heading == 'what we are looking for' else 'Preferred qualifications' if heading == 'nice to have' else line
            elif heading in {'compensation', 'benefits', 'what we offer', 'about us', 'about the company', 'how to apply'}:
                active = False
            if active:
                kept.append(line)
        analyzed_text = '\n'.join(kept)
    analysis = analyze_job(analyzed_text, skill_catalog(master))
    weights = {'required': 3, 'responsibility': 2, 'preferred': 1}
    requirements = [r for r in analysis['requirements'] if r['priority'] in weights]
    requirements.sort(key=lambda r: weights[r['priority']], reverse=True)
    # Keep distinct substantive source requirements, not repeated headers/URLs.
    selected = []
    for r in requirements:
        if len(r['text'].split()) >= 5 and not r['text'].startswith('http') and r['text'] not in [x['text'] for x in selected]:
            selected.append(r)
    library = yaml.safe_load((root/'config/interview-questions.yaml').read_text(encoding='utf-8'))['categories']
    story_path = root/'profile/interview-stories.yaml'
    stories = yaml.safe_load(story_path.read_text(encoding='utf-8'))['stories'] if story_path.exists() else []
    common = [(category, q[0], q[1]) for category, questions in library.items() for q in questions]
    ranked = sorted(common[2:], key=lambda q: len(words(q[2]) & words(analyzed_text)), reverse=True)
    prompts = [(c,q,t,'Common practice question', 'High' if len(words(t) & words(analyzed_text)) >= 2 else 'Medium', 'Reusable question; selected for this role.') for c,q,t in common[:2]+ranked[:5]]
    templates = [
        'What experience prepares you for this requirement: “{requirement}”?',
        'How would you approach “{requirement}” when information or instructions are incomplete?',
        'What checks would you use to perform “{requirement}” accurately?',
        'Describe a relevant example, or your proposed approach, for “{requirement}”.',
        'How would you coordinate with others to deliver on “{requirement}”?',
        'What would you need to learn to meet “{requirement}”, and how would you get started?',
    ]
    for n,r in enumerate(selected[:6]):
        requirement = r['text'].lower()
        question = templates[n].format(requirement=r['text'])
        if 'onboarding' in requirement or 'offboarding' in requirement:
            question = 'Which parts of employee onboarding have you supported, and how would you learn the unfamiliar onboarding or offboarding steps?'
        elif 'time-management' in requirement:
            question = 'How would you organize competing employee requests, meetings and deadlines, and what past example shows your approach?'
        elif 'priorities' in requirement:
            question = 'Tell me how you work independently while keeping others informed and recognizing when to ask for help.'
        elif 'communication' in requirement:
            question = 'How would you communicate a process or schedule change clearly to employees and managers?'
        elif 'confidential' in requirement:
            question = 'How have you handled confidential information, and what would you do if you were unsure who should have access?'
        elif 'tools' in requirement or 'spreadsheets' in requirement:
            question = 'Which spreadsheet and collaboration tools have you used, and how would you learn an unfamiliar HR system?'
        prompts.append(('Role-specific problem-solving', question, r['text'], 'Prediction based on the job description', 'High' if r['priority'] != 'preferred' else 'Medium', r['text']))
    # Sparse job descriptions still yield 10 questions without invented requirements.
    for c,q,t in ranked[5:]:
        if len(prompts) >= 10:
            break
        prompts.append((c,q,t,'Common practice question','Low','General preparation; sparse job description.'))
    lines = [f'# Interview preparation: {company} — {role}', '',
             'These are practice questions and job-description predictions, not verified employer interview questions. Missing documentation is not proof of missing experience.', '',
             '## Key responsibilities and competencies', '']
    lines += ['- '+r['text'] for r in selected[:6]] or ['- Job details are limited; clarify the main responsibilities.']
    lines += ['', '## Anticipated questions', '']
    gaps = []
    for i,(category,q,terms,kind,priority,reason) in enumerate(prompts,1):
        if category == 'General introductory questions':
            lines += [f'### {i}. {q}', '', '**Type:** Common practice question', '**Competency assessed:** Career narrative and motivation', '**Preparation priority:** High', f'**Job relevance:** Explain your fit for {role} at {company}.', '', '**Relevant experience and suggested talking points:**', '']
            if i == 1:
                lines += ['- '+master.get('professional_summary','Review your verified background.')+' (Source: `data/master_resume.json#/professional_summary`)', '- Choose one coordination, operational or project example that fits the key competencies above. Keep past professional experience distinct from developing technical skills.']
            else:
                lines += ['- Review your documented motivations in `profile/profile.md` (Motivation and Work Style) and choose what is genuinely relevant to this employer.', '- Connect one actual job responsibility to your interests. Confirm company-specific reasons in the application research brief; do not invent enthusiasm or employer facts.']
            lines += ['', '**STAR preparation:** Not needed for an introduction. Use a concise present/background/contribution structure in your own words.', '**Details to prepare:** Your personal reason for this specific role and the example you want to lead with.', '']
            gaps.append(f'- Q{i}: Choose your own role-specific emphasis and motivation; no scripted answer required.')
            continue
        story = max(stories, key=lambda s: len(words(terms) & words(s['terms'])), default=None)
        if story and len(words(terms) & words(story['terms'])) < 2:
            story = None
        query_words = words(terms+' '+q)
        scored = sorted([(sum(3 if w.startswith('concept') else 1 for w in query_words & words(b)), label,b,source) for label,b,source in records], key=lambda x:x[0],reverse=True)
        matches = []
        for score,label,b,source in scored:
            if score < 2 and not (score == 1 and any(w.startswith('concept') for w in query_words & words(b))):
                continue
            if b not in [x[1] for x in matches]:
                matches.append((label,b,source))
            if len(matches) == 2:
                break
        lines += [f'### {i}. {q}', '', f'**Type:** {kind}', f'**Competency assessed:** {category}; {terms}', f'**Preparation priority:** {priority}', f'**Job relevance:** {reason}', '', '**Relevant experience and suggested talking points:**', '']
        if story:
            lines.append(f"- **{story['name']}:** {story['action']} (Source: `{story['source']}`; preparation notes: `profile/interview-stories.yaml`)")
        for label,b,source in matches:
            lines.append(f'- **{label}:** {b} (Source: `{source}`)')
        if not matches and not story:
            lines.append('- No sufficiently specific documented example matched. Supply an example or describe your approach; do not claim past experience.')
        lines += ['', '**STAR preparation:**', '',
                  '- **Situation:** '+(story['situation'] if story else matches[0][0]+'; clarify the specific episode and circumstances.' if matches else 'Not yet documented for this question.'),
                  '- **Task:** '+(story['task'] if story else 'Explain your personal responsibility and authority; exact episode/goal may need clarification.'),
                  '- **Action:** '+(story['action'] if story else matches[0][1] if matches else 'Not yet documented; explain your proposed approach without claiming prior performance.'),
                  '- **Result:** '+(story['result'] if story else 'Outcome not yet documented for this episode. Use only a verified outcome; project recommendations and simulations are not measured workplace results.'),
                  '- For hypothetical or introductory questions, give a direct answer; STAR is optional. Do not present a hypothetical plan as a past achievement.', '',
                  '**Details to prepare:** Confirm the specific episode, tools, collaborators, personal actions and outcome; add metrics only if verified.', '']
        gaps.append(f'- Q{i}: '+(story['gaps'] if story else 'Provide a relevant example; none matched confidently.' if not matches else 'Confirm episode and outcome before turning responsibilities into a STAR story.'))
    lines += ['## Questions to ask the interviewer', '', '- What would successful performance look like in the first 90 days?', '- Which responsibilities need the most immediate attention?', '- Which tools and procedures would I learn, and what training is available?', '- How does this role coordinate with other teams and escalate issues?', '- How do you evaluate quality and progress in this role?', '', '## Readiness and documentation gaps', '']+gaps
    lines += ['', '## Independent review', '', 'Review and personalize the suggested answers, resolve bracketed details where possible, and rehearse independently. The document is prepared for your use; no interactive interview, scoring, or progress tracking is required.', '', '## Sources and maintenance', '', 'Personal examples come from `profile/experience-library.md`, `profile/profile.md`, project evidence and `data/master_resume.json`. Source matches are preparation candidates, not proof of every requirement. Read the full source and its authority limits. Preserve personal notes and edits when updating this guide.']
    return add_answers('\n'.join(lines)+'\n', company, role, root=root)


def write_guide(job_text, company, role, application_dir, *, root=ROOT, refresh=False):
    application_dir = Path(application_dir)
    path = application_dir/'interview-prep.md'
    if path.exists() and not refresh:
        upgrade_file(path, root=root, company=company, role=role)
        return path
    content = build_guide(job_text, company, role, root=root)
    application_dir.mkdir(parents=True, exist_ok=True)
    if path.exists():
        backup = application_dir/'_agent'
        backup.mkdir(exist_ok=True)
        n = 1
        while (backup/f'interview-prep-before-refresh-{n}.md').exists():
            n += 1
        (backup/f'interview-prep-before-refresh-{n}.md').write_bytes(path.read_bytes())
        # Preserve active personal edits; make regenerated content available for comparison.
        (backup/f'interview-prep-refresh-proposal-{n}.md').write_text(content, encoding='utf-8')
        upgrade_file(path, root=root, company=company, role=role)
        return path
    path.write_text(content, encoding='utf-8')
    return path
