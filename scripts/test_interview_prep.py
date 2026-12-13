import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import sys

from interview_prep import ROOT, build_guide, write_guide


class InterviewPrepTests(unittest.TestCase):
    def test_targeting_counts_and_evidence(self):
        ops = build_guide('Responsibilities\nCoordinate training schedules and document trainee readiness.\nMaintain accurate records and follow procedures.\nRequired skills\nClear communication and organization.','Example','Coordinator')
        data = build_guide('Responsibilities\nBuild Tableau dashboards using SQL and BigQuery.\nValidate data and present findings to stakeholders.','Example','Analyst')
        self.assertIn('training schedules', ops)
        self.assertIn('Tableau dashboards', data)
        self.assertNotEqual(ops,data)
        self.assertGreaterEqual(ops.count('### '),10)
        self.assertLessEqual(ops.count('### '),15)
        self.assertIn('profile/experience-library.md:',ops)
        self.assertIn('Prediction based on the job description',ops)
        self.assertIn('Outcome not yet documented',ops)

    def test_sparse_and_missing_evidence(self):
        guide = build_guide('Required skills\nOperate specialized quantum cryogenic equipment independently.','Example','Specialist')
        self.assertIn('No sufficiently specific documented example matched',guide)
        self.assertIn('not proof of missing experience',guide)
        self.assertEqual(guide.count('### '),10)
        with self.assertRaises(ValueError):
            build_guide('', 'Example','Role')

    def test_story_limits_and_boilerplate(self):
        text = 'Company marketing invented benefit.\nResponsibilities\nCoordinate event scheduling and logistics when COVID restrictions change plans.\nCoordinate training schedules and assessment readiness.\nCompensation\nEnjoy free meals and travel discounts.'
        guide = build_guide(text,'Example','Coordinator')
        self.assertNotIn('free meals',guide)
        self.assertNotIn('Company marketing',guide)
        self.assertIn('Outcome and attendance not yet documented',guide)
        self.assertIn('supervisory approval',guide)
        self.assertIn('Not needed for an introduction',guide)

    def test_careerswift_profile_prompts_are_not_evidence(self):
        guide = build_guide('Responsibilities\nSupport employee onboarding and offboarding processes and ensure required information is completed.\nRequired skills\nStrong organizational and time-management skills.\nClear and professional written and verbal communication.\nHigh attention to detail and ability to handle confidential information responsibly.\nComfortable working with spreadsheets, documents, and online HR tools.\nAbility to manage multiple tasks and priorities independently.', 'CareerSwift','People Operations Coordinator')
        self.assertNotIn('Any payer portals',guide)
        self.assertNotIn('Examples of accuracy or attention to detail:',guide)
        self.assertNotIn('User wants scheduling',guide)
        self.assertIn('Which spreadsheet and collaboration tools',guide)

    def test_preserves_notes_and_only_writes_guide(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            resume=folder/'final-resume.pdf'
            resume.write_bytes(b'unchanged')
            p=write_guide('Coordinate training schedules.','Example','Coordinator',folder)
            p.write_text('My practice notes',encoding='utf-8')
            write_guide('Different job','Example','Role',folder)
            self.assertEqual(p.read_text(),'My practice notes')
            write_guide('Different job','Example','Role',folder,refresh=True)
            self.assertEqual((folder/'_agent/interview-prep-before-refresh-1.md').read_text(),'My practice notes')
            self.assertEqual(p.read_text(),'My practice notes')
            self.assertTrue((folder/'_agent/interview-prep-refresh-proposal-1.md').exists())
            self.assertEqual(resume.read_bytes(),b'unchanged')

    def test_package_and_draft_integration(self):
        sys.path.insert(0,str(ROOT/'src'))
        import job_agent
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp)
            jobs=base/'jobs'; jobs.mkdir()
            job=jobs/'example.md'
            job.write_text('Company: Example\nRole: Coordinator\nResponsibilities\nCoordinate training schedules and maintain accurate records.\nRequired skills\nExcel and communication.',encoding='utf-8')
            with patch.object(job_agent,'APPLICATIONS_DIR',base/'Applications'), patch.object(job_agent,'JOBS_DIR',jobs), patch.object(job_agent,'CONFIG_DIR',base/'config'):
                folder=job_agent.build_application_package(job,include_research=False)
                self.assertTrue((folder/'interview-prep.md').exists())
                self.assertFalse((folder/'_agent/interview-prep.md').exists())
                cover=folder/'_agent/cover-letter-draft.md'
                reference=job_agent.COVER_REFERENCE.read_text(encoding='utf-8').strip()
                self.assertIn(reference,cover.read_text(encoding='utf-8'))
                (folder/'interview-prep.md').unlink()
                job_agent.draft(job)
                self.assertTrue((folder/'interview-prep.md').exists())
                self.assertIn(reference,cover.read_text(encoding='utf-8'))


if __name__=='__main__':
    unittest.main()
