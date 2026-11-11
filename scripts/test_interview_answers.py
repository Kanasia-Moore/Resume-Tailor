import re
import tempfile
import unittest
from pathlib import Path
from interview_answers import ROOT, add_answers, suggested_answer, upgrade_file, answer_key, document_only, OLD_COACHING
from interview_prep import build_guide


class AnswerTests(unittest.TestCase):
    def test_inserts_in_order_and_preserves_original_bytes(self):
        original = '# Employer — Coordinator\r\n\r\n### 1. Tell me about yourself.\r\n\r\n**STAR preparation:** Keep this.\r\n\r\n**Details to prepare:** My personal notes — do not rewrite!\r\n\r\n**Sources:** Original reference.\r\n'
        updated=add_answers(original,'Employer','Coordinator')
        block=re.search(r'\*\*Suggested Interview Answer\*\*\r\n.*?(?=\*\*Details to prepare:)',updated,re.S).group()
        self.assertEqual(updated.replace(block,''),original)
        self.assertLess(updated.index('**STAR preparation:**'),updated.index('**Suggested Interview Answer**'))
        self.assertEqual(add_answers(updated,'Employer','Coordinator'),updated)

    def test_existing_answer_not_replaced(self):
        original='### 1. Why this role?\n\n**STAR preparation:** Notes\n\n**Suggested Interview Answer:**\n\nMy own words.\n\n**Details to prepare:** More notes\n'
        self.assertEqual(add_answers(original,'Employer','Role'),original)

    def test_backup_and_no_resume_changes(self):
        with tempfile.TemporaryDirectory() as temp:
            folder=Path(temp)
            path=folder/'interview-prep.md'
            before=b'# Employer \xe2\x80\x94 Role\n\n### 1. Tell me about yourself.\n**STAR preparation:** Notes\n**Details to prepare:** My notes\n'
            path.write_bytes(before)
            resume=folder/'final-resume.pdf';resume.write_bytes(b'resume unchanged')
            self.assertTrue(upgrade_file(path))
            self.assertEqual((folder/'_agent/interview-prep-before-answers-1.md').read_bytes(),before)
            self.assertFalse(upgrade_file(path))
            self.assertEqual(resume.read_bytes(),b'resume unchanged')

    def test_missing_evidence_and_unknown_question_are_drafts(self):
        self.assertIn('Draft requiring additional personal details',suggested_answer('Explain Kubernetes admission control','Employer','Engineer'))
        with tempfile.TemporaryDirectory() as temp:
            self.assertIn('Draft requiring additional personal details',suggested_answer('Tell me about yourself','Employer','Role',root=Path(temp)))

    def test_authority_and_outcome_boundaries(self):
        event=suggested_answer('Describe an event you organized','Employer','Coordinator')
        self.assertIn('[Add attendance or a specific outcome only if known.]',event)
        training=suggested_answer('How have you coordinated training?','Employer','Coordinator')
        self.assertIn("wasn't independently certifying",training)
        self.assertIn("I didn't make the system change myself",suggested_answer('Describe a recurring process issue','Employer','Coordinator'))

    def test_new_guide_has_answer_for_every_question(self):
        guide=build_guide('Responsibilities\nCoordinate onboarding and training schedules.\nKeep confidential records accurate.\nRequired skills\nExcel and communication.','Example','Coordinator')
        self.assertEqual(len(re.findall(r'^### \d+\.',guide,re.M)),guide.count('**Suggested Interview Answer**'))
        self.assertIn('Example',guide)

    @unittest.skipUnless((ROOT/'Applications/careerswift-people-operations-coordinator/interview-prep.md').exists(), 'Local application not included in clean installations')
    def test_reviewed_careerswift_questions_all_supported(self):
        guide=(ROOT/'Applications/careerswift-people-operations-coordinator/interview-prep.md').read_text(encoding='utf-8')
        for q in re.findall(r'^### \d+\. (.+)$',guide,re.M):
            self.assertIsNotNone(answer_key(q),q)
            answer=suggested_answer(q,'CareerSwift','People Operations Coordinator')
            self.assertNotIn('Draft requiring additional personal details',answer)
            spoken=answer.split('*Answer evidence:*')[0]
            self.assertGreaterEqual(len(spoken.split()),95,q)
            self.assertLessEqual(len(spoken.split()),190,q)

    def test_document_only_preserves_personal_notes(self):
        text='## Practice mode\n\n'+OLD_COACHING[1]+'\n\nMy personal note: take a breath.\n'
        updated=document_only(text)
        self.assertIn('My personal note: take a breath.',updated)
        self.assertNotIn('Ask one question',updated)
        self.assertIn('## Independent review',updated)
        generated=build_guide('Responsibilities\nCoordinate employee onboarding and training.','Example','Coordinator')
        self.assertNotIn('## Practice mode',generated)
        self.assertIn('**Suggested Interview Answer**',generated)

    def test_no_interactive_command(self):
        import sys
        from typer.testing import CliRunner
        sys.path.insert(0,str(ROOT/'src'))
        import job_agent
        result=CliRunner().invoke(job_agent.app,['--help'])
        self.assertEqual(result.exit_code,0)
        self.assertNotIn('interview-practice',result.stdout)


if __name__=='__main__':
    unittest.main()
