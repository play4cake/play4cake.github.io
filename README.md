<p align="center"><img src="assets/banner.png" alt="play4cake.github.io" width="100%"></p>

<p align="center"><a href="#english">🇬🇧 English</a> · <a href="#russian">🇷🇺 Русский</a></p>

<p align="center">
  <a href="https://github.com/play4cake/play4cake.github.io/actions/workflows/pages.yml"><img src="https://img.shields.io/github/actions/workflow/status/play4cake/play4cake.github.io/pages.yml?branch=main&amp;label=Pages&amp;style=flat-square&amp;labelColor=12293f" alt="Pages workflow"></a>
  <a href="https://github.com/play4cake/play4cake.github.io/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/play4cake/play4cake.github.io/ci.yml?branch=main&amp;label=CI&amp;style=flat-square&amp;labelColor=12293f" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/play4cake/play4cake.github.io?style=flat-square&amp;labelColor=12293f&amp;color=8fb7d6" alt="License: MIT"></a>
  <img src="docs/badges/github-pages.svg" alt="GitHub Pages">
  <img src="docs/badges/html-css.svg" alt="HTML and CSS, no scripts">
  <img src="docs/badges/python.svg" alt="Python 3">
  <img src="docs/badges/languages.svg" alt="English and Russian">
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

<p align="center"><a href="https://play4cake.github.io"><img src="docs/page-en.png" alt="Screenshot of the English page: header, number of projects, releases and stars, list of sections, first project cards" width="85%"></a><br><sub>Screenshot of the page, data of December 28, 2026</sub></p>

<a id="en-how"></a>

## 🧩 How it is made

<p align="center"><img src="docs/how-it-works.png" alt="How the page is published: data/projects.json and src/page.html, the Pages workflow with refresh, tests, dist and deploy, GitHub REST API, the English and Russian pages" width="100%"></p>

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
| `tools/render-images.sh` | Draws `docs/how-it-works.png` for this README. The pictures in `docs/` are not published on the site |

**Publishing.** The `Pages` workflow fetches fresh stars and releases from the GitHub API, builds the pages, runs the checks and publishes only `index.html`, `ru/` and `assets/`. It runs after every push to `main`, every day at 04:23 UTC and on demand (Actions → Pages → Run workflow).

Nothing is committed: `data/github.json` in the repository is a snapshot, the live site gets fresh data. If the API or a check fails, nothing is published and the site stays as it was.

One-time setting for this: Settings → Pages → Build and deployment → Source: **GitHub Actions**.

GitHub turns off scheduled workflows in a public repository after 60 days without activity and sends an e-mail about it. **Enable workflow** on the Actions tab turns it back on.

**Link previews.** Telegram, Discord and others show `assets/og-en.png` or `assets/og-ru.png`, depending on the page. `docs/social-preview.png` is for links to this repository on GitHub: upload it in Settings → General → Social preview.

<a id="en-change"></a>

## ✏️ Change the page

**Texts, order, a new project.** Edit `data/projects.json`, then build the pages:

```bash
python3 tools/build.py
```

**Fresh stars and releases** from GitHub:

```bash
python3 tools/build.py --refresh
```

Without a token GitHub allows 60 requests per hour. `--refresh` also prints the public repositories that are not on the page yet.

**Preview pictures,** after changing texts, sections or `src/og.html`:

```bash
python3 tools/og.py
```

This needs Chrome or Chromium.

**Checks,** the same as in CI:

```bash
python3 tools/build.py --check
python3 -m unittest discover -s tests -v
bash tools/audit.sh
```

<a id="en-license"></a>

## 📄 License

[MIT](LICENSE).

<p align="right"><a href="#contents">↑ Contents</a></p>

---

<a id="russian"></a>

# 🌐 play4cake.github.io

Исходники **[play4cake.github.io](https://play4cake.github.io/ru/)**: одна страница со всеми моими открытыми проектами по темам, на русском и [английском](https://play4cake.github.io). Игровые серверы, инструменты для селфхостинга, дашборды Grafana и исправления для Linux на ПК.

Страница сделана на обычных HTML и CSS. Без скриптов, cookies и счётчиков, ничего не грузится с других сайтов.

<p align="center"><a href="https://play4cake.github.io/ru/"><img src="docs/page-ru.png" alt="Скриншот русской страницы: шапка, число проектов, релизов и звёзд, список разделов, первые карточки проектов" width="85%"></a><br><sub>Скриншот страницы, данные на 28 декабря 2026</sub></p>

<a id="ru-how"></a>

## 🧩 Как устроено

<p align="center"><img src="docs/how-it-works.png" alt="Как публикуется страница: data/projects.json и src/page.html, workflow Pages с обновлением данных, проверками, сборкой и публикацией, GitHub REST API, английская и русская страницы" width="100%"></p>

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
| `tools/render-images.sh` | Рисует `docs/how-it-works.png` для этого README. Картинки из `docs/` на сайт не попадают |

**Публикация.** Workflow `Pages` берёт свежие звёзды и релизы из GitHub API, собирает страницы, прогоняет проверки и публикует только `index.html`, `ru/` и `assets/`. Запускается после каждого push в `main`, каждый день в 04:23 UTC и вручную (Actions → Pages → Run workflow).

Ничего не коммитится: в репозитории лежит снимок `data/github.json`, а на живой сайт идут свежие данные. Если API или проверка упадут, ничего не публикуется и сайт остаётся как был.

Для этого один раз выставлено: Settings → Pages → Build and deployment → Source: **GitHub Actions**.

GitHub выключает расписание в публичном репозитории, если в нём 60 дней не было активности, и присылает об этом письмо. Кнопка **Enable workflow** на вкладке Actions включает его обратно.

**Превью ссылок.** Telegram, Discord и другие показывают `assets/og-ru.png` или `assets/og-en.png`, смотря какая страница. `docs/social-preview.png` нужна для ссылок на этот репозиторий на GitHub: загрузите её в Settings → General → Social preview.

<a id="ru-change"></a>

## ✏️ Как поменять страницу

**Тексты, порядок, новый проект.** Поправьте `data/projects.json`, затем соберите страницы:

```bash
python3 tools/build.py
```

**Свежие звёзды и релизы** с GitHub:

```bash
python3 tools/build.py --refresh
```

Без токена GitHub разрешает 60 запросов в час. `--refresh` заодно показывает публичные репозитории, которых ещё нет на странице.

**Картинки превью,** после правки текстов, разделов или `src/og.html`:

```bash
python3 tools/og.py
```

Нужен Chrome или Chromium.

**Проверки,** те же, что в CI:

```bash
python3 tools/build.py --check
python3 -m unittest discover -s tests -v
bash tools/audit.sh
```

<a id="ru-license"></a>

## 📄 Лицензия

[MIT](LICENSE).

<p align="right"><a href="#contents">↑ Содержание</a></p>
