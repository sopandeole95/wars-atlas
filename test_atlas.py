"""Run from the repository root with python -m unittest -v."""
import unittest

import pandas as pd
from streamlit.testing.v1 import AppTest


class AtlasTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wars = pd.read_csv("wars.csv")

    def test_data_contract(self):
        wars = self.wars
        self.assertFalse(wars.empty)
        self.assertFalse(wars.isna().any().any())
        self.assertTrue(wars.name.is_unique)
        self.assertTrue(wars.latitude.between(-66, 84).all(), "Outside map viewport")
        self.assertTrue(wars.longitude.between(-180, 180).all())
        self.assertTrue((wars.start_year <= wars.end_year).all())
        self.assertFalse(wars[["start_year", "end_year"]].eq(0).any().any())
        for row in wars.itertuples():
            year = row.start_year
            expected = ("Ancient" if year < 500 else "Medieval" if year < 1500
                        else "Pre-modern" if year < 1789 else "Modern")
            self.assertEqual(row.era, expected, row.name)

    def test_filters_and_story_selection(self):
        app = AppTest.from_file("app.py", default_timeout=30).run()
        self.assertFalse(app.exception)
        records = self.wars.sort_values("start_year", kind="stable")
        for place in app.selectbox[0].options:
            for era in app.selectbox[1].options:
                with self.subTest(place=place, era=era):
                    app.selectbox[0].select(place)
                    app.selectbox[1].select(era).run()
                    self.assertFalse(app.exception)
                    expected = [
                        row.name for row in records.itertuples()
                        if place in ("All continents", row.continent)
                        and era in ("All eras", row.era)
                    ]
                    # AppTest walks each column top to bottom. The page fills rows.
                    column_order = expected[::3] + expected[1::3] + expected[2::3]
                    self.assertEqual([button.key for button in app.button], column_order)
                    if not expected:
                        self.assertTrue(app.info)
                        self.assertFalse(app.header)
                        continue
                    self.assertIn(app.header[0].value, expected)
                    app.button(key=expected[-1]).click().run()
                    self.assertFalse(app.exception)
                    self.assertEqual(app.header[0].value, expected[-1])
