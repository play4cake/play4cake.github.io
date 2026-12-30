#!/usr/bin/env python3
"""EN: Build the play4cake.github.io pages: index.html (English) and ru/index.html (Russian).

    python3 tools/build.py             build the pages from data/projects.json and data/github.json
    python3 tools/build.py --refresh   first save fresh public data from the GitHub REST API to data/github.json
    python3 tools/build.py --check     build in memory and exit 1 if the committed pages are out of date (CI)
    python3 tools/build.py --dist DIR  copy only the published files (PUBLISH below) to DIR; stops if the pages
                                       are out of date. With --refresh: fetch, build, then copy (GitHub Actions)

  data/projects.json is written by hand: sections, order, titles, EN/RU texts, tags.
  data/github.json is a snapshot: stars, language, last push, latest release. The pages are built only from
  these two files, so the same data always gives the same HTML.

  Standard library only. GITHUB_TOKEN is optional: without it the API allows 60 requests per hour, a refresh
  needs one request plus one per project.
RU: Собирает страницы play4cake.github.io: index.html (английская) и ru/index.html (русская).

    python3 tools/build.py             собрать страницы из data/projects.json и data/github.json
    python3 tools/build.py --refresh   сначала сохранить свежие публичные данные из GitHub REST API в data/github.json
    python3 tools/build.py --check     собрать в памяти и выйти с кодом 1, если страницы в репо устарели (CI)
    python3 tools/build.py --dist DIR  скопировать в DIR только публикуемые файлы (PUBLISH ниже); останавливается,
                                       если страницы устарели. С --refresh: скачать, собрать, скопировать (GitHub Actions)

  data/projects.json пишется вручную: разделы, порядок, названия, тексты EN/RU, теги.
  data/github.json это снимок: звёзды, язык, последний push, последний релиз. Страницы собираются только из
  этих двух файлов, поэтому из одних и тех же данных всегда получается один и тот же HTML.

  Только стандартная библиотека. GITHUB_TOKEN необязателен: без него API даёт 60 запросов в час, а обновлению
  нужен один запрос плюс по одному на проект.
"""
import argparse
import datetime as dt
import html
import json
import os
import pathlib
import shutil
import string
import sys
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROJECTS = ROOT / "data" / "projects.json"
GITHUB = ROOT / "data" / "github.json"
TEMPLATE = ROOT / "src" / "page.html"
OUT = {"en": ROOT / "index.html", "ru": ROOT / "ru" / "index.html"}
# EN: What GitHub Pages serves. Everything else (data, src, tools, tests) stays in the repository only.
# RU: Что отдаёт GitHub Pages. Всё остальное (data, src, tools, tests) остаётся только в репозитории.
PUBLISH = ("index.html", "ru/index.html", "assets")
# EN: Link preview pictures, drawn by tools/og.py
# RU: Картинки для превью ссылок, их рисует tools/og.py
OG_IMAGE = {"en": "assets/og-en.png", "ru": "assets/og-ru.png"}
OG_SIZE = (1200, 630)
API = "https://api.github.com"

# EN: Colours GitHub uses for these languages.
# RU: Цвета, которыми GitHub обозначает эти языки.
LANG_COLORS = {"Shell": "#89e051", "Python": "#3572a5", "JavaScript": "#f1e05a", "C#": "#178600",
               "HTML": "#e34c26", "CSS": "#663399", "Go": "#00add8", "Rust": "#dea584"}
MONTHS = {"en": "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(),
          "ru": "янв фев мар апр мая июн июл авг сен окт ноя дек".split()}

TEXT = {
    "en": {
        "og_locale": "en_US",
        "title": "play4cake · self-hosting, game servers and small tools",
        "description": "Open-source projects by play4cake: game servers for Docker and Podman, self-hosting "
                       "tools, Grafana dashboards and Linux desktop fixes.",
        "skip": "Skip to the projects",
        "kicker": "$ docker · podman · linuxgsm · systemd",
        "lead": "Self-hosting, game servers and small tools that save clicks.",
        "sub": "Open source, documented in English and Russian, made for my own servers and desktops.",
        "btn_github": "GitHub profile",
        "btn_steam": "Steam",
        "stat_projects": "projects",
        "stat_releases": "with a release",
        "stat_stars": "stars",
        "stat_updated": "data from GitHub",
        "toc_label": "Sections",
        "other_lang": "ru/index.html",
        "other_lang_name": "Русский",
        "other_lang_short": "RU",
        "other_hreflang": "ru",
        "release": "Latest release",
        "pre": "pre",
        "no_release": "no release",
        "updated": "updated",
        "stars_title": "stars on GitHub",
        "footer_made": "Plain HTML and CSS: no cookies, no trackers, no scripts, nothing loaded from other sites.",
        "footer_source": "Source of this page",
        "footer_data": "Project data from the GitHub API as of",
        "footer_license": "MIT license",
        "og_alt": "play4cake: self-hosting, game servers and small tools. Open-source projects in English and Russian.",
        "og_note": "open source · EN / RU",
    },
    "ru": {
        "og_locale": "ru_RU",
        "title": "play4cake · селфхостинг, игровые серверы и небольшие утилиты",
        "description": "Открытые проекты play4cake: игровые серверы для Docker и Podman, инструменты для "
                       "селфхостинга, дашборды Grafana и исправления для Linux на ПК.",
        "skip": "Перейти к проектам",
        "kicker": "$ docker · podman · linuxgsm · systemd",
        "lead": "Селфхостинг, игровые серверы и небольшие утилиты, которые экономят клики.",
        "sub": "Открытый код, описания на русском и английском, всё сделано для своих серверов и ПК.",
        "btn_github": "Профиль на GitHub",
        "btn_steam": "Steam",
        "stat_projects": "проекты",
        "stat_releases": "с релизом",
        "stat_stars": "звёзды",
        "stat_updated": "данные GitHub",
        "toc_label": "Разделы",
        "other_lang": "../index.html",
        "other_lang_name": "English",
        "other_lang_short": "EN",
        "other_hreflang": "en",
        "release": "Последний релиз",
        "pre": "pre",
        "no_release": "без релиза",
        "updated": "обновлён",
        "stars_title": "звёзды на GitHub",
        "footer_made": "Обычные HTML и CSS: без cookies, без счётчиков, без скриптов, ничего не грузится с других сайтов.",
        "footer_source": "Исходники этой страницы",
        "footer_data": "Данные о проектах из GitHub API на",
        "footer_license": "лицензия MIT",
        "og_alt": "play4cake: селфхостинг, игровые серверы и небольшие утилиты. Открытые проекты на русском и английском.",
        "og_note": "открытый код · RU / EN",
    },
}


def esc(s):
    return html.escape(str(s), quote=True)


def fmt_date(iso, lang):
    d = dt.date.fromisoformat(iso[:10])
    m = MONTHS[lang][d.month - 1]
    return f"{m} {d.day}, {d.year}" if lang == "en" else f"{d.day} {m} {d.year}"


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def wanted_repos(cfg):
    names = [p["repo"] for s in cfg["sections"] for p in s["projects"]]
    dup = sorted({n for n in names if names.count(n) > 1})
    if dup:
        sys.exit("listed twice in data/projects.json: " + ", ".join(dup))
    return names


# --- refresh: GitHub REST API -> data/github.json · обновление: GitHub REST API -> data/github.json ---

def api(path):
    req = urllib.request.Request(API + path, headers={
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "github-pages-site-build",
    })
    auth = os.environ.get("GITHUB_TOKEN", "").strip()
    if auth:
        # EN: not sent again if GitHub redirects the request
        # RU: не отправляется повторно, если GitHub перенаправит запрос
        req.add_unredirected_header("Authorization", "Bearer " + auth)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"GitHub API {path}: HTTP {e.code} {e.reason}")


def refresh(cfg):
    login = cfg["login"]
    repos = api(f"/users/{login}/repos?per_page=100&type=owner&sort=full_name")
    public = {r["name"]: r for r in repos if not r.get("private")}
    names = wanted_repos(cfg)
    missing = [n for n in names if n not in public]
    if missing:
        sys.exit("not public on GitHub: " + ", ".join(missing))
    skip = {login, f"{login}.github.io"}
    for n in sorted(public):
        r = public[n]
        if n not in names and n not in skip and not r.get("fork") and not r.get("archived"):
            # EN: in GitHub Actions the note is shown on the run page
            # RU: в GitHub Actions это сообщение видно на странице запуска
            mark = "::notice::" if os.environ.get("GITHUB_ACTIONS") == "true" else "note: "
            print(f"{mark}public repo {n} is not on the page yet (add it to data/projects.json)", file=sys.stderr)
    out = {"fetched_at": dt.datetime.now(dt.timezone.utc).date().isoformat(), "repos": {}}
    for n in names:
        r = public[n]
        rel = api(f"/repos/{login}/{n}/releases?per_page=1")
        release = None
        if rel:
            x = rel[0]
            release = {"tag": x["tag_name"], "date": (x.get("published_at") or x["created_at"])[:10],
                       "prerelease": bool(x.get("prerelease"))}
        out["repos"][n] = {"stars": r["stargazers_count"], "language": r.get("language"),
                           "pushed_at": r["pushed_at"][:10], "archived": bool(r.get("archived")),
                           "release": release}
    GITHUB.write_text(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"saved {GITHUB.relative_to(ROOT)}: {len(names)} repos, {out['fetched_at']}")


# --- build: data -> HTML · сборка: данные -> HTML ---

def card(p, info, cfg, lang):
    t = TEXT[lang]
    url = f"https://github.com/{cfg['login']}/{p['repo']}"
    rel = info.get("release")
    if rel:
        cls = "rel rel--pre" if rel["prerelease"] else "rel"
        tip = f"{t['release']}: {rel['tag']} · {fmt_date(rel['date'], lang)}"
        label = esc(rel["tag"]) + (f' <span class="rel__pre">{t["pre"]}</span>' if rel["prerelease"] else "")
        rel_html = f'<span class="{cls}" title="{esc(tip)}">{label}</span>'
    else:
        rel_html = f'<span class="rel rel--none">{esc(t["no_release"])}</span>'
    tags = "".join(f"<li>{esc(x)}</li>" for x in p.get("tags", []))
    foot = []
    if info.get("language"):
        color = LANG_COLORS.get(info["language"], "#8fb7d6")
        foot.append(f'<span class="lang"><span class="dot" style="--c:{color}"></span>{esc(info["language"])}</span>')
    if int(info.get("stars") or 0):
        foot.append(f'<span class="stars" title="{esc(t["stars_title"])}">★ {int(info["stars"])}</span>')
    foot.append(f'<span class="upd">{esc(t["updated"])} {esc(fmt_date(info["pushed_at"], lang))}</span>')
    return (
        '<article class="card">\n'
        '  <div class="card__head">\n'
        f'    <span class="card__emoji" aria-hidden="true">{esc(p["emoji"])}</span>\n'
        f'    <h3 class="card__title"><a href="{esc(url)}">{esc(p["title"])}</a></h3>\n'
        f'    {rel_html}\n'
        '  </div>\n'
        f'  <p class="card__repo">{esc(cfg["login"])}/{esc(p["repo"])}</p>\n'
        f'  <p class="card__desc">{esc(p[lang])}</p>\n'
        f'  <ul class="tags">{tags}</ul>\n'
        f'  <div class="card__foot">{"".join(foot)}</div>\n'
        '</article>'
    )


def render(lang, cfg, gh, tpl):
    t = TEXT[lang]
    repos = gh["repos"]
    names = wanted_repos(cfg)
    gone = [n for n in names if n not in repos]
    if gone:
        sys.exit("no GitHub data for: " + ", ".join(gone) + " (run with --refresh)")
    toc, sections = [], []
    for s in cfg["sections"]:
        n = len(s["projects"])
        toc.append(f'<li><a href="#{esc(s["id"])}"><span aria-hidden="true">{esc(s["emoji"])}</span> '
                   f'{esc(s[lang])} <span class="toc__n">{n}</span></a></li>')
        cards = "\n".join(card(p, repos[p["repo"]], cfg, lang) for p in s["projects"])
        sections.append(
            f'<section class="group" id="{esc(s["id"])}" aria-labelledby="{esc(s["id"])}-h">\n'
            '<div class="group__head">\n'
            f'  <h2 id="{esc(s["id"])}-h"><span aria-hidden="true">{esc(s["emoji"])}</span> {esc(s[lang])}'
            f' <span class="group__n">{n}</span></h2>\n'
            f'  <p class="group__note">{esc(s[lang + "_note"])}</p>\n'
            '</div>\n'
            # EN: 2 or 4 cards: two per row on wide screens, so no card is left alone on the last row
            # RU: 2 или 4 карточки: по две в ряд на широких экранах, чтобы в последнем ряду не оставалась одна
            f'<div class="{"cards cards--pairs" if n in (2, 4) else "cards"}">\n{cards}\n</div>\n'
            '</section>'
        )
    site = cfg["site"].rstrip("/")
    page_url = site + ("/" if lang == "en" else "/ru/")
    values = {
        "lang": lang,
        "root": "" if lang == "en" else "../",
        "title": esc(t["title"]),
        "description": esc(t["description"]),
        "canonical": esc(page_url),
        "url_en": esc(site + "/"),
        "url_ru": esc(site + "/ru/"),
        "og_image": esc(f"{site}/{OG_IMAGE[lang]}"),
        "og_width": str(OG_SIZE[0]),
        "og_height": str(OG_SIZE[1]),
        "og_alt": esc(t["og_alt"]),
        "og_locale": t["og_locale"],
        "skip": esc(t["skip"]),
        "login": esc(cfg["login"]),
        "kicker": esc(t["kicker"]),
        "lead": esc(t["lead"]),
        "sub": esc(t["sub"]),
        "github_url": esc(cfg["links"]["github"]),
        "steam_url": esc(cfg["links"]["steam"]),
        "btn_github": esc(t["btn_github"]),
        "btn_steam": esc(t["btn_steam"]),
        "other_lang": esc(t["other_lang"]),
        "other_lang_name": esc(t["other_lang_name"]),
        "other_lang_short": esc(t["other_lang_short"]),
        "other_hreflang": t["other_hreflang"],
        "n_projects": str(len(names)),
        "n_releases": str(sum(1 for n in names if repos[n].get("release"))),
        "n_stars": str(sum(int(repos[n].get("stars") or 0) for n in names)),
        "updated": esc(fmt_date(gh["fetched_at"], lang)),
        "updated_iso": esc(gh["fetched_at"]),
        "stat_projects": esc(t["stat_projects"]),
        "stat_releases": esc(t["stat_releases"]),
        "stat_stars": esc(t["stat_stars"]),
        "stat_updated": esc(t["stat_updated"]),
        "toc_label": esc(t["toc_label"]),
        "toc": "\n".join(toc),
        "sections": "\n\n".join(sections),
        "source_url": esc(f"https://github.com/{cfg['login']}/{cfg['login']}.github.io"),
        "footer_made": esc(t["footer_made"]),
        "footer_source": esc(t["footer_source"]),
        "footer_data": esc(t["footer_data"]),
        "footer_license": esc(t["footer_license"]),
    }
    return string.Template(tpl).substitute(values)


def dist(target):
    target = pathlib.Path(target).resolve()
    if target.exists() and any(target.iterdir()):
        sys.exit(f"{target} is not empty")
    for item in PUBLISH:
        src = ROOT / item
        if src.is_dir():
            shutil.copytree(src, target / item)
        else:
            (target / item).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, target / item)
    files = sorted(str(f.relative_to(target)) for f in target.rglob("*") if f.is_file())
    print(f"copied {len(files)} files to {target}: " + ", ".join(files))


def main():
    ap = argparse.ArgumentParser(description=__doc__[4:].split("\n\n")[0])
    ap.add_argument("--refresh", action="store_true", help="fetch fresh data from the GitHub API first")
    ap.add_argument("--check", action="store_true", help="fail if the committed pages are out of date")
    ap.add_argument("--dist", metavar="DIR", help="copy the published files to DIR")
    a = ap.parse_args()
    if a.check and (a.refresh or a.dist):
        ap.error("--check builds in memory only, it does not go with --refresh or --dist")
    cfg = load(PROJECTS)
    if a.refresh:
        refresh(cfg)
    gh = load(GITHUB)
    tpl = TEMPLATE.read_text(encoding="utf-8")
    # EN: --check, and --dist without --refresh, only compare: the committed pages are never rewritten by them
    # RU: --check и --dist без --refresh только сравнивают: страницы в репо они никогда не переписывают
    compare = a.check or (a.dist and not a.refresh)
    stale = []
    for lang, path in OUT.items():
        page = render(lang, cfg, gh, tpl)
        if compare:
            if not path.exists() or path.read_text(encoding="utf-8") != page:
                stale.append(str(path.relative_to(ROOT)))
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(page, encoding="utf-8")
        print(f"wrote {path.relative_to(ROOT)}")
    if stale:
        sys.exit("out of date, run python3 tools/build.py: " + ", ".join(stale))
    if a.check:
        print("pages are up to date")
    if a.dist:
        dist(a.dist)


if __name__ == "__main__":
    main()
