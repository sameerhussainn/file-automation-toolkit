# File Automation Toolkit

A safe Python automation CLI that **organises** files into category folders, **renames** them to clean lowercase names, and **reports duplicates** by content hash. Dry-run by default — nothing moves unless you pass `--apply`, and existing files are never overwritten.

> Personal showcase project by Sameer Hussain (Vienna, TU Wien M.Sc.). Standard library only, no dependencies.

## Problem
Downloads folders and project dumps turn into a mess of mixed file types, inconsistent names (`My Report (final)!.PDF`) and silent duplicates. Automating the tidy-up is easy; automating it *safely* is the interesting part.

## Stack
Python 3.10+ · standard library only (`pathlib`, `hashlib`, `shutil`, `argparse`) · `unittest`

## Run
```bash
# Preview only (default)
python3 src/file_toolkit.py organise ~/Downloads --rename

# Actually move files
python3 src/file_toolkit.py organise ~/Downloads --rename --apply

# Report duplicate files by SHA-256 content hash (never deletes)
python3 src/file_toolkit.py dedupe ~/Downloads
```

## Example output
```
DRY-RUN My Photo.JPG -> images/my-photo.jpg
DRY-RUN notes.md -> documents/notes.md
2 file(s) would move. Re-run with --apply to do it.
```

## Architecture
- **Plan / apply split** — `plan_organise()` builds a move list first; the same plan powers dry-run preview and real execution
- **Rules** — extension → category map (images, documents, code, archives, audio, video, other); regex name cleaning
- **Safety** — dry-run default, no-overwrite collision handling (`notes-1.md`), dedupe is report-only
- **Dedupe** — streaming SHA-256 hashing, grouped by identical content regardless of file name

## Tests
```bash
python3 -m unittest discover -s tests -v   # 5 tests
```

## What it demonstrates
Practical Python automation with a safety-first design: dry-run defaults, idempotent planning, collision handling, content hashing and CLI subcommands.

## Licence
MIT
