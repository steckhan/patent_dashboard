import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from ollama_summary import generate_summary, list_local_models
from whitepaper import build_ollama_latex


class OllamaSummaryTests(unittest.TestCase):
    def setUp(self):
        self.records = [{
            'source': 'Orbit/FAMPAT', 'record_level': 'Patent Family',
            'patent_id': 'P1', 'title': 'Robot & safety',
            'abstract': 'A sensor detects a person.', 'rationale': 'Private review note',
        }]

    def test_only_downloaded_local_models_are_listed(self):
        with patch('ollama_summary._request', return_value={'models': [
            {'name': 'local:latest', 'size': 100},
            {'name': 'remote:cloud', 'size': 100},
            {'name': 'empty:latest', 'size': 0},
            {'name': 'proxy:latest', 'size': 100, 'remote_model': 'remote'},
        ]}):
            self.assertEqual(list_local_models(), ['local:latest'])

    def test_summary_uses_selected_sources_and_validates_references(self):
        output = {'paragraphs': [{'text': 'Ein Sensor überwacht Personen.',
                                  'evidence': ['R001-A001']}]}
        with patch('ollama_summary._request', return_value={'response': json.dumps(output)}) as request:
            result = generate_summary(self.records, 'test:model')
        payload = request.call_args.args[1]
        self.assertIn('A sensor detects a person.', payload['prompt'])
        self.assertNotIn('Private review note', payload['prompt'])
        self.assertFalse(payload['truncate'])
        evidence_schema = payload['format']['properties']['paragraphs']['items']['properties']['evidence']
        self.assertEqual(evidence_schema['items']['enum'], ['R001-A001'])
        self.assertEqual(result['paragraphs'][0]['sources'][0]['patent_id'], 'P1')
        self.assertEqual(result['paragraphs'][0]['sources'][0]['quote'], 'A sensor detects a person.')
        latex = build_ollama_latex(result)
        self.assertIn('Ein Sensor überwacht Personen.', latex)
        self.assertIn('P1 (Orbit/FAMPAT, Patent Family)', latex)
        self.assertIn('Praxisevidenz', latex)

    def test_unknown_or_missing_references_are_rejected(self):
        for evidence in ([], ['R002-A001'], ['R001'], [{'source': 'R001-A001'}]):
            output = {'paragraphs': [{'text': 'Behauptung.', 'evidence': evidence}]}
            with self.subTest(evidence=evidence), patch(
                'ollama_summary._request', return_value={'response': json.dumps(output)}
            ):
                with self.assertRaises(ValueError):
                    generate_summary(self.records, 'test:model')

    def test_passage_ids_resolve_to_original_source_text(self):
        self.records[0]['abstract'] = 'First sentence. Second sentence with\na line break.'
        output = {'paragraphs': [{'text': 'Aussage.', 'evidence': ['R001-A002']}]}
        with patch('ollama_summary._request', return_value={'response': json.dumps(output)}):
            result = generate_summary(self.records, 'test:model')
        self.assertEqual(result['paragraphs'][0]['sources'][0]['quote'], 'Second sentence with\na line break.')

    def test_missing_abstracts_do_not_contact_ollama(self):
        self.records[0]['abstract'] = ''
        with patch('ollama_summary._request') as request:
            with self.assertRaisesRegex(ValueError, 'keine Kurzfassungen'):
                generate_summary(self.records, 'test:model')
            request.assert_not_called()

    def test_oversized_selection_is_not_sent(self):
        self.records[0]['abstract'] = 'x' * 16001
        with patch('ollama_summary._request') as request:
            with self.assertRaisesRegex(ValueError, 'weniger Patente'):
                generate_summary(self.records, 'test:model')
            request.assert_not_called()

    def test_truncated_answer_is_rejected(self):
        with patch('ollama_summary._request', return_value={'response': '{}', 'done_reason': 'length'}):
            with self.assertRaisesRegex(ValueError, 'abgeschnitten'):
                generate_summary(self.records, 'test:model')


if __name__ == '__main__':
    unittest.main()
