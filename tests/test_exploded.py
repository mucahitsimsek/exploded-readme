import json
import tempfile
import unittest
import xml.etree.ElementTree as ElementTree
from pathlib import Path

from exploded import config, readme
from exploded.__main__ import build
from exploded.draw import MissingGlyph, fit, text, text_width
from exploded.screens import SCREENS
from exploded.theme import BLACK, WHITE, Theme

EXAMPLE = Path(__file__).parent.parent / "profile.example.json"


def example(**changes):
    return {**json.loads(EXAMPLE.read_text(encoding="utf-8")), **changes}


class BuildTest(unittest.TestCase):
    def build(self, data):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        out = Path(folder.name)
        build(config.parse(data), out)
        return out

    def test_every_picture_is_valid_and_linked(self):
        out = self.build(example())
        page = (out / "README.md").read_text(encoding="utf-8")
        files = sorted((out / "assets/exploded").iterdir())
        self.assertEqual(len(files), 2 * (1 + 3 + 1 + 1 + 2 + 3))
        for file in files:
            ElementTree.parse(file)
            self.assertIn(f"assets/exploded/{file.name}", page)

    def test_only_a_name_is_enough(self):
        out = self.build({"name": ["Robin"], "intro": []})
        self.assertEqual(len(list((out / "assets/exploded").iterdir())), 2)

    def test_special_characters_are_escaped(self):
        out = self.build(example(links=[{"name": "R&D <3", "url": "https://example.com/?a=1&b=2"}]))
        ElementTree.parse(out / "assets/exploded/link-1-dark.svg")
        self.assertIn("a=1&amp;b=2", (out / "README.md").read_text(encoding="utf-8"))

    def test_every_screen_draws(self):
        for name in SCREENS:
            app = {"name": name, "url": "https://example.com", "lines": ["One"], "screen": name}
            self.build({"name": ["A"], "intro": [], "apps": [app]})


class ReadmeTest(unittest.TestCase):
    def test_own_text_survives_a_second_run(self):
        first = readme.insert("# About me\n", readme.block(["old"]))
        second = readme.insert(first, readme.block(["new"]))
        self.assertIn("# About me", second)
        self.assertIn("new", second)
        self.assertNotIn("old", second)


class ConfigTest(unittest.TestCase):
    def test_mistakes_are_explained(self):
        link = {"name": "a", "url": "https://example.com"}
        cases = {
            'unknown setting "nmae"': example(nmae="x"),
            "room for 5": example(links=[link] * 6),
            "must start with https": example(links=[{"name": "a", "url": "javascript:alert(1)"}]),
            "unknown screen": example(apps=[{**link, "lines": [], "screen": "tv"}]),
            "written like #1A2B3C": example(colors={"dark": {"ground": "red"}}),
            "missing 1 required": example(links=[{"url": "https://example.com"}]),
            "one per line": example(name="Robin"),
        }
        for message, data in cases.items():
            with self.subTest(message), self.assertRaisesRegex(config.ConfigError, message):
                config.parse(data)


class DrawTest(unittest.TestCase):
    def test_text_shrinks_to_fit(self):
        self.assertAlmostEqual(text_width("Wide words", fit("Wide words", 90, 100)), 100)
        self.assertEqual(fit("Hi", 20, 100), 20)

    def test_unknown_characters_are_named(self):
        with self.assertRaisesRegex(MissingGlyph, "漢"):
            text("漢", (0, 0), 20, BLACK)

    def test_text_colour_follows_the_ground(self):
        self.assertEqual(Theme("dark", "#101010", "#FFFF00").ink, WHITE)
        self.assertEqual(Theme("light", "#FFE000", "#000000").ink, BLACK)


if __name__ == "__main__":
    unittest.main()
