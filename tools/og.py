#!/usr/bin/env python3
"""EN: Draw the link preview pictures from src/og.html with a headless Chrome or Chromium.

    python3 tools/og.py --html DIR    only write the filled-in pages to DIR (no browser needed)
    python3 tools/og.py               write the pages to a temporary folder and take the screenshots

  Pictures (committed, so neither the site build nor CI needs a browser):
    assets/og-en.png, assets/og-ru.png   1200x630, the preview Telegram, Discord, Slack and others show
                                         for https://play4cake.github.io/ and /ru/
    docs/social-preview.png              1280x640, for the repository page on GitHub: upload it by hand
                                         in Settings -> General -> Social preview

  Texts and section names come from tools/build.py and data/projects.json, the server rack from src/page.html.
  Run it again after changing those. Set CHROME=/path/to/browser if it is not found on PATH.
  The screenshots are saved without metadata: only the chunks of the image itself are kept.
RU: Рисует картинки для превью ссылок из src/og.html в Chrome или Chromium без окна.

    python3 tools/og.py --html DIR    только записать заполненные страницы в DIR (браузер не нужен)
    python3 tools/og.py               записать страницы во временную папку и сделать снимки

  Картинки (лежат в репо, поэтому ни сборке сайта, ни CI браузер не нужен):
    assets/og-en.png, assets/og-ru.png   1200x630, превью, которое показывают Telegram, Discord, Slack и другие
                                         для https://play4cake.github.io/ и /ru/
    docs/social-preview.png              1280x640, для страницы репозитория на GitHub: загрузите её вручную
                                         в Settings -> General -> Social preview

  Тексты и названия разделов берутся из tools/build.py и data/projects.json, серверная стойка из src/page.html.
  После их изменения запустите снова. Если браузера нет в PATH, задайте CHROME=/path/to/browser.
  Снимки сохраняются без метаданных: остаются только блоки самой картинки.
"""
import argparse
import importlib.util
import os
import pathlib
import re
import shutil
import string
import struct
import subprocess
import sys
import tempfile
import zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "src" / "og.html"
# EN: name: (language, width, height, output file)
# RU: имя: (язык, ширина, высота, файл результата)
PICTURES = {
    "og-en": ("en", 1200, 630, ROOT / "assets" / "og-en.png"),
    "og-ru": ("ru", 1200, 630, ROOT / "assets" / "og-ru.png"),
    "social-preview": ("en", 1280, 640, ROOT / "docs" / "social-preview.png"),
}
BROWSERS = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome")


def load_build():
    # EN: build.py holds the texts; loaded by path so that `python3 -I` works too
    # RU: тексты лежат в build.py; загружается по пути, чтобы работал и `python3 -I`
    spec = importlib.util.spec_from_file_location("build", ROOT / "tools" / "build.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def rack_svg():
    page = (ROOT / "src" / "page.html").read_text(encoding="utf-8")
    m = re.search(r'<div class="hero__art"[^>]*>\s*(<svg\b.*?</svg>)', page, re.S)
    if not m:
        sys.exit("src/page.html: the server rack picture (hero__art) was not found")
    return m.group(1)


def pages():
    b = load_build()
    cfg = b.load(b.PROJECTS)
    tpl = string.Template(TEMPLATE.read_text(encoding="utf-8"))
    host = cfg["site"].split("://", 1)[-1].rstrip("/")
    out = {}
    for name, (lang, w, h, _) in PICTURES.items():
        t = b.TEXT[lang]
        chips = "\n".join(f'    <li><span aria-hidden="true">{b.esc(s["emoji"])}</span> {b.esc(s[lang])}</li>'
                          for s in cfg["sections"])
        out[name] = tpl.substitute(
            lang=lang, w=w, h=h, login=b.esc(cfg["login"]), kicker=b.esc(t["kicker"]), lead=b.esc(t["lead"]),
            art=rack_svg(), chips=chips, host=b.esc(host + ("" if lang == "en" else "/ru/")),
            note=b.esc(t["og_note"]))
    return out


def find_browser():
    if os.environ.get("CHROME"):
        return os.environ["CHROME"]
    for name in BROWSERS:
        path = shutil.which(name)
        if path:
            return path
    sys.exit("no Chrome or Chromium found, set CHROME=/path/to/browser")


def png_size(data):
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise ValueError("not a PNG")
    return struct.unpack(">II", data[16:24])


def clean_png(data):
    """EN: Keep only the image itself (IHDR, PLTE and tRNS if any, IDAT, IEND) and recompress it at the highest level.
    RU: Оставляет только саму картинку (IHDR, PLTE и tRNS, если есть, IDAT, IEND) и пережимает её на высшем уровне.
    """
    pos, ihdr, palette, idat = 8, None, [], b""
    while pos < len(data):
        n, kind = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + n]
        if kind == b"IHDR":
            ihdr = body
        elif kind in (b"PLTE", b"tRNS"):
            palette.append((kind, body))
        elif kind == b"IDAT":
            idat += body
        pos += 12 + n

    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body) & 0xFFFFFFFF)

    raw = zlib.decompress(idat)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + b"".join(chunk(k, v) for k, v in palette)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def shoot(browser, html_path, w, h, out):
    with tempfile.TemporaryDirectory(prefix="og-profile-") as profile:
        shot = pathlib.Path(profile) / "shot.png"
        cmd = [browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
               "--no-default-browser-check", "--disable-extensions", "--mute-audio",
               f"--user-data-dir={profile}", "--force-device-scale-factor=1", f"--window-size={w},{h}",
               f"--screenshot={shot}", html_path.as_uri()]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if r.returncode != 0 or not shot.is_file():
            sys.exit(f"{browser} failed for {html_path.name}:\n{r.stderr[-2000:]}")
        data = clean_png(shot.read_bytes())
    if png_size(data) != (w, h):
        sys.exit(f"{out.name}: got {png_size(data)}, expected {(w, h)}")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    print(f"wrote {out.relative_to(ROOT)} {w}x{h}, {len(data) // 1024} KB")


def main():
    ap = argparse.ArgumentParser(description=__doc__[4:].split("\n\n")[0])
    ap.add_argument("--html", metavar="DIR", help="only write the filled-in pages to DIR")
    a = ap.parse_args()
    filled = pages()
    if a.html:
        d = pathlib.Path(a.html)
        d.mkdir(parents=True, exist_ok=True)
        for name, text in filled.items():
            (d / f"{name}.html").write_text(text, encoding="utf-8")
            print(f"wrote {d / name}.html")
        return
    browser = find_browser()
    with tempfile.TemporaryDirectory(prefix="og-pages-") as tmp:
        for name, (_, w, h, out) in PICTURES.items():
            page = pathlib.Path(tmp) / f"{name}.html"
            page.write_text(filled[name], encoding="utf-8")
            shoot(browser, page, w, h, out)


if __name__ == "__main__":
    main()
