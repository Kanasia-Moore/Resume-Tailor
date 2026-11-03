"""Regression checks for the reference, project selection, and enforced layout."""
import json
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from parse_resume_to_json import build_master_resume
from render_pdf import render_html
from tailor_resume import SECTION_ORDER, tailor
from validate_resume import validate

ROOT = Path(__file__).resolve().parents[1]


class ResumePipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.master_path = ROOT / 'data/master_resume.json'
        cls.master = json.loads(cls.master_path.read_text(encoding='utf-8'))

    def test_reference_roundtrip_preserves_current_content(self):
        rebuilt = build_master_resume(ROOT / 'data/original_resume.pdf', ROOT / 'data/master_resume.yaml', self.master)
        for field in ['headline', 'professional_summary', 'skills', 'professional_experience', 'education', 'certifications', 'links']:
            self.assertEqual(self.master[field], rebuilt[field], field)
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
        data['section_order'] = ['skills', 'featured_projects', 'professional_experience', 'education']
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
        headings = ['Featured Projects', 'Technical Skills', 'Professional Experience', 'Education']
        positions = [rendered.index(f'<h2>{heading}</h2>') for heading in headings]
        self.assertEqual(sorted(positions), positions)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'resume.json'
            html = Path(temp) / 'resume.html'
            path.write_text(json.dumps(data), encoding='utf-8')
            html.write_text(rendered, encoding='utf-8')
            self.assertEqual([], validate(self.master_path, path, html))

    def test_target_positioning_preserves_verified_facts(self):
        data = tailor(self.master, 'operations', headline='U.S. Operations Intern', summary=self.master['professional_summary'])
        self.assertEqual('U.S. Operations Intern', data['headline'])
        self.assertEqual(self.master['professional_experience'], data['professional_experience'])
        self.assertEqual(self.master['education'], data['education'])
        self.assertEqual(self.master['links'], data['links'])


if __name__ == '__main__':
    unittest.main()
