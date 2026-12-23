<a id="top"></a>

<p align="center">
  <a href="https://rnsnwk-afk.github.io/file-tidy/"><picture><source media="(max-width: 576px) and (prefers-color-scheme: light)" srcset="docs/look/compact-light.svg"><source media="(max-width: 576px)" srcset="docs/look/compact.svg"><source media="(prefers-color-scheme: light)" srcset="docs/look/cover-light.svg"><img src="docs/look/cover.svg" alt="Порядок в папке. Сортировка и поиск копий" width="100%"></picture></a>
</p>

<p align="center">
  <a href="#start"><img src="docs/look/open.svg" alt="Установка" height="42"></a> &nbsp;
  <a href="#usage"><img src="docs/look/start.svg" alt="Примеры" height="42"></a> &nbsp;
  <a href="#more"><img src="docs/look/all.svg" alt="Другие скрипты" height="42"></a>
</p>

<p align="center">
  <strong>Находит одинаковые файлы и раскладывает остальные по папкам. Ничего не удаляет, любое действие можно отменить.</strong>
</p>

<p align="center">
  <a href="https://github.com/rnsnwk-afk/file-tidy/actions/workflows/tests.yml"><img src="https://github.com/rnsnwk-afk/file-tidy/actions/workflows/tests.yml/badge.svg" alt="Тесты"></a>
  <img src="https://img.shields.io/badge/Python-3776AB?logo=python&amp;logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/SHA--256-2b6f72" alt="SHA-256">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-lightgrey" alt="MIT"></a>
</p>

<p align="center">
  <picture><source media="(prefers-color-scheme: light)" srcset="docs/look/flow-light.svg"><img src="docs/look/flow.svg" alt="Посмотри план · Разложи файлы · Отмени при нужде" width="100%"></picture>
</p>

<a id="demo"></a>

<p align="center">
  <img width="100%" src="docs/screen.webp" alt="Терминал: найдены две копии, остальные файлы разложены по папкам">
</p>

## <a><img src="docs/look/star.svg" width="34" alt="" align="absmiddle"></a>&nbsp; Что умеет

- **Сначала план.** Без `--apply` программа только показывает, что сделает.
- **Дубли по содержимому.** Одинаковые файлы находятся, даже если названы по-разному. Лишние уходят в `.tidy/дубли`, удаляете их вы сами.
- **Раскладка** по виду, по дате или по виду и году.
- **Отмена.** `undo` возвращает файлы на прежние места.
- **Защита.** Домашнюю папку и корень диска программа трогать откажется.

<a id="start"></a>

## <a><img src="docs/look/terminal.svg" width="34" alt="" align="absmiddle"></a>&nbsp; Установка

<p align="center">
  <picture><source media="(prefers-color-scheme: light)" srcset="docs/look/terminal-light.svg"><img src="docs/look/terminal.svg" alt="Как склонировать репозиторий" width="100%"></picture>
</p>

Нужен Python 3.12 или новее, сторонние библиотеки не требуются.

```bash
git clone https://github.com/rnsnwk-afk/file-tidy
cd file-tidy
```

<a id="usage"></a>

## <a><img src="docs/look/keys.svg" width="34" alt="" align="absmiddle"></a>&nbsp; Как пользоваться

```bash
python tidy.py dupes ~/Downloads            # показать копии
python tidy.py dupes ~/Downloads --apply    # убрать лишние
python tidy.py sort ~/Downloads --by both --apply
python tidy.py undo ~/Downloads
```

## <a><img src="docs/look/check.svg" width="34" alt="" align="absmiddle"></a>&nbsp; Тесты

```bash
python -m unittest discover -s tests
```

Лицензия MIT.

<p align="center">
  <img src="docs/look/line.svg" alt="" width="100%">
</p>

<details>

<summary><strong>Статистика проекта</strong></summary>

<p align="center">
  <a href="https://github.com/rnsnwk-afk/file-tidy/commits/main"><img src="https://img.shields.io/github/last-commit/rnsnwk-afk/file-tidy?style=flat&amp;color=f0644a" alt="Последний коммит"></a>
  <a href="https://github.com/rnsnwk-afk/file-tidy/stargazers"><img src="https://img.shields.io/github/stars/rnsnwk-afk/file-tidy?style=flat&amp;color=f0644a" alt="Звёзды"></a>
  <a href="https://github.com/rnsnwk-afk/file-tidy/forks"><img src="https://img.shields.io/github/forks/rnsnwk-afk/file-tidy?style=flat&amp;color=f0644a" alt="Форки"></a>
  <a href="https://github.com/rnsnwk-afk/file-tidy/issues"><img src="https://img.shields.io/github/issues/rnsnwk-afk/file-tidy?style=flat&amp;color=f0644a" alt="Открытые задачи"></a>
  <a href="https://github.com/rnsnwk-afk/file-tidy/"><img src="https://img.shields.io/github/repo-size/rnsnwk-afk/file-tidy?style=flat&amp;color=f0644a" alt="Размер репозитория"></a>
</p>

<p align="center">
  <a href="https://github.com/rnsnwk-afk/file-tidy/graphs/contributors"><picture><source media="(prefers-color-scheme: light)" srcset="docs/showcase/chart-light.svg"><img src="docs/showcase/chart.svg" alt="Языки и коммиты проекта" width="100%"></picture></a>
</p>

<p align="center">
  <a href="https://github.com/rnsnwk-afk/file-tidy/commits/main/"><picture><source media="(prefers-color-scheme: light)" srcset="docs/showcase/events-light.svg"><img src="docs/showcase/events.svg" alt="Коммиты за 30 дней" width="100%"></picture></a>
</p>

<p align="center">
  <a href="https://github.com/rnsnwk-afk/file-tidy/commits/main/"><picture><source media="(prefers-color-scheme: light)" srcset="docs/showcase/grid-light.svg"><img src="docs/showcase/grid.svg" alt="Календарь коммитов" width="100%"></picture></a>
</p>

<p align="center">
  <sub>Графики на 23.12.2026 · <a href="docs/showcase/">Галерея оформления</a></sub>
</p>

</details>

<a id="more"></a>

<h3 align="center">Другие скрипты</h3>

<p align="center">
  <a href="https://github.com/rnsnwk-afk/bank-report"><img src="docs/look/tile-bank-report.svg" alt="Отчёт по выписке" width="114"></a>
  <a href="https://github.com/rnsnwk-afk/table-cleaner"><img src="docs/look/tile-table-cleaner.svg" alt="Чистые таблицы" width="114"></a>
  <a href="https://github.com/rnsnwk-afk/photo-batch"><img src="docs/look/tile-photo-batch.svg" alt="Фото пачкой" width="114"></a>
  <a href="https://github.com/rnsnwk-afk/invoice-maker"><img src="docs/look/tile-invoice-maker.svg" alt="Счета и акты" width="114"></a>
  <a href="https://github.com/rnsnwk-afk/backup-keeper"><img src="docs/look/tile-backup-keeper.svg" alt="Резервные копии" width="114"></a>
  <a href="https://github.com/rnsnwk-afk/site-checker"><img src="docs/look/tile-site-checker.svg" alt="Проверка сайта" width="114"></a>
  <a href="https://github.com/rnsnwk-afk/price-watch"><img src="docs/look/tile-price-watch.svg" alt="Слежение за ценами" width="114"></a>
</p>

<p align="center">
  <a href="https://rnsnwk-afk.github.io/file-tidy/">Страница проекта</a> &nbsp;·&nbsp; <a href="https://rnsnwk-afk.github.io/rnsnwk-afk/?category=scripts#catalog">Скрипты</a> &nbsp;·&nbsp; <a href="https://github.com/rnsnwk-afk/file-tidy/discussions">Обсуждения</a> &nbsp;·&nbsp; <a href="https://github.com/rnsnwk-afk/file-tidy/releases/tag/showcase-2026.12">Скачать оформление</a>
</p>

<p align="center">
  <a href="https://github.com/rnsnwk-afk">Все проекты</a> · <a href="https://github.com/rnsnwk-afk/file-tidy/issues">Сообщить об ошибке</a> · <a href="LICENSE">MIT</a>
</p>

<p align="center">
  <a href="#top"><picture><source media="(prefers-color-scheme: light)" srcset="docs/look/footer-light.svg"><img src="docs/look/footer.svg" alt="Наверх" width="100%"></picture></a>
</p>
