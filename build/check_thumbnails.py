#!/usr/bin/env python3
"""Site-wide audit: does every published thumbnail reference resolve?

    python3 build/check_thumbnails.py                  # checks ~/ia/explorers
    python3 build/check_thumbnails.py --explorers DIR

Why this exists
----------------
#2561, found while investigating #2560 (Elizabeth Warren's broken home-page
thumbnail). ``build/build_hub.py``'s ``samples()`` checks a thumbnail's
existence at *build* time, in the explorer it is building for -- but a build
and a publish happen at different times, files can be in flux between them,
and a digest that exists in one Congress's explorer can also be referenced
(without its thumbnail) from another Congress's explorer. A check that passed
at the last build can still be missing from what is actually published now.

This script makes no assumption about when anything was last built: it reads
each live, published explorer as it actually sits on disk right now and
checks every thumbnail reference against the file that reference names. It
changes nothing and makes no network request.

What it checks
---------------
For every ``Explorer-Congressional-Letters-<N>`` (105-119): read
``index.json`` for ``data_base`` (default ``payload/member/``) and
``columns``, then every ``payload/member/*.json`` file -- a JSON array of
rows per that explorer's own column schema, the same column-lookup pattern
as ``build_hub.py``'s ``samples()``: ``col = {c: i for i, c in
enumerate(idx["columns"])}``, then ``r[col["digest"]]``. Every row with a
non-empty digest is a thumbnail reference; it is checked against
``<explorer>/thumbs/<digest>.webp``.

For the home page, ``Explorer-Letters``: read its own ``hub.json`` (written
by ``build_hub.py``) for each Congress card's ``samples``, each a
``{"thumb": "thumbs/<digest>.webp", ...}`` relative to that Congress's own
explorer, not to ``Explorer-Letters``. Resolved the same way the page itself
resolves them (``hub.js``'s ``base(c)${s.thumb}``): against
``<explorers>/Explorer-Congressional-Letters-<N>/thumbs/<digest>.webp``.

A missing file is reported once per (explorer, digest, member) it was
referenced from, so a shared digest missing from several members' files is
not swallowed into one line.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
import layout
EXPLORERS = layout.CLASSIC_ROOT  # single definition: build/layout.py


def congress_dirs(explorers: Path) -> list[Path]:
    out = []
    for d in sorted(explorers.glob("Explorer-Congressional-Letters-*")):
        if re.fullmatch(r"Explorer-Congressional-Letters-\d+", d.name) and (d / "index.json").exists():
            out.append(d)
    return out


def check_congress_explorer(explorer: Path) -> tuple[int, list[dict]]:
    """Every digest referenced from this explorer's per-member payload, and
    which of them have no ``thumbs/<digest>.webp``. One missing entry per
    (member, row), so a shared digest missing from several members' files is
    not swallowed into one line."""
    idx = json.loads((explorer / "index.json").read_text(encoding="utf-8"))
    col = {c: i for i, c in enumerate(idx["columns"])}
    if "digest" not in col:
        return 0, []
    data_base = explorer / idx.get("data_base", "payload/member/")
    thumbs = explorer / "thumbs"
    members = {m["id"]: m.get("name", m["id"]) for m in idx.get("members", [])}

    checked = 0
    missing = []
    for path in sorted(data_base.glob("*.json")):
        member_id = path.stem
        try:
            rows = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            missing.append({"explorer": explorer.name, "member_id": member_id,
                             "member": members.get(member_id, member_id),
                             "digest": None, "expected": str(path),
                             "error": f"could not read payload: {e}"})
            continue
        for r in rows:
            digest = r[col["digest"]] if col["digest"] < len(r) else None
            if not digest:
                continue
            checked += 1
            expected = thumbs / f"{digest}.webp"
            if not expected.exists():
                missing.append({"explorer": explorer.name, "member_id": member_id,
                                 "member": members.get(member_id, member_id),
                                 "digest": digest, "expected": str(expected)})
    return checked, missing


def check_home_page(explorers: Path) -> tuple[int, list[dict]]:
    """Every sample thumbnail the home page's ``hub.json`` lists, resolved
    against the Congress explorer it actually names, that does not exist."""
    home = explorers / "Explorer-Letters"
    hub_json = home / "hub.json"
    if not hub_json.exists():
        return 0, []
    hub = json.loads(hub_json.read_text(encoding="utf-8"))
    checked = 0
    missing = []
    for c in hub.get("congresses", []):
        # c["path"] is e.g. "../Explorer-Congressional-Letters-119/", relative
        # to Explorer-Letters itself -- resolve it from there, the same as the
        # page does, rather than assuming the directory name from the number.
        target = (home / c["path"]).resolve()
        for s in c.get("samples", []):
            thumb = s.get("thumb")
            if not thumb:
                continue
            checked += 1
            expected = target / thumb
            if not expected.exists():
                missing.append({"explorer": f"Explorer-Letters -> {target.name}",
                                 "member_id": s.get("member_id"), "member": s.get("member"),
                                 "digest": Path(thumb).stem, "expected": str(expected)})
    return checked, missing


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--explorers", type=Path, default=EXPLORERS,
                     help="folder holding the published explorer checkouts (default: %(default)s)")
    args = ap.parse_args()

    if not args.explorers.exists():
        sys.exit(f"no such folder: {args.explorers}")

    dirs = congress_dirs(args.explorers)
    if not dirs:
        sys.exit(f"no Explorer-Congressional-Letters-* found under {args.explorers}")

    total_checked = 0
    all_missing: list[dict] = []
    for explorer in dirs:
        n, missing = check_congress_explorer(explorer)
        total_checked += n
        all_missing.extend(missing)
        print(f"{explorer.name}: {n} digests referenced, {len(missing)} missing",
              file=sys.stderr)

    home_checked, home_missing = check_home_page(args.explorers)
    total_checked += home_checked
    all_missing.extend(home_missing)
    print(f"Explorer-Letters (home page): {home_checked} sample thumbnails referenced, "
          f"{len(home_missing)} missing",
          file=sys.stderr)

    print()
    if not all_missing:
        print(f"OK: {total_checked} thumbnail references checked across "
              f"{len(dirs)} Congress explorers + the home page, none missing.")
        return 0

    print(f"{len(all_missing)} missing thumbnail reference(s) "
          f"out of {total_checked} checked across {len(dirs)} Congress explorers + the home page:\n")
    by_explorer: dict[str, list[dict]] = {}
    for m in all_missing:
        by_explorer.setdefault(m["explorer"], []).append(m)
    for explorer_name in sorted(by_explorer):
        rows = by_explorer[explorer_name]
        print(f"{explorer_name} ({len(rows)}):")
        for m in rows:
            who = f"{m['member']} ({m['member_id']})" if m.get("member_id") else "(home page sample)"
            if m.get("error"):
                print(f"  {who}: {m['error']}")
            else:
                print(f"  {who}: digest {m['digest']} -> missing {m['expected']}")
        print()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
