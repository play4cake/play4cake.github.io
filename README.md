<p align="center"><img src="assets/banner.png" alt="play4cake.github.io" width="100%"></p>

<p align="center"><a href="#english">🇬🇧 English</a> · <a href="#russian">🇷🇺 Русский</a></p>

<p align="center">
  <img src="https://img.shields.io/badge/GitHub%20Pages-static-0b1a2e?logo=github&logoColor=white" alt="GitHub Pages">
  <img src="https://img.shields.io/badge/HTML%20%2B%20CSS-no%20scripts-3fd0c9" alt="HTML and CSS, no scripts">
  <img src="https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white" alt="Python 3">
  <img src="https://img.shields.io/badge/languages-EN%20%7C%20RU-4b5563" alt="English and Russian">
  <img src="https://img.shields.io/badge/license-MIT-lightgrey" alt="MIT">
</p>

<a id="contents"></a>

## 📖 Contents · Содержание

| 🇬🇧 English | 🇷🇺 Русский |
| --- | --- |
| [🌐 play4cake.github.io](#english) | [🌐 play4cake.github.io](#russian) |
| [🧩 How it is made](#en-how) | [🧩 Как устроено](#ru-how) |
| [✏️ Change the page](#en-change) | [✏️ Как поменять страницу](#ru-change) |
| [📄 License](#en-license) | [📄 Лицензия](#ru-license) |

<a id="english"></a>

# 🌐 play4cake.github.io

The source of **[play4cake.github.io](https://play4cake.github.io)**: one page with all my open-source projects, grouped by topic, in English and [Russian](https://play4cake.github.io/ru/). Game servers, self-hosting tools, Grafana dashboards and Linux desktop fixes.

The page is plain HTML and CSS. No scripts, no cookies, no trackers, nothing is loaded from other sites.

<a id="en-how"></a>

## 🧩 How it is made

| File | What it is |
| --- | --- |
| `data/projects.json` | Written by hand: sections, order, titles, EN and RU texts, tags |
| `data/github.json` | Saved from the GitHub API: stars, language, last update, latest release |
| `src/page.html` | Page template |
| `assets/style.css` | Styles, colours from the profile banner |
| `tools/build.py` | Builds `index.html` and `ru/index.html` from the files above. Python 3, standard library only |
| `src/og.html` | Template of the link preview picture |
| `tools/og.py` | Draws the preview pictures with a headless Chrome or Chromium: `assets/og-en.png` and `assets/og-ru.png` (1200×630), `docs/social-preview.png` (1280×640) |
| `tests/test_site.py` | Checks the pages: well-formed HTML, every project linked, nothing loaded from other sites, preview pictures without metadata |
| `.github/workflows/pages.yml` | Publishes the site to GitHub Pages |

**Publishing.** The `Pages` workflow fetches fresh stars and releases from the GitHub API, builds the pages, runs the checks and publishes only `index.html`, `ru/` and `assets/`. It runs after every push to `main`, every day at 04:23 UTC and on demand (Actions → Pages → Run workflow). Nothing is committed: `data/github.json` in the repository is a snapshot, the live site gets fresh data. If the API or a check fails, nothing is published and the site stays as it was.

One-time setting for this: Settings → Pages → Build and deployment → Source: **GitHub Actions**.

GitHub turns off scheduled workflows in a public repository after 60 days without activity and sends an e-mail about it. **Enable workflow** on the Actions tab turns it back on.

**Link previews.** Telegram, Discord and others show `assets/og-en.png` or `assets/og-ru.png`, depending on the page. `docs/social-preview.png` is for links to this repository on GitHub: upload it in Settings → General → Social preview.

<a id="en-change"></a>

## ✏️ Change the page

```bash
# texts, order, a new project: edit data/projects.json, then
python3 tools/build.py

# fresh stars and releases from GitHub (60 requests per hour without a token)
python3 tools/build.py --refresh

# preview pictures, after changing texts, sections or src/og.html (needs Chrome or Chromium)
python3 tools/og.py

# checks, the same as in CI
python3 tools/build.py --check
python3 -m unittest discover -s tests -v
bash tools/audit.sh
```

`--refresh` also prints the public repositories that are not on the page yet.

<a id="en-license"></a>

## 📄 License

[MIT](LICENSE).

<p align="right"><a href="#contents">↑ Contents</a></p>

---

<a id="russian"></a>

# 🌐 play4cake.github.io

Исходники **[play4cake.github.io](https://play4cake.github.io/ru/)**: одна страница со всеми моими открытыми проектами по темам, на русском и [английском](https://play4cake.github.io). Игровые серверы, инструменты для селфхостинга, дашборды Grafana и исправления для Linux на ПК.

Страница — обычные HTML и CSS. Без скриптов, cookies и счётчиков, ничего не грузится с других сайтов.

<a id="ru-how"></a>

## 🧩 Как устроено

| Файл | Что это |
| --- | --- |
| `data/projects.json` | Пишется руками: разделы, порядок, названия, тексты EN и RU, метки |
| `data/github.json` | Сохраняется из GitHub API: звёзды, язык, последнее обновление, последний релиз |
| `src/page.html` | Шаблон страницы |
| `assets/style.css` | Стили, цвета из баннера профиля |
| `tools/build.py` | Собирает `index.html` и `ru/index.html` из файлов выше. Python 3, только стандартная библиотека |
| `src/og.html` | Шаблон картинки для превью ссылки |
| `tools/og.py` | Рисует картинки превью в Chrome или Chromium без окна: `assets/og-en.png` и `assets/og-ru.png` (1200×630), `docs/social-preview.png` (1280×640) |
| `tests/test_site.py` | Проверяет страницы: HTML без ошибок, все проекты на месте, ничего не грузится с других сайтов, в картинках превью нет метаданных |
| `.github/workflows/pages.yml` | Публикует сайт на GitHub Pages |

**Публикация.** Workflow `Pages` берёт свежие звёзды и релизы из GitHub API, собирает страницы, прогоняет проверки и публикует только `index.html`, `ru/` и `assets/`. Запускается после каждого push в `main`, каждый день в 04:23 UTC и вручную (Actions → Pages → Run workflow). Ничего не коммитится: `data/github.json` в репозитории — снимок, а на живой сайт идут свежие данные. Если API или проверка упадут, ничего не публикуется и сайт остаётся как был.

Для этого один раз выставлено: Settings → Pages → Build and deployment → Source: **GitHub Actions**.

GitHub выключает расписание в публичном репозитории, если в нём 60 дней не было активности, и присылает об этом письмо. Включить обратно — **Enable workflow** на вкладке Actions.

**Превью ссылок.** Telegram, Discord и другие показывают `assets/og-ru.png` или `assets/og-en.png`, смотря какая страница. `docs/social-preview.png` — для ссылок на этот репозиторий на GitHub: загружается в Settings → General → Social preview.

<a id="ru-change"></a>

## ✏️ Как поменять страницу

```bash
# тексты, порядок, новый проект: правим data/projects.json, затем
python3 tools/build.py

# свежие звёзды и релизы с GitHub (без токена — 60 запросов в час)
python3 tools/build.py --refresh

# картинки превью, после правки текстов, разделов или src/og.html (нужен Chrome или Chromium)
python3 tools/og.py

# проверки, те же, что в CI
python3 tools/build.py --check
python3 -m unittest discover -s tests -v
bash tools/audit.sh
```

`--refresh` заодно показывает публичные репозитории, которых ещё нет на странице.

<a id="ru-license"></a>

## 📄 Лицензия

[MIT](LICENSE).

<p align="right"><a href="#contents">↑ Содержание</a></p>
