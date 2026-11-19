import json, sys, html, unicodedata
from pathlib import Path
from pypdf import PdfReader
from tailor_resume import tailor
from render_pdf import write_html, render_pdf
from validate_resume import validate, write_hyperlink_report

root = Path(__file__).resolve().parents[1]
folder = root / 'Applications/msci-data-transformation-intern'
generated = root / 'Applications/company-name-msci-data-transformation-intern'
if generated.exists() and not folder.exists():
    generated.rename(folder)
agent = folder / '_agent'
agent.mkdir(parents=True, exist_ok=True)
master = root / 'data/master_resume.json'
job = (root / 'jobs/msci-data-transformation-intern.md').read_text(encoding='utf-8')
summary = ('Problem-solver and clear communicator with experience investigating healthcare claims discrepancies, maintaining training records, and coordinating team activities. '
           'Currently pursuing a B.S. in Data Analytics while independently developing analytical projects, including spreadsheet modeling to evaluate staffing needs. '
           'Uses Excel pivot tables, lookup formulas, and charts alongside AI-assisted research and presentation skills to organize information, explain findings, and support operational decisions.')
d = tailor(json.loads(master.read_text(encoding='utf-8')), job, max_projects=3, headline='Data Transformation Intern', summary=summary)
d['skills'] = {
    'Strengths': ['Problem Solving', 'Communication', 'Attention To Detail', 'Organization'],
    'Tools/Languages': ['Excel', 'Google Sheets', 'PowerPoint', 'Claude', 'n8n'],
    'Data Management': ['Data Validation', 'Spreadsheet Analysis', 'Reporting', 'Process Improvement', 'Documentation'],
    'Software/Platforms': ['Microsoft 365', 'Google Workspace', 'Microsoft Teams', 'Microsoft Outlook', 'Gmail API']}
titles = ['Amazon Operations Strategy & People Analytics Project', 'Staffing Model Project', 'Workflow Automation Project']
bullets = [
 ['Analyzed public employee feedback to identify recurring burnout, workload, and communication concerns; used Claude to identify themes and summarize supplied data.', 'Recommended staggered 5-10 minute recovery periods while maintaining workflow coverage as a proposed pilot intervention.', 'Developed a five-slide stakeholder presentation outlining the problem, proposed pilot, implementation, and evaluation of potential workforce and operational impact.'],
 ['Built a Google Sheets staffing simulation using nearly 5,000 orders across 65 operating hours, translating demand and average handle time into workload and staffing requirements.', 'Compared requirements with a five-person baseline, identifying capacity gaps in 52 of 65 modeled hours (80%).', 'Developed an alternative staffing scenario to show how coverage could better match changing demand.'],
 ['Built an n8n workflow that converts form submissions into pre-generated Gmail follow-up drafts.', 'Connected form inputs to Gmail API actions using trigger-based automation, removing manual steps and standardizing draft output.']]
for p in d['featured_projects']:
    p['included'] = p['title'] in titles
    if p['included']:
        i = titles.index(p['title'])
        p['bullets'] = bullets[i]
        p['context'] = ['Case study / proposed pilot intervention', 'Simulation / spreadsheet model', 'Extern guided project'][i]
        if i == 0:
            p['tools'] = ['Research', 'Claude', 'Presentation Storytelling']
d['featured_projects'].sort(key=lambda p: titles.index(p['title']) if p['included'] else 99)
experience = {
 'Claims Processor': ['Identified and escalated a recurring deferral-code pattern on otherwise valid claims; the subsequent management investigation and system correction reduced deferred claims by about 20%.', 'Reviewed 200+ healthcare claims daily, checking eligibility, claim information, and policy requirements in a high-volume remote workflow.', 'Investigated unfamiliar processing codes and inconsistent information, verified pricing and Other Health Insurance calculations, and resolved issues within assigned authority or escalated for review.', 'Provided informal hands-on guidance to new and existing coworkers, explaining complex claims procedures and processing decisions.'],
 'Transportation Security Officer': ['Maintained trainee progress records and communicated performance reports to training personnel, supporting readiness reviews and required supervisory approvals.', 'Coordinated practical instruction and assessment schedules around operational needs and personnel availability.', 'Coordinated checkpoint staffing rotations with supervisors and leads; recommended and helped organize moves to an available lane during equipment disruptions.', 'Demonstrated approved procedures and gave trainees feedback, identifying areas needing additional practice under established SOPs.'],
 'AmeriCorps Member': ['Tracked academic, behavioral, and attendance data for 35+ students to identify patterns and guide targeted support.', 'Coordinated instructional rotations with corps members and planned daily activities with an assigned teacher, adjusting priorities to classroom needs.', 'Developed an event concept and adapted it to a virtual school community movie night when COVID restrictions prevented the planned sporting event.', 'Coordinated revised event scheduling and logistics, delegated flyer creation and event-information distribution, and communicated plans to collaborators.'],
 'Enumerator': ['Collected and verified household information through resident and authorized proxy interviews under established Census procedures.', 'Resolved missing or inconsistent responses and recorded confidential information and field observations using a government-issued collection system.', "Managed assigned field visits independently and adapted communication to address residents' questions and concerns."]}
for e in d['professional_experience']:
    if e['role'] in experience:
        e['bullets'] = experience[e['role']]
source = agent / 'resume.json'
source.write_text(json.dumps(d, indent=2), encoding='utf-8')
rendered = write_html(source, root/'templates/resume.html', root/'templates/resume.css', agent/'resume.html')
pdf = folder/'final-resume.pdf'
render_pdf(rendered, pdf)
errors = validate(master, source, rendered, pdf)
assert not errors, errors
write_hyperlink_report(master, source, agent/'hyperlink-report.json', rendered)
reader = PdfReader(pdf)
assert summary in unicodedata.normalize('NFKC', ' '.join(' '.join(p.extract_text().split()) for p in reader.pages))
letter = '''Dear MSCI Hiring Team,

I am excited to apply for the Data Transformation internship. I am pursuing a B.S. in Data Analytics at Western Governors University, building on professional experience in healthcare claims, transportation operations, and community service. I enjoy investigating information that does not add up and making it easier for others to understand what needs attention. The opportunity to support reporting and decision-making in MSCI's Data organization connects those interests with the analytical work I am developing.

At PGBA, I noticed a recurring deferral-code pattern on otherwise valid claims and escalated it for review. Management's subsequent investigation and system correction reduced deferred claims by about 20%. That experience reinforced the value of looking beyond an individual case, explaining what I noticed, and bringing an issue to the people who could address it. At the Department of Homeland Security, I also maintained trainee progress records and communicated performance information to training personnel, supporting readiness reviews while keeping final approvals with supervisors. These experiences would help me approach MSCI's operational records and reporting with care and follow-through.

My project work is helping me connect that operational perspective with analysis and communication. In an independent staffing simulation, I used Google Sheets to translate demand into staffing requirements and compare coverage scenarios. In a separate operations case study, I used Claude to identify themes in supplied employee feedback and developed a five-slide presentation explaining a proposed pilot and how its impact could be evaluated. I have also built a guided n8n workflow that turns form submissions into Gmail follow-up drafts. Each project has given me practice organizing information around a practical question and explaining what the evidence supports.

I would welcome the opportunity to bring that approach to MSCI's reporting, presentation materials, and process improvement work while learning from the Data Transformation Officer and the broader team.

Thank you for your consideration,
Kanasia Moore'''
(agent/'cover-letter.md').write_text(letter, encoding='utf-8')
letter_html = agent/'cover-letter.html'
letter_html.write_text('<html><head><meta charset="utf-8"><style>@page{size:Letter;margin:.8in}body{font-family:Calibri,Arial,sans-serif;font-size:11pt;line-height:1.35}p{margin:0 0 14px}</style></head><body>' + ''.join('<p>'+html.escape(p).replace('\n','<br>')+'</p>' for p in letter.split('\n\n')) + '</body></html>', encoding='utf-8')
render_pdf(letter_html, folder/'final-cover-letter.pdf')
for p in [folder/'interview-prep.md', folder/'research-brief.md']:
    if p.exists():
        text = p.read_text(encoding='utf-8').replace('Company Name', 'MSCI').replace('Msci Data Transformation Intern', 'Data Transformation Intern')
        p.write_text(text, encoding='utf-8')
print('Resume and cover letter generated; summary, PDF, and hyperlinks verified. Resume pages:', len(reader.pages))
