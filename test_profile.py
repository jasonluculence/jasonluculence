from pathlib import Path
import unittest


class Profile(unittest.TestCase):
    def test_ready(self):
        text = Path("README.md").read_text(encoding="utf8")
        self.assertTrue(text.startswith("# "))
        self.assertLess(len(text.split()), 200)
        for placeholder in ("TODO", "example.com", "Coming soon", "localhost"):
            self.assertNotIn(placeholder, text)


    def test_portfolio_links(self):
        import re
        from urllib.parse import urlsplit
        links = re.findall(r"\]\(([^)]+)\)", Path("README.md").read_text(encoding="utf8"))
        expected = {"agent-eval", "inference-bench", "incident-workspace",
                    "distributed-scheduler", "jacksonlgamedev"}
        repos = set()
        for link in links:
            url = urlsplit(link)
            self.assertEqual((url.scheme,url.netloc),("https","github.com"))
            parts = url.path.strip("/").split("/")
            self.assertEqual(parts[0],"jasonluculence")
            self.assertIn(parts[1],expected)
            if len(parts)==2:
                repos.add(parts[1])
        self.assertEqual(repos,expected)
