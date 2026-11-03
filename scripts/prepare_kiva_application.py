"""Regenerate the Kiva sample through the standard tailoring and PDF pipeline."""
import json
from pathlib import Path

from tailor_resume import tailor
from render_pdf import render_pdf, write_html
from validate_resume import validate, write_hyperlink_report

ROOT = Path(__file__).resolve().parents[1]


def main():
    folder = ROOT / 'Applications/kiva-us-operations-intern'
    agent = folder / '_agent'
    agent.mkdir(parents=True, exist_ok=True)
    master = ROOT / 'data/master_resume.json'
    data = tailor(json.loads(master.read_text(encoding='utf-8')),
                  (ROOT / 'jobs/kiva-us-operations-intern.md').read_text(encoding='utf-8'))
    data['headline'] = 'U.S. Operations Intern'
    data['professional_summary'] = (
        'Data Analytics undergraduate at Western Governors University with professional experience in claims review, '
        'transportation operations, and community service. Combines data validation, process improvement, training, '
        'and communication with practical projects in workflow automation, operations analysis, and workforce planning. '
        'Ready to contribute careful review and analytical problem-solving to Kiva while learning borrower support and microfinance operations.'
    )
    tailored = agent / 'tailored-resume.json'
    tailored.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding='utf-8')
    (ROOT / 'data/tailored_resume.json').write_text(tailored.read_text(encoding='utf-8'), encoding='utf-8')
    report = agent / 'hyperlink-report.json'
    write_hyperlink_report(master, tailored, report)
    errors = validate(master, tailored)
    if errors:
        raise ValueError(errors)
    rendered = write_html(tailored, ROOT / 'templates/resume.html', ROOT / 'templates/resume.css', agent / 'resume.html')
    write_hyperlink_report(master, tailored, report, rendered)
    errors = validate(master, tailored, rendered)
    if errors:
        raise ValueError(errors)
    render_pdf(rendered, folder / 'final-resume.pdf')
    errors = validate(master, tailored, rendered, folder / 'final-resume.pdf')
    if errors:
        raise ValueError(errors)
    output = ROOT / 'output'
    output.mkdir(exist_ok=True)
    write_hyperlink_report(master, tailored, output / 'hyperlink_report.json', rendered)
    print('Prepared:', folder / 'final-resume.pdf')
    print('Selected projects:', [p['title'] for p in data['featured_projects'] if p['included']])


if __name__ == '__main__':
    main()
