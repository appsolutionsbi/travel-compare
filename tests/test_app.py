"""Streamlit smoke tests for the frontend prototype."""
from pathlib import Path
import unittest

from streamlit.testing.v1 import AppTest

APP_PATH = str(Path(__file__).resolve().parents[1] / "app.py")


class FrontendTests(unittest.TestCase):
    def test_one_way_and_round_trip(self):
        app = AppTest.from_file(APP_PATH, default_timeout=30).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.number_input[0].value, 1)
        self.assertEqual(app.number_input[1].value, 32.0)
        app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.metric), 2)
        self.assertEqual(len(app.get("plotly_chart")), 2)
        self.assertEqual(app.metric[0].value, "$121.25")
        app.radio[0].set_value("Round-trip").run()
        app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value, "$242.50")
        self.assertEqual(app.metric[1].value, "10.0 hours")

    def test_same_city_displays_validation_message(self):
        app = AppTest.from_file(APP_PATH, default_timeout=30).run()
        app.selectbox[1].select_index(0)
        app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertTrue(
    any("differ" in str(e.value) for e in app.error)
)


if __name__ == "__main__":
    unittest.main()
