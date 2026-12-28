#!/usr/bin/env python3
"""Link-check a built site (hand-off 2, item 4).

    python3 build/check_links.py <built-folder>

For every ``.html`` file under the built folder, every local ``href=`` and
``src=`` (not ``http(s)://``, ``mailto:``, ``#...``, or a bare ``javascript:``)
must resolve to a file that exists under the built folder once query strings
and fragments are stripped. Reports:

- **broken**: a local link that resolves to nothing in the built folder.
- **stale host**: a link naming ``github.io`` or the old per-repository
  folder name (``Explorer-Congressional-Letters-``) -- this build is meant
  to replace both.
- **folder links**: a link ending in ``/`` or in a bare folder name with no
  extension (``../``, ``119/``). Noted, not failed: whether the platform
  serves ``index.html`` for these is not yet known (hand-off 2's own
  wording) -- a missing page there returns 403, not 404, and shows
  ``404.html`` from the site root.

Exit status is nonzero on any broken link or stale-host link; folder links
are always just listed.
"""
from __future__ import annotations

import argparse
import re
import sys
import urllib.parse
from pathlib import Path

ATTR_RE = re.compile(r'''\b(?:href|src)\s*=\s*["']([^"']+)["']''', re.IGNORECASE)
STALE = ("github.io", "Explorer-Congressional-Letters-")


def all_links(html: str) -> list[str]:
    return [m.group(1).strip() for m in ATTR_RE.finditer(html) if m.group(1).strip()]


def local_links(html: str) -> list[str]:
    return [href for href in all_links(html)
            if not href.startswith(("http://", "https://", "mailto:", "#",
                                     "javascript:", "data:", "//"))]


def resolve(root: Path, page: Path, href: str) -> Path:
    path = urllib.parse.urlsplit(href).path  # strip ?query and #fragment
    if path.startswith("/"):
        return root / path.lstrip("/")
    return (page.parent / path).resolve()


def check(root: Path) -> int:
    root = root.resolve()
    broken, stale, folder_links = [], [], []
    pages = sorted(root.rglob("*.html"))
    for page in pages:
        html = page.read_text(encoding="utf-8", errors="replace")
        for href in all_links(html):
            if any(s in href for s in STALE):
                stale.append((page.relative_to(root), href))
        for href in local_links(html):
            if any(s in href for s in STALE):
                continue  # already reported above
            target = resolve(root, page, href)
            is_folder_link = href.endswith("/") or (
                "." not in Path(urllib.parse.urlsplit(href).path).name
                and urllib.parse.urlsplit(href).path not in ("", ".")
            )
            if is_folder_link:
                folder_links.append((page.relative_to(root), href))
                # A folder link's target is the folder itself or its index.html.
                if target.is_dir():
                    if not (target / "index.html").exists():
                        broken.append((page.relative_to(root), href,
                                       "folder has no index.html"))
                    continue
                target = target if target.suffix else target
            if not target.exists():
                broken.append((page.relative_to(root), href, "no such file"))

    print(f"{len(pages)} HTML pages checked under {root}")
    if stale:
        print(f"\nSTALE HOST/PATH ({len(stale)}):")
        for page, href in stale:
            print(f"  {page}: {href}")
    if folder_links:
        print(f"\nFOLDER LINKS, unclear whether the platform serves index.html for these ({len(folder_links)}):")
        for page, href in sorted(set(folder_links)):
            print(f"  {page}: {href}")
    if broken:
        print(f"\nBROKEN ({len(broken)}):")
        for page, href, why in broken:
            print(f"  {page}: {href} ({why})")
    if not (stale or broken):
        print("\nNo broken links, no stale host/path references.")
    return 1 if (broken or stale) else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root", type=Path, help="the built folder to check")
    args = ap.parse_args()
    if not args.root.is_dir():
        sys.exit(f"not a directory: {args.root}")
    return check(args.root)


if __name__ == "__main__":
    raise SystemExit(main())
