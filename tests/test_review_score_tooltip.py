import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))


class ReviewScoreTooltipTests(unittest.TestCase):
    def test_review_score_has_explanatory_tooltip(self):
        app_path = Path(__file__).resolve().parents[1] / 'src' / 'app.py'
        # Avoid opening or changing a researcher's review database.
        with patch('review_store.init_reviews'), patch('review_store.load_reviews', return_value={}):
            app = AppTest.from_file(str(app_path), default_timeout=60).run()

        self.assertFalse(app.exception)
        queue = next(tab for tab in app.tabs if tab.label == '📝 Review Queue')
        score = next(item for item in queue.markdown if 'Heuristic priority score:' in item.value)
        self.assertIn('0–3', score.proto.help)
        self.assertIn('not an expert assessment', score.proto.help)
        self.assertIn('not calibrated across sources', score.proto.help)


if __name__ == '__main__':
    unittest.main()
