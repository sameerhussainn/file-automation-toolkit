#!/usr/bin/env python3
"""File automation toolkit: organise, rename and dedupe files safely.

Dry-run is the default — nothing is moved unless --apply is passed.
Personal showcase project, Python standard library only.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import shutil
import sys
from collections import defaultdict
from pathlib import Path

CATEGORIES = {
    "images": {".jpg", ".jpeg", ".png", ".gif", ".webp"},
    "documents": {".pdf", ".docx", ".txt", ".md", ".csv", ".xlsx"},
    "code": {".py", ".cpp", ".hpp", ".js", ".ts", ".java"},
    "archives": {".zip", ".tar", ".gz", ".7z"},
    "audio": {".mp3", ".wav", ".flac"},
    "video": {".mp4", ".mkv", ".mov"},
}


def category_for(path: Path) -> str:
    suffix = path.suffix.lower()
    for name, exts in CATEGORIES.items():
        if suffix in exts:
            return name
    return "other"


def clean_name(name: str) -> str:
    """'My Report (final)!.PDF' -> 'my-report-final.pdf'"""
    stem, dot, ext = name.rpartition(".")
    if not dot:
        stem, ext = name, ""
    stem = re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-") or "file"
    return f"{stem}.{ext.lower()}" if ext else stem


def plan_organise(directory: Path, rename: bool = False) -> list[tuple[Path, Path]]:
    plan = []
    for path in sorted(directory.iterdir()):
        if not path.is_file():
            continue
        target_name = clean_name(path.name) if rename else path.name
        target = directory / category_for(path) / target_name
        if target != path:
            plan.append((path, target))
    return plan


def apply_plan(plan: list[tuple[Path, Path]]) -> int:
    moved = 0
    for src, dst in plan:
        dst.parent.mkdir(parents=True, exist_ok=True)
        final = dst
        counter = 1
        while final.exists():  # never overwrite
            final = dst.with_name(f"{dst.stem}-{counter}{dst.suffix}")
            counter += 1
        shutil.move(str(src), str(final))
        moved += 1
    return moved


def file_hash(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def find_duplicates(directory: Path) -> dict[str, list[Path]]:
    by_hash: dict[str, list[Path]] = defaultdict(list)
    for path in sorted(directory.rglob("*")):
        if path.is_file():
            by_hash[file_hash(path)].append(path)
    return {h: ps for h, ps in by_hash.items() if len(ps) > 1}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Organise/rename/dedupe files. Dry-run unless --apply.")
    sub = p.add_subparsers(dest="command", required=True)
    org = sub.add_parser("organise", help="Sort files into category folders")
    org.add_argument("directory")
    org.add_argument("--rename", action="store_true", help="Also clean file names")
    org.add_argument("--apply", action="store_true", help="Actually move files (default: dry-run)")
    dup = sub.add_parser("dedupe", help="Report duplicate files by content hash (never deletes)")
    dup.add_argument("directory")
    args = p.parse_args(argv)

    directory = Path(args.directory)
    if not directory.is_dir():
        print(f"Not a directory: {directory}", file=sys.stderr)
        return 1

    if args.command == "organise":
        plan = plan_organise(directory, rename=args.rename)
        for src, dst in plan:
            print(f"{'MOVE' if args.apply else 'DRY-RUN'} {src.name} -> {dst.relative_to(directory)}")
        if args.apply:
            print(f"Moved {apply_plan(plan)} file(s).")
        else:
            print(f"{len(plan)} file(s) would move. Re-run with --apply to do it.")
    else:
        dupes = find_duplicates(directory)
        if not dupes:
            print("No duplicates found.")
        for paths in dupes.values():
            print("Duplicate group:")
            for path in paths:
                print(f"  {path.relative_to(directory)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
