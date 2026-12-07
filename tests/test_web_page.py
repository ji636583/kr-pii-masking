from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import unittest


WEB = Path(__file__).resolve().parents[1] / "web"


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.nodes = []

    def handle_starttag(self, tag, attrs):
        self.nodes.append((tag, dict(attrs)))


class WebPageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        page = Page()
        page.feed((WEB / "index.html").read_text(encoding="utf-8"))
        cls.nodes = page.nodes

    def test_control_labels_and_accessible_references(self):
        ids = Counter(attrs["id"] for _, attrs in self.nodes if "id" in attrs)
        self.assertTrue(all(count == 1 for count in ids.values()))
        self.assertIn("source-text", ids)
        self.assertTrue(any(tag == "label" and attrs.get("for") == "source-text" for tag, attrs in self.nodes))
        for _, attrs in self.nodes:
            for key in ("aria-describedby", "aria-labelledby", "for"):
                for reference in attrs.get(key, "").split():
                    self.assertIn(reference, ids)

    def test_assets_are_local_and_present(self):
        assets = [
            attrs.get("src") if tag == "script" else attrs.get("href")
            for tag, attrs in self.nodes
            if tag == "script" or (tag == "link" and attrs.get("rel") in ("stylesheet", "icon"))
        ]
        self.assertTrue(assets)
        for asset in assets:
            self.assertTrue(asset)
            url = urlsplit(asset)
            self.assertFalse(url.scheme or url.netloc)
            self.assertTrue((WEB / url.path).is_file(), asset)

    def test_client_document_submission_is_disabled(self):
        policies = [
            attrs["content"] for tag, attrs in self.nodes
            if tag == "meta" and attrs.get("http-equiv", "").lower() == "content-security-policy"
        ]
        self.assertEqual(len(policies), 1)
        directives = {directive.strip() for directive in policies[0].split(";")}
        self.assertIn("connect-src 'none'", directives)
        self.assertIn("form-action 'none'", directives)
