import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))


class DashboardGuideTests(unittest.TestCase):
    def test_guide_explains_scores_and_workflow(self):
        app_path = Path(__file__).resolve().parents[1] / 'src' / 'app.py'
        # Exercise the UI without opening or altering a researcher's review database.
        with patch('review_store.init_reviews'), patch('review_store.load_reviews', return_value={}):
            app = AppTest.from_file(str(app_path), default_timeout=60).run()

        self.assertFalse(app.exception)
        guide = next(tab for tab in app.tabs if tab.label == '📖 Guide')
        headings = [heading.value for heading in guide.subheader]
        self.assertIn('Patent priority score (0–3)', headings)
        self.assertIn('Industrial AI Safety Relevance Index (0–3)', headings)
        self.assertIn('Dashboard tabs', headings)
        text = '\n'.join(markdown.value for markdown in guide.markdown)
        self.assertIn('not been calibrated', text)
        self.assertIn('data/reviews.sqlite3', text)
        self.assertIn('do not change the score', text)


if __name__ == '__main__':
    unittest.main()
