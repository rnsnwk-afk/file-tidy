#!/usr/bin/env python3
"""Наводит порядок в папке: находит одинаковые файлы и раскладывает остальные по папкам.

Ничего не удаляет. Без --apply только показывает план, любое действие можно отменить.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

SERVICE = ".tidy"
KINDS = {
    "Фото": "jpg jpeg png webp gif heic heif bmp tif tiff raw cr2 nef arw dng svg",
    "Видео": "mp4 mov avi mkv webm m4v 3gp",
    "Музыка": "mp3 wav flac ogg m4a aac opus",
    "Документы": "pdf doc docx odt rtf txt md epub fb2 djvu pages",
    "Таблицы": "xls xlsx ods csv tsv numbers",
    "Презентации": "ppt pptx odp key",
    "Архивы": "zip rar 7z tar gz bz2 xz tgz",
    "Программы": "exe msi apk dmg pkg deb rpm appimage",
    "Код": "py js ts html css json xml yml yaml toml sql sh",
}
KIND_OF = {ext: kind for kind, exts in KINDS.items() for ext in exts.split()}
COPY_NAME = re.compile(r"(\(\d+\)|[ _-](копия|copy)( \d+)?| — копия)$", re.IGNORECASE)


def human(size: float) -> str:
    for unit in ("Б", "КБ", "МБ", "ГБ"):
        if size < 1024 or unit == "ГБ":
            return f"{size:.0f} {unit}" if unit == "Б" else f"{size:.1f} {unit}".replace(".", ",")
        size /= 1024
    return ""


def files_in(root: Path, recursive: bool = True) -> list[Path]:
    """Обычные файлы без скрытых и без ссылок."""
    found = []
    for folder, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".")) if recursive else []
        for name in sorted(names):
            path = Path(folder, name)
            if not name.startswith(".") and path.is_file() and not path.is_symlink():
                found.append(path)
    return found


def digest(path: Path, limit: int | None = None) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        if limit:
            h.update(f.read(limit))
        else:
            while chunk := f.read(1 << 20):
                h.update(chunk)
    return h.hexdigest()


def find_duplicates(root: Path, warn=lambda text: None) -> list[list[Path]]:
    """Группы одинаковых файлов. Первым в группе идёт тот, который стоит оставить."""

    def split(groups, key):
        for group in groups:
            parts = defaultdict(list)
            for path in group:
                try:
                    parts[key(path)].append(path)
                except OSError as e:
                    warn(f"Не прочитан {path}: {e.strerror}")
            yield from (p for p in parts.values() if len(p) > 1)

    unique, seen = [], set()
    for path in files_in(root):
        stat = path.stat()
        # жёсткие ссылки указывают на одни и те же данные: места они не занимают
        if stat.st_size and (stat.st_dev, stat.st_ino) not in seen:
            seen.add((stat.st_dev, stat.st_ino))
            unique.append(path)
    # от дешёвой проверки к дорогой: размер, начало файла, файл целиком
    groups = split([unique], lambda p: p.stat().st_size)
    groups = split(groups, lambda p: digest(p, 65536))
    groups = split(groups, digest)

    def worth(path: Path):
        return bool(COPY_NAME.search(path.stem)), path.stat().st_mtime, len(str(path)), str(path)

    return sorted((sorted(g, key=worth) for g in groups), key=lambda g: -g[0].stat().st_size * (len(g) - 1))


def free_name(target: Path, taken: set[Path]) -> Path:
    candidate, n = target, 2
    while candidate in taken or candidate.exists():
        candidate = target.with_name(f"{target.stem} ({n}){target.suffix}")
        n += 1
    taken.add(candidate)
    return candidate


def plan_duplicates(root: Path, groups: list[list[Path]]) -> list[tuple[Path, Path]]:
    box, taken = root / SERVICE / "дубли" / f"{datetime.now():%Y-%m-%d %H-%M-%S}", set()
    return [(p, free_name(box / p.relative_to(root), taken)) for g in groups for p in g[1:]]


def plan_sort(root: Path, by: str) -> list[tuple[Path, Path]]:
    moves, taken = [], set()
    for path in files_in(root, recursive=False):
        changed = datetime.fromtimestamp(path.stat().st_mtime)
        kind = KIND_OF.get(path.suffix.lower().lstrip("."), "Прочее")
        folder = {"type": Path(kind), "date": Path(f"{changed:%Y}", f"{changed:%m}"), "both": Path(kind, f"{changed:%Y}")}[by]
        moves.append((path, free_name(root / folder / path.name, taken)))
    return moves


def apply(root: Path, moves: list[tuple[Path, Path]], title: str) -> int:
    """Переносит файлы и записывает каждый шаг, чтобы его можно было отменить."""
    if not moves:
        return 0
    logs = root / SERVICE / "журнал"
    logs.mkdir(parents=True, exist_ok=True)
    log = logs / f"{datetime.now():%Y-%m-%d %H-%M-%S-%f}.jsonl"
    done = 0
    with log.open("w", encoding="utf-8") as f:
        f.write(json.dumps({"title": title}, ensure_ascii=False) + "\n")
        for source, target in moves:
            try:
                target.parent.mkdir(parents=True, exist_ok=True)
                # запись до переноса: если питание пропадёт на середине, шаг всё равно виден
                f.write(json.dumps({"from": source.relative_to(root).as_posix(), "to": target.relative_to(root).as_posix()}, ensure_ascii=False) + "\n")
                f.flush()
                shutil.move(source, target)
                done += 1
            except OSError as e:
                print(f"Не перенесён {source.name}: {e.strerror}", file=sys.stderr)
    return done


def undo(root: Path) -> tuple[str, int, list[str]]:
    logs = sorted((root / SERVICE / "журнал").glob("*.jsonl"))
    if not logs:
        raise SystemExit("Отменять нечего: в этой папке ещё ничего не меняли.")
    head, *steps = [json.loads(line) for line in logs[-1].read_text(encoding="utf-8").splitlines() if line.strip()]
    done, trouble = 0, []
    for step in reversed(steps):
        source, target = root / step["to"], root / step["from"]
        if not source.exists():
            if not target.exists():
                trouble.append(f"{step['to']}: файла уже нет")
        elif target.exists():
            trouble.append(f"{step['from']}: место занято другим файлом")
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(source, target)
            done += 1
            folder = source.parent
            while folder != root and folder.is_dir() and not any(folder.iterdir()):
                folder.rmdir()
                folder = folder.parent
    if not trouble:
        logs[-1].unlink()
    return head["title"], done, trouble


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="tidy", description="Порядок в папке: дубли и раскладка по папкам. Без --apply только показывает план.")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, text in (("dupes", "найти одинаковые файлы, лишние убрать в отдельную папку"), ("sort", "разложить файлы по папкам"), ("undo", "отменить последнее действие")):
        sub = commands.add_parser(name, help=text)
        sub.add_argument("folder", type=Path, help="папка")
        if name != "undo":
            sub.add_argument("--apply", action="store_true", help="выполнить план")
        if name == "sort":
            sub.add_argument("--by", choices=("type", "date", "both"), default="type", help="по виду, по дате или вид и год")
    args = parser.parse_args(argv)
    root = args.folder.expanduser().resolve()
    if not root.is_dir():
        raise SystemExit(f"Нет такой папки: {root}")
    if root in (Path(root.anchor), Path.home()) and args.command != "undo":
        raise SystemExit("Это корень диска или домашняя папка целиком. Укажите папку поменьше, например «Загрузки».")

    if args.command == "undo":
        title, done, trouble = undo(root)
        print(f"Отменено: {title}. Файлов возвращено: {done}")
        print(*(f"  не вернулся {t}" for t in trouble), sep="\n", end="\n" if trouble else "")
        return 1 if trouble else 0

    if args.command == "dupes":
        groups = find_duplicates(root, lambda t: print(t, file=sys.stderr))
        for group in groups:
            print(f"\n{human(group[0].stat().st_size)}, копий: {len(group)}\n  оставить  {group[0].relative_to(root)}")
            print(*(f"  убрать    {p.relative_to(root)}" for p in group[1:]), sep="\n")
        spare = sum(g[0].stat().st_size * (len(g) - 1) for g in groups)
        moves, title = plan_duplicates(root, groups), "уборка дублей"
        print(f"\nЛишних файлов: {len(moves)}, занимают {human(spare)}" if moves else "Одинаковых файлов нет")
    else:
        moves, title = plan_sort(root, args.by), "раскладка по папкам"
        folders = defaultdict(list)
        for source, target in moves:
            folders[target.parent.relative_to(root)].append(source)
        for folder, items in sorted(folders.items(), key=lambda x: str(x[0])):
            print(f"{str(folder):<24}{len(items):>5}  {human(sum(p.stat().st_size for p in items)):>10}   {', '.join(p.name for p in items[:3])}{'…' if len(items) > 3 else ''}")
        print(f"\nФайлов к переносу: {len(moves)}" if moves else "Раскладывать нечего")
    if not moves:
        return 0
    if not args.apply:
        print("Пока ничего не изменено. Чтобы выполнить, добавьте --apply")
        return 0
    done = apply(root, moves, title)
    print(f"Перенесено: {done}. Вернуть как было: tidy.py undo \"{args.folder}\"")
    if args.command == "dupes":
        print(f"Копии лежат в папке {SERVICE}/дубли. Проверьте их и удалите сами, тогда место освободится.")
    return 0 if done == len(moves) else 1


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors="replace")  # старая консоль Windows знает не все знаки
    sys.exit(main())
