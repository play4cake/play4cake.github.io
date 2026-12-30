#!/usr/bin/env python3
"""EN: Checks for the built pages. Standard library only: python3 -m unittest discover -s tests -v
RU: Проверки собранных страниц. Только стандартная библиотека: python3 -m unittest discover -s tests -v
"""
import html.parser
import json
import pathlib
import re
import struct
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = {"en": ROOT / "index.html", "ru": ROOT / "ru" / "index.html"}
# EN: preview pictures: file -> size; og-*.png are published, docs/social-preview.png is uploaded to GitHub by hand
# RU: картинки для превью: файл -> размер; og-*.png публикуются, docs/social-preview.png загружается на GitHub вручную
PICTURES = {"assets/og-en.png": (1200, 630), "assets/og-ru.png": (1200, 630), "docs/social-preview.png": (1280, 640)}
# EN: only the image itself, no text or other metadata chunks
# RU: только сама картинка, без текстовых и других блоков метаданных
PNG_CHUNKS_OK = {b"IHDR", b"PLTE", b"tRNS", b"IDAT", b"IEND"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr",
        # EN: SVG elements written as <x .../> are self-closed by the parser callback below
        # RU: элементы SVG вида <x .../> закрываются сами, их разбирает отдельный метод ниже
        }


class Tags(html.parser.HTMLParser):
    """EN: Collects tags, ids, links and checks that every opened element is closed in order.
    RU: Собирает теги, id, ссылки и проверяет, что каждый открытый элемент закрыт по порядку.
    """

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.errors, self.ids, self.hrefs, self.srcs, self.text = [], [], [], [], [], []
        self.meta = {}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta" and (a.get("property") or a.get("name")):
            self.meta[a.get("property") or a.get("name")] = a.get("content", "")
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


def png_chunks(data):
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    pos, kinds = 8, []
    while pos < len(data):
        n, kind = struct.unpack(">I4s", data[pos:pos + 8])
        kinds.append(kind)
        pos += 12 + n
    return kinds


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
        # EN: Only plain links may point outside; styles, icons, images and scripts stay local.
        # RU: Наружу могут вести только обычные ссылки; стили, значки, картинки и скрипты остаются местными.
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

    def test_preview_pictures(self):
        site = self.cfg["site"].rstrip("/") + "/"
        for lang, path in PAGES.items():
            m = parse(path).meta
            url = m.get("og:image", "")
            self.assertTrue(url.startswith(site + "assets/"), f"{lang}: {url}")
            rel = url[len(site):]
            self.assertIn(rel, PICTURES, f"{lang}: {url}")
            self.assertEqual((int(m["og:image:width"]), int(m["og:image:height"])), PICTURES[rel], lang)
            self.assertTrue(m.get("og:image:alt", "").strip(), lang)
            self.assertEqual(m.get("twitter:card"), "summary_large_image", lang)
        for rel, size in PICTURES.items():
            data = (ROOT / rel).read_bytes()
            self.assertEqual(struct.unpack(">II", data[16:24]), size, rel)
            self.assertLess(len(data), 1024 * 1024, f"{rel}: keep it under 1 MB")
            self.assertEqual(set(png_chunks(data)) - PNG_CHUNKS_OK, set(), f"{rel}: metadata chunks")

    def test_only_the_site_is_published(self):
        with tempfile.TemporaryDirectory() as tmp:
            # EN: without --refresh, --dist only copies (and stops if the pages are out of date)
            # RU: без --refresh параметр --dist только копирует (и останавливается, если страницы устарели)
            r = subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "build.py"), "--dist", tmp],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            out = pathlib.Path(tmp)
            files = {str(f.relative_to(out)) for f in out.rglob("*") if f.is_file()}
            self.assertIn("index.html", files)
            self.assertIn("ru/index.html", files)
            for name in files:
                self.assertTrue(name in ("index.html", "ru/index.html") or name.startswith("assets/"), name)
            # EN: every local link and the preview picture of the pages is among the published files
            # RU: каждая местная ссылка и картинка превью страниц есть среди опубликованных файлов
            site = self.cfg["site"].rstrip("/") + "/"
            for lang, path in PAGES.items():
                p = parse(path)
                for _, _, href in p.hrefs:
                    if re.match(r"(https?:|mailto:|#)", href):
                        continue
                    target = (out / path.relative_to(ROOT)).parent / href
                    self.assertTrue(target.resolve().is_file(), f"{lang}: {href} is not published")
                self.assertIn(p.meta["og:image"][len(site):], files, lang)

    def test_preview_template(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "og.py"), "--html", tmp],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            names = sorted(f.stem for f in pathlib.Path(tmp).glob("*.html"))
            self.assertEqual(names, sorted(pathlib.Path(x).stem for x in PICTURES))
            for f in pathlib.Path(tmp).glob("*.html"):
                text = f.read_text(encoding="utf-8")
                self.assertIsNone(re.search(r"\$\{?[a-z_]+\}?", text.replace("$ docker", "")), f.name)
                self.assertNotRegex(text, r"(https?:)?//[a-z0-9]", f"{f.name}: nothing from other sites")
                self.assertNotIn("<script", text, f.name)
                self.assertIn("<svg", text, f"{f.name}: the server rack from src/page.html")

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
