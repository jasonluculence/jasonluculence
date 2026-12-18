from pathlib import Path
import unittest


class Profile(unittest.TestCase):
    def test_ready(self):
        text = Path("README.md").read_text(encoding="utf8")
        self.assertTrue(text.startswith("# "))
        self.assertLess(len(text.split()), 200)
        for placeholder in ("TODO", "example.com", "Coming soon", "localhost"):
            self.assertNotIn(placeholder, text)
