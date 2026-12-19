#!/usr/bin/env python3
"""Checks for the built pages. Standard library only: python3 -m unittest discover -s tests -v"""
import html.parser
import json
import pathlib
import re
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = {"en": ROOT / "index.html", "ru": ROOT / "ru" / "index.html"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr",
        # SVG elements written as <x .../> are self-closed by the parser callback below
        }


class Tags(html.parser.HTMLParser):
    """Collects tags, ids, links and checks that every opened element is closed in order."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.errors, self.ids, self.hrefs, self.srcs, self.text = [], [], [], [], [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        if "href" in a:
            self.hrefs.append((tag, a.get("rel", ""), a["href"]))
        if "src" in a:
            self.srcs.append(a["src"])
        if tag not in VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        if "href" in a:
            self.hrefs.append((tag, a.get("rel", ""), a["href"]))
        if "src" in a:
            self.srcs.append(a["src"])

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(f"</{tag}> but open is {self.stack[-1:] or 'nothing'} at line {self.getpos()[0]}")
            return
        self.stack.pop()

    def handle_data(self, data):
        self.text.append(data)


def parse(path):
    p = Tags()
    p.feed(path.read_text(encoding="utf-8"))
    p.close()
    return p


class Site(unittest.TestCase):
    cfg = json.loads((ROOT / "data" / "projects.json").read_text(encoding="utf-8"))
    repos = [p["repo"] for s in cfg["sections"] for p in s["projects"]]

    def test_pages_are_up_to_date(self):
        r = subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "build.py"), "--check"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_html_is_well_formed(self):
        for lang, path in PAGES.items():
            p = parse(path)
            self.assertEqual(p.errors, [], lang)
            self.assertEqual(p.stack, [], f"{lang}: not closed {p.stack}")
            dup = sorted({i for i in p.ids if p.ids.count(i) > 1})
            self.assertEqual(dup, [], f"{lang}: duplicate ids")

    def test_every_project_is_linked_once_per_page(self):
        for lang, path in PAGES.items():
            hrefs = [h for _, _, h in parse(path).hrefs]
            for repo in self.repos:
                url = f"https://github.com/{self.cfg['login']}/{repo}"
                self.assertEqual(hrefs.count(url), 1, f"{lang}: {url}")

    def test_anchors_point_to_sections(self):
        for lang, path in PAGES.items():
            p = parse(path)
            for _, _, h in p.hrefs:
                if h.startswith("#"):
                    self.assertIn(h[1:], p.ids, f"{lang}: {h}")

    def test_nothing_is_loaded_from_other_sites(self):
        # Only plain links may point outside; styles, icons, images and scripts stay local.
        for lang, path in PAGES.items():
            text = path.read_text(encoding="utf-8")
            p = parse(path)
            self.assertNotIn("<script", text, lang)
            for bad in ("<iframe", "<img", "<image", "<object", "<embed", "<style", "srcset=", "http-equiv", "javascript:"):
                self.assertNotIn(bad, text, f"{lang}: {bad}")
            self.assertIsNone(re.search(r'<link[^>]+rel="(preconnect|dns-prefetch|prefetch|preload)"', text), lang)
            for src in p.srcs:
                self.assertFalse(re.match(r"(https?:)?//", src), f"{lang}: {src}")
            for tag, rel, href in p.hrefs:
                if tag == "link" and rel in ("stylesheet", "icon", "preload", "manifest"):
                    self.assertFalse(re.match(r"(https?:)?//", href), f"{lang}: {href}")
            self.assertNotIn("@import", (ROOT / "assets" / "style.css").read_text(encoding="utf-8"))
            self.assertNotRegex((ROOT / "assets" / "style.css").read_text(encoding="utf-8"), r"url\((['\"]?)(https?:)?//")

    def test_local_files_exist(self):
        for lang, path in PAGES.items():
            for tag, rel, href in parse(path).hrefs:
                if re.match(r"(https?:|mailto:|#)", href):
                    continue
                self.assertTrue((path.parent / href).resolve().is_file(), f"{lang}: {href}")

    def test_no_template_leftovers(self):
        for lang, path in PAGES.items():
            text = path.read_text(encoding="utf-8")
            self.assertIsNone(re.search(r"\$\{?[a-z_]+\}?", text.replace("$ docker", "")), lang)

    def test_language_and_texts(self):
        en, ru = (PAGES[x].read_text(encoding="utf-8") for x in ("en", "ru"))
        self.assertIn('<html lang="en">', en)
        self.assertIn('<html lang="ru">', ru)
        for s in self.cfg["sections"]:
            for p in s["projects"]:
                self.assertTrue(p["en"].strip() and p["ru"].strip(), p["repo"])
                self.assertIsNone(re.search("[а-яё]", p["en"], re.I), f"Cyrillic in the English text of {p['repo']}")


if __name__ == "__main__":
    unittest.main()
