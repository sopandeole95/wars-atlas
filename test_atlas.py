"""Run from the repository root with python -m unittest -v."""
import json
import unittest
from html import escape
from pathlib import Path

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

    def articles(self, app):
        return [t.proto.body for t in app.get("html") if "<article " in t.proto.body]

    def test_all_articles(self):
        stories = json.loads(Path("stories.json").read_text(encoding="utf-8"))
        self.assertEqual(set(stories), set(self.wars.name))
        app = AppTest.from_file("app.py", default_timeout=30).run()
        for name, story in stories.items():
            with self.subTest(name=name):
                app.button(key=name).click().run()
                self.assertFalse(app.exception)
                article, = self.articles(app)
                self.assertIn(f"<h2>{escape(name)}</h2>", article)
                for key in ("background", "trigger", "course", "legacy"):
                    self.assertTrue(story[key].strip())
                    self.assertIn(escape(story[key]), article)
                self.assertTrue(story["sources"])
                for url in story["sources"].values():
                    self.assertTrue(url.startswith("https://"))
                    self.assertIn(f'href="{escape(url)}"', article)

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
                    self.assertEqual([button.key for button in app.button], expected)
                    if not expected:
                        self.assertTrue(app.info)
                        self.assertFalse(self.articles(app))
                        continue
                    article, = self.articles(app)
                    self.assertIn(app.session_state.selected, expected)
                    self.assertIn(escape(app.session_state.selected), article)
                    app.button(key=expected[-1]).click().run()
                    self.assertFalse(app.exception)
                    self.assertIn(f"<h2>{escape(expected[-1])}</h2>", self.articles(app)[0])
