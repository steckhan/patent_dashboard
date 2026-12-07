import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd
from streamlit.testing.v1 import AppTest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from whitepaper import (
    WHITEPAPER_FIGURE_GROUPS,
    WHITEPAPER_PATENTS,
    build_patent_overview_figure,
    build_relevant_latex,
    build_relevant_summary,
    build_safety_concept_figure,
    build_whitepaper_latex,
    compile_relevant_records,
)


class WhitepaperTests(unittest.TestCase):
    def test_figures_cover_the_editorial_selection(self):
        ids = [patent['patent_id'] for patent in WHITEPAPER_PATENTS]
        grouped_ids = [patent_id for _, group in WHITEPAPER_FIGURE_GROUPS for patent_id in group]
        self.assertCountEqual(grouped_ids, ids)
        self.assertEqual(len(grouped_ids), len(set(grouped_ids)))
        figure = build_patent_overview_figure()
        self.assertEqual(list(figure.data[0].y), ids)
        self.assertTrue(all(sum(row) == 1 for row in figure.data[0].z))
        self.assertEqual(len(build_safety_concept_figure().layout.shapes), 3)

    def test_selection_has_unique_source_keys_and_required_content(self):
        keys = [(p['source'], p['record_level'], p['patent_id']) for p in WHITEPAPER_PATENTS]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertEqual(len(keys), 8)
        for patent in WHITEPAPER_PATENTS:
            for field in ('heading', 'summary', 'relevance', 'questions'):
                self.assertTrue(patent[field])

    def test_latex_snippet_contains_the_selection_and_valid_markup(self):
        text = build_whitepaper_latex()
        self.assertIn(r'\subsection{Übergreifende Erkenntnisse}', text)
        self.assertIn(r'\begin{enumerate}', text)
        self.assertIn(r'\end{enumerate}', text)
        self.assertEqual(text.count(r'\item '), 4)
        self.assertIn(r'patente\_20260520\_1512\_enriched.csv', text)
        self.assertNotIn('**', text)
        self.assertNotIn('###', text)
        self.assertNotIn(r'\section{', text)
        for patent in WHITEPAPER_PATENTS:
            self.assertIn(patent['patent_id'], text)
            self.assertIn(patent['summary'], text)

    def test_relevant_compilation_uses_source_keys_and_handles_missing_data(self):
        df = pd.DataFrame([
            {'source': 'A', 'record_level': 'Patent Family', 'patent_id': 'P1',
             'title': 'Risk & safety', 'abstract': 'First_abstract & safety. A second sentence.',
             'url': 'https://example.org', 'technology_fields': 'Sensorik, Maschinensicherheit'},
            {'source': 'A', 'record_level': 'Patent Family', 'patent_id': 'P1',
             'title': 'Duplicate', 'abstract': 'Duplicate', 'url': ''},
            {'source': 'B', 'record_level': 'Patent Publication', 'patent_id': 'P1',
             'title': 'Other source', 'abstract': None, 'url': None, 'technology_fields': 'Sensorik'},
            {'source': 'A', 'record_level': 'Patent Family', 'patent_id': 'P2',
             'title': 'Excluded', 'abstract': 'Excluded'},
        ])
        reviews = {
            ('A', 'Patent Family', 'P1'): {'decision': 'Relevant', 'reviewed_at': '2026-01-01'},
            ('B', 'Patent Publication', 'P1'): {'decision': 'Relevant', 'reviewed_at': '2026-03-01'},
            ('A', 'Patent Family', 'P2'): {'decision': 'Not relevant'},
            ('A', 'Patent Family', 'missing'): {'decision': 'Relevant'},
        }
        snapshot = compile_relevant_records(df, reviews)
        self.assertEqual([r['source'] for r in snapshot['records']], ['B', 'A'])
        self.assertEqual(snapshot['records'][1]['title'], 'Risk & safety')
        self.assertEqual(snapshot['missing'], [('A', 'Patent Family', 'missing')])
        summary = build_relevant_summary(snapshot)
        self.assertEqual(len(summary['topics']['Sensorik']), 2)
        self.assertEqual(summary['items'][0]['kind'], 'title')
        self.assertEqual(summary['items'][1]['text'], 'First_abstract & safety.')
        latex = build_relevant_latex(snapshot)
        self.assertIn(r'First\_abstract', latex)
        self.assertIn(r'\& safety', latex)
        self.assertNotIn('A second sentence.', latex)
        self.assertIn('Keine Kurzfassung verfügbar;', latex)
        self.assertNotIn('Excluded', latex)

    def test_relevant_summary_uses_editorial_text_only_for_exact_source_key(self):
        patent = WHITEPAPER_PATENTS[0]
        df = pd.DataFrame([
            {'source': patent['source'], 'record_level': patent['record_level'],
             'patent_id': patent['patent_id'], 'abstract': 'Original sentence. More detail.',
             'technology_fields': 'Robotik'},
            {'source': 'Different', 'record_level': patent['record_level'],
             'patent_id': patent['patent_id'], 'abstract': 'E.g. one example. More detail.',
             'technology_fields': 'Unclassified'},
        ])
        reviews = {(row['source'], row['record_level'], row['patent_id']): {'decision': 'Relevant'}
                   for _, row in df.iterrows()}
        summary = build_relevant_summary(compile_relevant_records(df, reviews))
        by_kind = {item['kind']: item['text'] for item in summary['items']}
        self.assertEqual(by_kind['editorial'], patent['summary'])
        self.assertEqual(by_kind['extract'], 'E.g. one example.')
        self.assertNotIn('Unclassified', summary['topics'])

    def test_whitepaper_is_visible_and_unaffected_by_source_filter(self):
        app_path = Path(__file__).resolve().parents[1] / 'src' / 'app.py'
        with patch('review_store.init_reviews'), patch('review_store.load_reviews', return_value={}):
            app = AppTest.from_file(str(app_path), default_timeout=60).run()
            self.assertFalse(app.exception)
            tab = next(tab for tab in app.tabs if tab.label == '📄 Whitepaper')
            before = '\n'.join(item.value for item in tab.markdown)
            for patent in WHITEPAPER_PATENTS:
                self.assertIn(patent['patent_id'], before)
            self.assertIn('Einordnung', before)
            self.assertIn('Rechtsstatus', before)
            self.assertIn('wissenschaftliche Evidenz und Praxiserfahrungen', before)
            self.assertNotIn('Handlungsbedarfe', before)
            self.assertNotIn('[Text ergänzen]', before)
            self.assertTrue(any('Stand der Wissenschaft' in h.value for h in tab.header))
            self.assertEqual(tab.code[0].value, build_whitepaper_latex().rstrip())
            self.assertEqual(len(tab.get('link_button')), len(WHITEPAPER_PATENTS))
            self.assertEqual(len(tab.get('plotly_chart')), 2)
            captions_before = [item.value for item in tab.caption]
            self.assertTrue(any('Abbildung 1' in caption for caption in captions_before))
            self.assertTrue(any('Abbildung 2' in caption for caption in captions_before))

            app.multiselect(key='sources').set_value(['Google Patents']).run()
            self.assertFalse(app.exception)
            tab = next(tab for tab in app.tabs if tab.label == '📄 Whitepaper')
            after = '\n'.join(item.value for item in tab.markdown)
            self.assertEqual(before, after)
            self.assertEqual(tab.code[0].value, build_whitepaper_latex().rstrip())
            self.assertEqual(len(tab.get('link_button')), len(WHITEPAPER_PATENTS))
            self.assertEqual(len(tab.get('plotly_chart')), 2)
            self.assertEqual(captions_before, [item.value for item in tab.caption])

    def test_relevant_snapshot_recompiles_and_ignores_sidebar_filters(self):
        app_path = Path(__file__).resolve().parents[1] / 'src' / 'app.py'
        orbit = ('Orbit/FAMPAT', 'Patent Family', 'IN202441097265')
        google = ('Google Patents', 'Patent Publication', 'EP4197710A1')
        reviews = {orbit: {'decision': 'Relevant', 'reviewed_at': '2026-01-01'}}
        with patch('review_store.init_reviews'), patch('review_store.load_reviews', return_value=reviews):
            app = AppTest.from_file(str(app_path), default_timeout=60).run()
            app.radio(key='whitepaper_mode').set_value('Relevant markierte Patente').run()
            app.multiselect(key='sources').set_value(['Google Patents']).run()
            app.button(key='recompile_whitepaper').click().run()
            self.assertFalse(app.exception)
            tab = next(tab for tab in app.tabs if tab.label == '📄 Whitepaper')
            first = tab.code[0].value
            self.assertIn(orbit[2], first)
            self.assertNotIn(google[2], first)

            reviews[orbit]['decision'] = 'Not relevant'
            reviews[google] = {'decision': 'Relevant', 'reviewed_at': '2026-02-01'}
            app.run()
            self.assertEqual(next(tab for tab in app.tabs if tab.label == '📄 Whitepaper').code[0].value, first)
            app.button(key='recompile_whitepaper').click().run()
            self.assertFalse(app.exception)
            latest = next(tab for tab in app.tabs if tab.label == '📄 Whitepaper').code[0].value
            self.assertNotIn(orbit[2], latest)
            self.assertIn(google[2], latest)
            reviews.clear()
            app.button(key='recompile_whitepaper').click().run()
            tab = next(tab for tab in app.tabs if tab.label == '📄 Whitepaper')
            self.assertFalse(tab.code)
            self.assertTrue(any('Keine verfügbaren Datensätze' in item.value for item in tab.info))

    def test_ollama_generation_is_opt_in_and_cleared_on_recompile(self):
        app_path = Path(__file__).resolve().parents[1] / 'src' / 'app.py'
        orbit = ('Orbit/FAMPAT', 'Patent Family', 'IN202441097265')
        reviews = {orbit: {'decision': 'Relevant', 'reviewed_at': '2026-01-01'}}
        result = {
            'model': 'local:test',
            'paragraphs': [{
                'text': 'Ein Roboter wird überwacht.',
                'sources': [{'source': orbit[0], 'record_level': orbit[1],
                             'patent_id': orbit[2], 'quote': 'Example original excerpt'}],
            }],
        }
        with patch('review_store.init_reviews'), patch('review_store.load_reviews', return_value=reviews), \
                patch('ollama_summary.list_local_models', return_value=['local:test']) as models, \
                patch('ollama_summary.generate_summary', return_value=result) as generate:
            app = AppTest.from_file(str(app_path), default_timeout=60).run()
            app.radio(key='whitepaper_mode').set_value('Relevant markierte Patente').run()
            app.button(key='recompile_whitepaper').click().run()
            models.assert_not_called()
            generate.assert_not_called()
            app.button(key='load_ollama_models').click().run()
            models.assert_called_once()
            generate.assert_not_called()
            app.selectbox(key='whitepaper_ollama_model').set_value('local:test').run()
            app.button(key='generate_ollama_summary').click().run()
            self.assertFalse(app.exception)
            generate.assert_called_once()
            tab = next(tab for tab in app.tabs if tab.label == '📄 Whitepaper')
            self.assertIn('Ein Roboter wird überwacht.', tab.code[0].value)
            self.assertTrue(any('Example original excerpt' in c.value for c in tab.caption))
            app.button(key='recompile_whitepaper').click().run()
            self.assertFalse(app.exception)
            tab = next(tab for tab in app.tabs if tab.label == '📄 Whitepaper')
            self.assertNotIn('Ein Roboter wird überwacht.', tab.code[0].value)

    def test_claude_requires_explicit_transfer_consent(self):
        app_path = Path(__file__).resolve().parents[1] / 'src' / 'app.py'
        orbit = ('Orbit/FAMPAT', 'Patent Family', 'IN202441097265')
        reviews = {orbit: {'decision': 'Relevant', 'reviewed_at': '2026-01-01'}}
        result = {
            'model': 'claude-sonnet-4-6',
            'paragraphs': [{
                'text': 'Die Quelle beschreibt einen Roboter.',
                'sources': [{'source': orbit[0], 'record_level': orbit[1],
                             'patent_id': orbit[2], 'quote': 'A source excerpt'}],
            }],
        }
        with patch('review_store.init_reviews'), patch('review_store.load_reviews', return_value=reviews), \
                patch('claude_summary.generate_claude_summary', return_value=result) as generate:
            app = AppTest.from_file(str(app_path), default_timeout=60).run()
            app.radio(key='whitepaper_mode').set_value('Relevant markierte Patente').run()
            app.button(key='recompile_whitepaper').click().run()
            app.text_input(key='whitepaper_claude_api_key').set_value('fake-key').run()
            app.button(key='generate_claude_summary').click().run()
            generate.assert_not_called()
            self.assertTrue(any('zuerst bestätigen' in e.value for e in app.error))
            app.checkbox(key='whitepaper_claude_consent').check().run()
            app.button(key='generate_claude_summary').click().run()
            self.assertFalse(app.exception)
            generate.assert_called_once()
            tab = next(tab for tab in app.tabs if tab.label == '📄 Whitepaper')
            self.assertTrue(any('Die Quelle beschreibt einen Roboter.' in code.value for code in tab.code))
            self.assertTrue(any('A source excerpt' in c.value for c in tab.caption))


if __name__ == '__main__':
    unittest.main()
