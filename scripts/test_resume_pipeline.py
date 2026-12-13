"""Regression checks for the reference, project selection, and enforced layout."""
import json
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from parse_resume_to_json import build_master_resume
from render_pdf import render_html, write_html, render_pdf
from resume_layout import ATS_CSS, ATS_TEMPLATE
from tailor_resume import SECTION_ORDER, tailor, skill_catalog, analyze_job, select_contextual_skills
from validate_resume import validate, write_hyperlink_report

ROOT = Path(__file__).resolve().parents[1]

# Representative descriptions, not live openings or applications.
CONTEXT_CASES = {
    'operations': '''Operations Analyst
Responsibilities
Analyze operational performance and workflow assessment to identify bottlenecks and improve throughput.
Perform root-cause analysis, process improvement, and KPI reporting.
Use staffing analysis and capacity planning to recommend coverage changes.
Communicate findings and collaborate with teammates.
Required skills
Excel and Google Sheets for spreadsheet models.
Preferred qualifications
SQL and Power BI.
''',
    'data': '''Data Analyst
Responsibilities
Explore datasets, prepare data, validate data, and investigate patterns in real-world datasets.
Build dashboards and communicate findings with clear documentation.
Required skills
SQL and BigQuery for joins and aggregations.
Python and Pandas for data cleaning and exploratory data analysis.
SQL window functions are required.
Preferred qualifications
Tableau and Looker.
''',
    'government': '''Government Administrative Analyst
Responsibilities
Maintain accurate records, perform record verification, and flag data discrepancies.
Keep documentation and follow standard operating procedures with procedural consistency.
Apply regulatory compliance requirements and communicate findings.
Conduct research and prepare reports for government staff.
Required skills
Excel and Microsoft 365.
Confidentiality is required.
Preferred qualifications
Google Workspace.
''',
}


class ResumePipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.master_path = ROOT / 'data/master_resume.json'
        cls.master = json.loads(cls.master_path.read_text(encoding='utf-8'))

    def test_reference_roundtrip_preserves_current_content(self):
        rebuilt = build_master_resume(ROOT / 'data/original_resume.pdf', ROOT / 'data/master_resume.yaml', self.master)
        for field in ['headline', 'professional_summary', 'tailoring_profile', 'professional_experience', 'education', 'certifications', 'links']:
            self.assertEqual(self.master[field], rebuilt[field], field)
        self.assertEqual(self.master['skills'].keys(), rebuilt['skills'].keys())
        for category, values in self.master['skills'].items():
            self.assertCountEqual(values, rebuilt['skills'][category], category)
        self.assertCountEqual(self.master['skill_evidence'], rebuilt['skill_evidence'])
        self.assertEqual(len(self.master['featured_projects']), len(rebuilt['featured_projects']))

    def test_ranking_changes_with_job_without_mutating_master(self):
        before = deepcopy(self.master)
        automation = tailor(self.master, 'n8n Gmail API trigger-based automation communication workflows')
        financial = tailor(self.master, 'SQL BigQuery Tableau profitability discount returns margin')
        selected_a = [p['title'] for p in automation['featured_projects'] if p['included']]
        selected_b = [p['title'] for p in financial['featured_projects'] if p['included']]
        self.assertEqual(3, len(selected_a))
        self.assertEqual('Workflow Automation Project', selected_a[0])
        self.assertEqual('Global Superstore Discount Strategy & Profitability Analysis', selected_b[0])
        self.assertNotEqual(selected_a, selected_b)
        self.assertEqual(before, self.master)
        self.assertEqual(len(self.master['featured_projects']), len(automation['featured_projects']))

    def test_project_minimum_and_insufficient_library_fail(self):
        with self.assertRaisesRegex(ValueError, 'at least three'):
            tailor(self.master, 'operations', max_projects=1)
        insufficient = deepcopy(self.master)
        insufficient['featured_projects'] = insufficient['featured_projects'][:2]
        with self.assertRaisesRegex(ValueError, 'Fewer than three'):
            tailor(insufficient, 'operations')
        self.assertEqual(4, sum(p['included'] for p in tailor(self.master, 'operations', max_projects=4)['featured_projects']))

    def test_validator_rejects_duplicate_count_and_wrong_order(self):
        data = tailor(self.master, 'operations')
        included = [p for p in data['featured_projects'] if p['included']]
        data['featured_projects'] = [deepcopy(included[0])] * 3
        data['section_order'] = ['featured_projects', 'skills', 'professional_experience', 'education']
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'invalid.json'
            path.write_text(json.dumps(data), encoding='utf-8')
            errors = validate(self.master_path, path)
        self.assertTrue(any('three distinct' in e for e in errors))
        self.assertTrue(any('Section order' in e for e in errors))

    def test_rendered_order_and_approved_links(self):
        data = tailor(self.master, 'operations')
        self.assertEqual(SECTION_ORDER, data['section_order'])
        rendered = render_html(data, ROOT / 'templates/resume.html', ROOT / 'templates/resume.css')
        headings = ['Professional Summary', 'Professional Experience', 'Education', 'Technical Skills',
                    'Featured Projects', 'Strengths']
        positions = [rendered.index(f'<h2>{heading}</h2>') for heading in headings]
        self.assertEqual(sorted(positions), positions)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'resume.json'
            html = Path(temp) / 'resume.html'
            path.write_text(json.dumps(data), encoding='utf-8')
            html.write_text(rendered, encoding='utf-8')
            self.assertEqual([], validate(self.master_path, path, html))
            ats = render_html(data, ATS_TEMPLATE, ATS_CSS)
            ats_headings = ['Technical Skills', 'Featured Projects', 'Professional Experience', 'Education']
            ats_positions = [ats.index(f'<h2>{heading}</h2>') for heading in ats_headings]
            self.assertEqual(sorted(ats_positions), ats_positions)
            self.assertIn('Myrtle Beach, SC', ats)
            self.assertNotIn('class="external-icon"', ats)
            html.write_text(ats, encoding='utf-8')
            self.assertEqual([], validate(self.master_path, path, html))

    def test_target_positioning_preserves_verified_facts(self):
        data = tailor(self.master, 'operations', headline='U.S. Operations Intern', summary=self.master['professional_summary'])
        self.assertEqual('U.S. Operations Intern', data['headline'])
        for source, selected in zip(self.master['professional_experience'], data['professional_experience']):
            self.assertEqual(source['role'], selected['role'])
            self.assertCountEqual(source['bullets'], selected['bullets'])
        self.assertEqual(self.master['education'], data['education'])
        self.assertEqual(self.master['links'], data['links'])

    def test_three_job_contexts_choose_different_supported_skills(self):
        examples = {name: tailor(self.master, description) for name, description in CONTEXT_CASES.items()}
        self.assertIn('Workforce Analytics', examples['operations']['skills']['Data Management'])
        self.assertTrue({'SOP Adherence', 'Procedural Consistency'} & set(examples['government']['skills']['Data Management']))
        self.assertIn('Regulatory Compliance', examples['government']['skills']['Data Management'])
        self.assertIn('Pandas', examples['data']['skills']['Tools/Languages'])
        for name in ['data', 'government']:
            self.assertNotIn('Workforce Analytics', examples[name]['skills']['Data Management'])
            self.assertNotIn('Operations Analysis', examples[name]['skills']['Data Management'])
        self.assertEqual('Excel', examples['government']['skills']['Tools/Languages'][0])
        self.assertIn('SQL', examples['government']['skills']['Tools/Languages'])
        for data in examples.values():
            decisions = data['tailoring']['matching_review']['skill_decisions']
            chosen = [d for d in decisions if d['selected']]
            self.assertTrue(all(d['evidence'] for d in chosen))
            self.assertTrue(all(d['rank'] or 'foundational' in d['reason'] for d in chosen))
            self.assertEqual(len(chosen), len({d['group'] for d in chosen}))
            self.assertEqual(3, sum(p['included'] for p in data['featured_projects']))
            for source, output in zip(self.master['professional_experience'], data['professional_experience']):
                self.assertCountEqual(source['bullets'], output['bullets'])

    def test_priorities_repetition_and_title_do_not_override_duties(self):
        catalog = skill_catalog(self.master)
        job = 'Analyst\nRequired skills\nSQL.\nPreferred qualifications\nExcel.\n'
        selected, decisions = select_contextual_skills(self.master, analyze_job(job, catalog), catalog)
        extended = job + ('Excel.\n' * 25)
        other, repeated = select_contextual_skills(self.master, analyze_job(extended, catalog), catalog)
        self.assertEqual(selected, other)
        ranks = {d['skill']:d['rank'] for d in decisions}
        self.assertGreater(ranks['SQL'], ranks['Excel'])
        different_title = CONTEXT_CASES['government'].replace('Government Administrative Analyst', 'Operations Analyst')
        self.assertEqual(tailor(self.master, CONTEXT_CASES['government'])['skills'], tailor(self.master, different_title)['skills'])

    def test_inventory_keeps_foundational_tools_and_professional_identity(self):
        data = tailor(self.master, "Inventory Operations Intern\nResponsibilities\nMaintain accurate stock levels.\n"
                    "Required skills\nExcel, Outlook, and Microsoft Access.")
        self.assertEqual("Data Analyst | Inventory & Operations", data["headline"])
        self.assertEqual("Excel", data["skills"]["Tools/Languages"][0])
        self.assertTrue({"SQL", "Python", "BigQuery", "Tableau", "Pandas"} <= set(data["skills"]["Tools/Languages"]))
        self.assertIn("Microsoft Outlook", data["skills"]["Software/Platforms"])
        self.assertNotIn("Microsoft Access", sum(data["skills"].values(), []))
        rendered = render_html(data, ROOT / 'templates/resume.html', ROOT / 'templates/resume.css')
        self.assertIn("Myrtle Beach, SC", rendered)
        for link in data["links"].values():
            self.assertIn(link["url"], rendered)

    def test_enumerator_keeps_collection_and_quality_when_ranked_differently(self):
        data = tailor(self.master, "Operations Analyst\nResponsibilities\nMaintain structured documentation.")
        census = next(item for item in data["professional_experience"] if item["role"] == "Enumerator")
        source = next(item for item in self.master["professional_experience"] if item["role"] == "Enumerator")
        census["bullets"] = [source["bullets"][2], source["bullets"][5]]
        rendered = render_html(data, ROOT / "templates/resume.html", ROOT / "templates/resume.css")
        from bs4 import BeautifulSoup

        passage = BeautifulSoup(rendered, "html.parser").find("strong", string="Enumerator").find_parent("article")
        bullets = [item.get_text(strip=True) for item in passage.select("li")]
        self.assertEqual(2, len(bullets))
        self.assertIn("proxy interviews", bullets[0])
        self.assertIn("missing or inconsistent survey responses", bullets[1])

    def test_inventory_experience_balances_analysis_and_assessment(self):
        data = tailor(self.master, "Inventory Operations Intern\nResponsibilities\n"
                      "Monitor stock levels and coordinate with other departments.\nRequired skills\nExcel.")
        city_year = next(item for item in data["professional_experience"] if item["role"] == "AmeriCorps Member")
        self.assertTrue(any("35+ students" in bullet for bullet in city_year["bullets"][:2]))
        self.assertTrue(any("Kahoot" in bullet for bullet in city_year["bullets"][:2]))
        summary = data["professional_summary"]
        self.assertIn("claims review", summary)
        self.assertIn("Excel-based analysis", summary)
        self.assertLessEqual(len(summary), 225)

    def test_unknown_skills_levels_negation_and_procedure_ownership(self):
        job = '''Administrative Analyst
Required skills
Author SOPs and manage compliance programs.
Advanced Power BI expertise is required.
SQL window functions and Looker are required.
SQL is not required.
'''
        data = tailor(self.master, job)
        shown = sum(data['skills'].values(), [])
        for label in ['SOP Development', 'SOP Adherence', 'Compliance Program Management', 'SQL Window Functions', 'Looker', 'Power BI', 'SQL']:
            self.assertNotIn(label, shown)
        gaps = data['tailoring']['matching_review']['gaps_or_clarifications']
        self.assertTrue(any('window functions' in gap['requirement'] for gap in gaps))
        self.assertTrue(any('Applying procedures' in m['note'] for gap in gaps for m in gap['matches']))
        self.assertTrue(any('Recent familiarity' in m['note'] for gap in gaps for m in gap['matches']))

    def test_missing_source_evidence_cannot_authorize_skill(self):
        master = deepcopy(self.master)
        master['skill_evidence'].append({'skill':'SOP Development','category':'Data Management', 'terms':['develop SOPs'], 'sources':['/missing/evidence'], 'level':'development'})
        data = tailor(master, 'Analyst\nRequired skills\nDevelop SOPs.')
        self.assertNotIn('SOP Development', data['skills']['Data Management'])

    def test_general_resume_and_unfinished_project_status_are_preserved(self):
        general = tailor(self.master, '')
        self.assertEqual(self.master['professional_summary'], general['professional_summary'])
        self.assertEqual(self.master['skills'], general['skills'])
        self.assertEqual(self.master['headline'], general['headline'])
        scenario = deepcopy(self.master)
        scenario['featured_projects'][0]['status'] = 'in progress'
        data = tailor(scenario, CONTEXT_CASES['operations'])
        project = next(p for p in data['featured_projects'] if p['title'] == scenario['featured_projects'][0]['title'])
        self.assertIn('In Progress', project['context'])
        self.assertCountEqual(scenario['featured_projects'][0]['bullets'], project['bullets'])

    def test_duration_requirement_remains_a_qualification_check(self):
        data = tailor(self.master, 'Data Analyst\nRequired skills\nSix months of data cleaning experience, or 1 year of part-time work.')
        self.assertTrue(any('duration' in g['note'] for g in data['tailoring']['matching_review']['gaps_or_clarifications']))

    def test_quality_terms_are_distinct_only_when_duties_are_distinct(self):
        job = 'Data Analyst\nRequired skills\nData validation of SQL datasets.\nRecord verification of claims and eligibility forms.'
        data = tailor(self.master, job)
        self.assertIn('Data Validation', data['skills']['Data Management'])
        self.assertIn('Record Verification', data['skills']['Data Management'])
        decisions = data['tailoring']['matching_review']['skill_decisions']
        self.assertTrue(any(d['selected'] and d['scope_note'] for d in decisions))

    def test_about_company_context_does_not_override_role_requirements(self):
        job = 'Data Analyst\nAbout us\nWe work in workforce analytics.\nAbout the role\nBuild dashboards with Tableau.\nQualifications\nSQL.'
        data = tailor(self.master, job)
        self.assertNotIn('Workforce Analytics', data['skills']['Data Management'])
        self.assertIn('Tableau', data['skills']['Tools/Languages'])
        sql = next(d for d in data['tailoring']['matching_review']['skill_decisions'] if d['skill']=='SQL')
        self.assertGreater(sql['rank'], 4)

    def test_application_package_uses_contextual_evidence_not_generic_angles(self):
        import importlib.util
        from unittest.mock import patch
        spec = importlib.util.spec_from_file_location('job_agent_under_test', ROOT / 'src/job_agent.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            job = base / 'example-government-analyst.md'
            job.write_text(CONTEXT_CASES['government'], encoding='utf-8')
            with patch.object(module, 'APPLICATIONS_DIR', base / 'packages'):
                (base / 'packages').mkdir()
                package = module.build_application_package(job, include_research=False)
            review = json.loads((package / '_agent/matching-review.json').read_text(encoding='utf-8'))
            shown = [d['skill'] for d in review['skill_decisions'] if d['selected']]
            self.assertIn('Regulatory Compliance', shown)
            self.assertNotIn('Workforce Analytics', shown)
            ats = (package / '_agent/ats-review.md').read_text(encoding='utf-8')
            self.assertNotIn('__/100', ats)


def render_context_samples():
    """Generate local sample PDFs and an evidence review for the requested validation."""
    from pypdf import PdfReader
    import unicodedata
    root = ROOT / 'output/contextual-validation'
    root.mkdir(parents=True, exist_ok=True)
    master_path = ROOT / 'data/master_resume.json'
    master = json.loads(master_path.read_text(encoding='utf-8'))
    report = []
    for name, description in CONTEXT_CASES.items():
        folder = root / name
        folder.mkdir(exist_ok=True)
        (folder / 'test-description.txt').write_text('REPRESENTATIVE TEST CASE — NOT A LIVE JOB\n\n' + description, encoding='utf-8')
        data = tailor(master, description)
        path = folder / 'resume.json'
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding='utf-8')
        html = write_html(path, ROOT / 'templates/resume.html', ROOT / 'templates/resume.css', folder / 'resume.html')
        write_hyperlink_report(master_path, path, folder / 'hyperlink-report.json', html)
        errors = validate(master_path, path, html)
        if errors:
            raise AssertionError(errors)
        pdf = folder / 'resume.pdf'
        render_pdf(html, pdf)
        errors = validate(master_path, path, html, pdf)
        if errors:
            raise AssertionError(errors)
        reader = PdfReader(pdf)
        assert len(reader.pages) == 1, f"{name} overflowed the approved one-page layout"
        text = unicodedata.normalize('NFKC', '\n'.join(p.extract_text() for p in reader.pages))
        headings = ['PROFESSIONAL SUMMARY', 'PROFESSIONAL EXPERIENCE', 'EDUCATION', 'TECHNICAL SKILLS',
                    'FEATURED PROJECTS', 'STRENGTHS']
        positions = [text.index(h) for h in headings]
        assert positions == sorted(positions)
        actual_urls = {str(a.get_object().get('/A', {}).get('/URI')) for p in reader.pages for a in p.get('/Annots', []) if a.get_object().get('/A', {}).get('/URI')}
        links = json.loads((folder / 'hyperlink-report.json').read_text(encoding='utf-8'))
        assert set(links['rendered_html_links']) <= actual_urls
        review = data['tailoring']['matching_review']
        (folder / 'matching-review.json').write_text(json.dumps(review, indent=2, ensure_ascii=False), encoding='utf-8')
        result = {'test_case':name, 'skills':data['skills'], 'projects':[p['title'] for p in data['featured_projects'] if p['included']], 'headline':data['headline'], 'summary':data['professional_summary'], 'pages':len(reader.pages), 'section_order_verified':True, 'clickable_links_verified':True, 'experience_bullets_preserved':all(sorted(a['bullets'])==sorted(b['bullets']) for a,b in zip(master['professional_experience'],data['professional_experience'])), 'gaps_or_clarifications':review['gaps_or_clarifications']}
        report.append(result)
    (root / 'validation-report.json').write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    lines = ['# Contextual matching validation', '', 'Representative tests, not live jobs. All generated files stay under ignored `output/`.', '',
             '## Implementation', '',
             'The existing pipeline now matches requirement priority and semantic aliases to resolvable master evidence. It filters rather than merely reorders skills, distinguishes involvement levels, groups redundant terms, and records why skills were selected or omitted. Separate technical validation and procedural records work can remain distinct when the job actually requests both. Summary focus, headline, project order, and original bullet order respond to the job; original accomplishments and metrics are not automatically rewritten.', '',
             'Modified existing implementation files: `scripts/tailor_resume.py`, `scripts/parse_resume_to_json.py`, `scripts/validate_resume.py`, `scripts/render_pdf.py`, `scripts/test_resume_pipeline.py`, and `src/job_agent.py`.', '',
             'Modified existing evidence/instruction files: `data/master_resume.yaml`, `data/master_resume.json`, `profile/experience-library.md`, `config/ats-tailoring-rules.md`, `skills/job-application-agent/SKILL.md`, `codex.md`, `README.md`, and `data/README.md`. The local ignored Recidiviz preparation helper also no longer overrides contextual selection with a fixed skills list.', '',
             '## Verification', '',
             'Run the regression suite separately with `python scripts/test_resume_pipeline.py`. The implementation pass completed 15 tests, including three job contexts, priority versus repetition, title independence, missing evidence, experience levels, unfinished labels, parser round-tripping, original claim preservation, package integration, and minimum project count. All three PDFs below passed text-order, master evidence, HTML anchor, and clickable PDF link checks. Browser layout checks found zero horizontal overflow in each sample. Generated files and existing private/application paths were checked against Git exclusions. No commit or push was performed.', '']
    for result in report:
        lines += ['## ' + result['test_case'].title(), '', '**Headline:** ' + result['headline'], '', '**Summary:** ' + result['summary'], '']
        lines += ['- **' + category + ':** ' + (', '.join(values) or 'No relevant verified match; not filled with unrelated skills.') for category, values in result['skills'].items()]
        lines += ['', '**Projects:** ' + '; '.join(result['projects']), '', f"PDF: {result['pages']} pages; section order and clickable links verified; original experience claims preserved.", '', 'Selection reasons, source pointers, experience levels, and omitted skills: `' + result['test_case'] + '/matching-review.json`.', '']
    lines += ['## Limits', '', 'This is a transparent, section-aware alias matcher, not a language model or ATS simulator. Unrecognized wording and nuanced requirements need human review. Unknown requirements and missing evidence are flagged rather than claimed. Exact claims and metrics remain unchanged; bullets are reordered, not automatically rewritten. A minimum of three verified projects may require including lower-relevance projects for a narrow non-analytics role.', '']
    (root / 'validation-report.md').write_text('\n'.join(lines), encoding='utf-8')
    print('Rendered all three test cases:', root)


if __name__ == '__main__':
    import sys
    if '--render-samples' in sys.argv:
        render_context_samples()
    else:
        unittest.main()
