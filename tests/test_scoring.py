import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from data_utils import _score_patent_relevance


class ScoringTests(unittest.TestCase):
    def score(self, title='', abstract='', **extra):
        return _score_patent_relevance({
            'title': title, 'abstract': abstract, 'ipc_codes': '',
            'assignee': '', 'is_granted': False, **extra,
        })

    def test_german_abstract_contributes_to_score(self):
        result = self.score('Vorrichtung', 'Maschinelles Lernen steuert eine Schutzvorrichtung für eine Maschine.')
        self.assertGreaterEqual(result['ai_relevance_score'], 2)
        self.assertEqual(result['safety_relevance_score'], 3)
        self.assertGreaterEqual(result['machine_reference_score'], 2)
        self.assertGreater(result['patent_priority_score'], 0)
        self.assertIn('Maschinensicherheit', result['technology_fields'])

    def test_german_ki_is_a_whole_word(self):
        self.assertGreaterEqual(self.score('KI für eine Maschine')['ai_relevance_score'], 2)
        self.assertEqual(self.score('Politik')['ai_relevance_score'], 0)

    def test_english_terms_and_ipc_remain_available(self):
        english = self.score('Machine learning safety controller for a robot')
        self.assertGreaterEqual(english['ai_relevance_score'], 2)
        self.assertEqual(english['safety_relevance_score'], 3)
        ipc = self.score('Untitled', ipc_codes='G06N, F16P')
        self.assertGreaterEqual(ipc['ai_relevance_score'], 2)
        self.assertGreaterEqual(ipc['safety_relevance_score'], 2)

    def test_workbook_markers_do_not_artificially_boost_score(self):
        plain = self.score('Vorrichtung')
        marked = self.score('Vorrichtung', marker_ai=True, marker_safety=True)
        self.assertEqual(plain['patent_priority_score'], marked['patent_priority_score'])

    def test_priority_is_weighted_and_source_does_not_change_it(self):
        result = self.score('Maschinelles Lernen und Schutzvorrichtung für einen Roboter')
        expected = round(sum(result[column] * weight for column, weight in [
            ('ai_relevance_score', .20), ('safety_relevance_score', .25),
            ('regulatory_relevance_score', .20), ('baua_fit_score', .20),
            ('market_readiness_score', .10), ('criticality_score', .05),
        ]), 2)
        self.assertEqual(result['patent_priority_score'], expected)
        self.assertEqual(result['patent_priority_score'], self.score(
            'Maschinelles Lernen und Schutzvorrichtung für einen Roboter',
            source='Orbit/FAMPAT')['patent_priority_score'])


if __name__ == '__main__':
    unittest.main()
