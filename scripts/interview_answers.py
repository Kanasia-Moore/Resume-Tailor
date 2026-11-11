"""Add evidence-grounded answer drafts without rewriting preparation or personal notes."""
from __future__ import annotations

import argparse
import re
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
OLD_COACHING = (
    'Ask to practice this application. Use this guide and `profile/voice-and-answer-style.md`. Ask one question at a time and wait for the answer. Assess relevance, clarity, specificity and completeness; point out unsupported claims and missing STAR details. Give concise feedback and one focused follow-up or invite a retry. Do not supply scripted answers unless requested. Preserve natural wording and never invent outcomes.',
    'Say “Practice my CareerSwift interview.” Ask one question at a time and wait for your answer. Give concise feedback on relevance, clarity, specificity and completeness; use one follow-up or retry to improve STAR structure. Preserve your natural voice. Do not provide fully scripted answers unless explicitly requested.',
)


def document_only(text):
    """Replace only known generated coaching boilerplate; leave personal text untouched."""
    for old in OLD_COACHING:
        if old in text:
            text = text.replace(old, 'Review and personalize the suggested answers and rehearse independently. Bracketed details need your confirmation before use. This document does not require an interactive interview or track your progress.')
            text = text.replace('## Practice mode', '## Independent review')
    return text

QUESTION = re.compile(r'^###\s+\d+\.\s+(.+)$', re.M)
ANSWER = re.compile(r'^(?:\*\*Suggested Interview Answer\*\*:?|\*\*Suggested Interview Answer:\*\*|#{3,6}\s+Suggested Interview Answer)\s*$', re.M | re.I)
DETAILS = re.compile(r'^(?:\*\*Details[ -]to[ -]prepare:\*\*|#{3,6}\s+Details[ -]to[ -]prepare)', re.M | re.I)


def answer_key(question):
    q = question.lower()
    rules = [
        ('introduction', r'tell me about yourself'),
        ('motivation', r'why .*position|why .*company|why .*careerswift|what interests|why .*role'),
        ('training_coordination', r'coordinat.*training|training.*supervisor|assess readiness'),
        ('onboarding', r'onboarding|offboarding'),
        ('peer_training', r'help.*learn|complicated process|unfamiliar procedure|train|mentoring'),
        ('event', r'event|unexpected constraint|plans changed|change a plan'),
        ('confidentiality', r'confidential|protect.*information'),
        ('unknown_question', r'could not answer|cannot answer|couldn.t answer|when to escalate|unfamiliar issue'),
        ('prioritization', r'priorit|competing|deadlines|schedules|schedule change|people informed'),
        ('records', r'records accurate|incomplete|accuracy|check your work|information.*missing'),
        ('improvement', r'recurring|process issue|improve how|process improvement'),
        ('technical', r'\bsql\b|tableau|bigquery|data.*validat|validat.*data|data.*recommendation|dashboard'),
        ('tools', r'tools|hr system|spreadsheet|skills.*developing'),
        ('independent', r'independent'),
        ('difficult_interaction', r'conflict|reluctant|frustrated|difficult.*person'),
        ('introduction', r'previous experience prepare|transferable'),
    ]
    return next((key for key, pattern in rules if re.search(pattern, q)), None)


def suggested_answer(question, company, role, *, root=ROOT):
    path = root/'profile/interview-answer-examples.yaml'
    bank = yaml.safe_load(path.read_text(encoding='utf-8'))['answers'] if path.exists() else {}
    key = answer_key(question)
    entry = bank.get(key)
    if not entry or not all((root/source).is_file() for source in entry['sources']):
        return ('*Draft requiring additional personal details.*\n\n'
                'I would start by clarifying what is needed and which procedures or expectations apply. '
                '[Add a relevant example from your own experience, including the situation and your responsibility.] '
                '[Explain what you personally did and any documented outcome.] '
                'If this is a task I have not handled before, I would explain how I would learn it and when I would seek guidance, rather than claim experience I have not established.' )
    # These are reviewed examples, not an inference that the candidate has every job requirement.
    text = entry['text'].replace('{company}', company).replace('{role}', role)
    if key == 'tools' and not re.search(r'\bhr\b|people operations', question+' '+role, re.I):
        text = text.replace('HR system', 'system').replace('HR-system', 'system').replace('HRIS administration', 'production system administration')
    return (text+'\n\n*Answer evidence:* '+', '.join('`'+source+'`' for source in entry['sources'])+
            '. Review bracketed details before speaking; do not read placeholders aloud.')


def add_answers(text, company, role, *, root=ROOT):
    """Insert only; preserve every original character, including existing answers/notes."""
    starts = list(QUESTION.finditer(text))
    inserts = []
    newline = '\r\n' if '\r\n' in text else '\n'
    for n, match in enumerate(starts):
        end = starts[n+1].start() if n+1 < len(starts) else len(text)
        block = text[match.start():end]
        # Limit the last question to its section, excluding later guide sections.
        next_section = re.search(r'^##\s+', block, re.M)
        if next_section:
            block = block[:next_section.start()]
        if ANSWER.search(block):
            continue
        anchor = DETAILS.search(block)
        if not anchor:
            raise ValueError(f'Question lacks a details-to-prepare anchor; no file changed: {match.group(1)}')
        answer = suggested_answer(match.group(1),company,role,root=root)
        addition = '**Suggested Interview Answer**\n\n'+answer+'\n\n'
        inserts.append((match.start()+anchor.start(),addition.replace('\n',newline)))
    for offset, addition in reversed(inserts):
        text = text[:offset]+addition+text[offset:]
    return text


def identity(text):
    title = text.splitlines()[0].lstrip('# ').removeprefix('Interview preparation: ')
    company, separator, role = title.partition(' — ')
    if not separator:
        raise ValueError('Cannot identify employer/role from guide title; supply them explicitly.')
    return company, role.removesuffix(': Interview Preparation')


def upgrade_file(path, *, root=ROOT, company=None, role=None):
    path = Path(path)
    original = path.read_bytes()
    text = original.decode('utf-8')
    if company is None or role is None:
        company,role = identity(text)
    updated = document_only(add_answers(text,company,role,root=root)).encode('utf-8')
    if updated == original:
        return False
    backup = path.parent/'_agent'
    backup.mkdir(exist_ok=True)
    n=1
    while (backup/f'interview-prep-before-answers-{n}.md').exists():
        n+=1
    (backup/f'interview-prep-before-answers-{n}.md').write_bytes(original)
    path.write_bytes(updated)
    return True


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('guide',type=Path,nargs='?')
    parser.add_argument('--all',action='store_true',help='Add missing answers to all existing application guides; preserve notes.')
    args=parser.parse_args()
    if bool(args.guide) == args.all:
        parser.error('Provide one guide path or --all.')
    paths = sorted((ROOT/'Applications').glob('*/interview-prep.md')) if args.all else [args.guide]
    for path in paths:
        print(('Updated: ' if upgrade_file(path) else 'Already complete: ')+str(path))
