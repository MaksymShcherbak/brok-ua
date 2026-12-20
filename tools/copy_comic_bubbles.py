#!/usr/bin/env python3
"""Copy translated First Hat comic bubble images into the game image tree.

Source:  D:/brok-ua/brok-first-hat/COMIC_BUBBLES/IMAGE_PAGE<N>_..._TEM.png
Target:  <game>/COMIC_FIRSTHAT/VN_FIRSTHAT/image/PAGE<N>/<LANG>/IMAGE_PAGE<N>_..._<LANG>.png

Usage:
  python copy_comic_bubbles.py PAGE [PAGE ...]      e.g. 1   or  1 2 13
  python copy_comic_bubbles.py --all                every page present in the bubbles folder
  python copy_comic_bubbles.py 1 --dry-run          show what would be copied
  Options: --lang RUS (default), --bubbles DIR, --game-root DIR
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

DEFAULT_BUBBLES = Path(r"D:/brok-ua/brok-first-hat/COMIC_BUBBLES")
DEFAULT_GAME_ROOT = Path(
    r"D:/Games/SteamLibrary/steamapps/common/Brok/COMIC_FIRSTHAT/VN_FIRSTHAT/image"
)
SRC_SUFFIX = "_TEM"


def pages_in_bubbles(bubbles: Path) -> list[int]:
    pages = set()
    for p in bubbles.glob("IMAGE_PAGE*_*_TEM.png"):
        m = re.match(r"^IMAGE_PAGE(\d+)_", p.name)
        if m:
            pages.add(int(m.group(1)))
    return sorted(pages)


def copy_page(page: int, bubbles: Path, game_root: Path, lang: str, dry_run: bool) -> int:
    pattern = re.compile(rf"^IMAGE_PAGE{page}_(.+){re.escape(SRC_SUFFIX)}\.png$")
    srcs = sorted(p for p in bubbles.iterdir() if p.is_file() and pattern.match(p.name))
    if not srcs:
        print(f"PAGE{page}: no *{SRC_SUFFIX}.png files in {bubbles}")
        return -1

    dest_dir = game_root / f"PAGE{page}" / lang
    if not dest_dir.is_dir():
        if dry_run:
            print(f"PAGE{page}: target dir missing (would create): {dest_dir}")
        else:
            dest_dir.mkdir(parents=True, exist_ok=True)

    copied = 0
    for src in srcs:
        m = pattern.match(src.name)
        assert m is not None
        dst = dest_dir / f"IMAGE_PAGE{page}_{m.group(1)}_{lang}.png"
        if dry_run:
            print(f"  would copy {src.name} -> {dst}")
        else:
            shutil.copy2(src, dst)
            print(f"  copied {src.name} -> {dst.name}  ({src.stat().st_size} bytes)")
        copied += 1
    return copied


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pages", nargs="*", type=int, help="page numbers, e.g. 1 2 13")
    ap.add_argument("--all", action="store_true", help="every page found in the bubbles folder")
    ap.add_argument("--lang", default="RUS", help="target language folder/suffix (default RUS)")
    ap.add_argument("--bubbles", type=Path, default=DEFAULT_BUBBLES)
    ap.add_argument("--game-root", type=Path, default=DEFAULT_GAME_ROOT)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    if not args.bubbles.is_dir():
        print(f"! bubbles folder not found: {args.bubbles}")
        return 1
    if not args.game_root.is_dir():
        print(f"! game image root not found: {args.game_root}")
        return 1

    pages = sorted(set(args.pages))
    if args.all:
        pages = sorted(set(pages) | set(pages_in_bubbles(args.bubbles)))
    if not pages:
        print("Nothing selected: pass page numbers or --all.")
        return 1

    rc = 0
    for page in pages:
        n = copy_page(page, args.bubbles, args.game_root, args.lang, args.dry_run)
        if n < 0:
            rc = 1
        else:
            print(f"PAGE{page}: {n} file(s){' (dry-run)' if args.dry_run else ''}")
    return rc


if __name__ == "__main__":
    sys.exit(main())
