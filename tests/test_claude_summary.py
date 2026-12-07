import json
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from claude_summary import generate_claude_summary


class ClaudeSummaryTests(unittest.TestCase):
    def setUp(self):
        self.records = [{
            'source': 'Orbit/FAMPAT', 'record_level': 'Patent Family',
            'patent_id': 'P1', 'title': 'Robot safety',
            'abstract': 'A camera detects a person. A controller stops the robot.',
            'rationale': 'private note',
        }]

    def test_request_uses_structured_output_and_original_passages(self):
        body = {
            'stop_reason': 'end_turn',
            'content': [{'type': 'text', 'text': json.dumps({
                'paragraphs': [{'text': 'Eine Kamera erkennt Personen.',
                                'evidence': ['R001-A001']}],
            })}],
        }
        response = MagicMock()
        response.__enter__.return_value.read.return_value = json.dumps(body).encode()
        opener = MagicMock()
        opener.open.return_value = response
        with patch('claude_summary.build_opener', return_value=opener):
            result = generate_claude_summary(self.records, 'test-model', 'fake-key')
        request = opener.open.call_args.args[0]
        payload = json.loads(request.data)
        self.assertEqual(request.full_url, 'https://api.anthropic.com/v1/messages')
        self.assertEqual(request.get_header('X-api-key'), 'fake-key')
        self.assertNotIn('private note', json.dumps(payload))
        schema = payload['output_config']['format']['schema']
        self.assertFalse(schema['additionalProperties'])
        self.assertNotIn('maxItems', schema['properties']['paragraphs'])
        self.assertEqual(result['paragraphs'][0]['sources'][0]['quote'],
                         'A camera detects a person.')

    def test_invalid_passage_id_is_rejected(self):
        body = {'content': [{'type': 'text', 'text': json.dumps({
            'paragraphs': [{'text': 'Text', 'evidence': ['R009-A001']}],
        })}]}
        response = MagicMock()
        response.__enter__.return_value.read.return_value = json.dumps(body).encode()
        opener = MagicMock()
        opener.open.return_value = response
        with patch('claude_summary.build_opener', return_value=opener):
            with self.assertRaisesRegex(ValueError, 'ungültige Auszug-ID'):
                generate_claude_summary(self.records, 'test-model', 'fake-key')

    def test_missing_credentials_do_not_send(self):
        with patch('claude_summary.build_opener') as opener:
            with self.assertRaisesRegex(ValueError, 'API-Schlüssel'):
                generate_claude_summary(self.records, 'test-model', '')
            opener.assert_not_called()


if __name__ == '__main__':
    unittest.main()
