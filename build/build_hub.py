#!/usr/bin/env python3
"""Build Letters from Congress, the page over every per-Congress explorer.

    python3 build/export_csv.py           # the Download data files, first
    python3 build/build_hub.py            # into ../explorers/Explorer-Letters/
    python3 build/build_hub.py --out DIR

Lists the Congresses and searches across them (EXPLORERS.md, "The federated
explorer"). It is three files: ``index.html`` and ``hub.js`` from
``build/hub/``, and ``hub.json``, which says only which explorers exist and
where. Every count on the page is computed in the browser from each
explorer's own ``index.json``, so nothing here needs rebuilding when an
explorer is rebuilt -- only when one is added.

The explorers are found as ``Explorer-Congressional-Letters-<N>/index.json``
beside the output folder, and linked as ``../Explorer-Congressional-Letters-<N>/``.
That is the layout GitHub Pages gives repositories of one account
(``robin-ia.github.io/<repo>/``), so the same relative links work when served
locally from the explorers folder and when published, and the page can read
every explorer's data because it is all one origin.

Search covers what the explorers' own search covers -- subject, recipient,
topics -- plus member names. Full-text search waits for the OCR and an index.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import urllib.parse
from datetime import datetime
from pathlib import Path

import last_updated  # build/, beside this script
import layout  # single definition: build/layout.py

ROOT = Path(__file__).resolve().parents[1]
EXPLORERS = layout.CLASSIC_ROOT
NAME = "Explorer-Letters"   # the page is titled "Letters from Congress"

NOT_FOUND = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Page not found - Letters from Congress</title></head>
<body><h1>Page not found</h1>
<p>That page does not exist. <a href="/">Letters from Congress</a> is at the
site's root; each Congress is a folder under it.</p>
</body></html>
"""


PER_CONGRESS = 4   # letters pictured on each Congress's card


def samples(explorer: Path, n: int) -> list[dict]:
    """A few real letters from one explorer, to show as pictures.

    One letter each from the members with the most letters, taking the first
    of theirs that has a thumbnail and says who it was to, so the pictures are
    of different people and every caption has something to say. Chosen at
    build time, the same way every build, from what the explorer holds.
    """
    idx = json.loads((explorer / "index.json").read_text(encoding="utf-8"))
    col = {c: i for i, c in enumerate(idx["columns"])}
    thumbs = explorer / "thumbs"
    out = []
    for m in sorted(idx["members"], key=lambda m: -(m.get("letters") or 0)):
        path = explorer / idx.get("data_base", "payload/member/") / f"{m['id']}.json"
        if not m.get("letters") or not path.exists():
            continue
        for r in json.loads(path.read_text(encoding="utf-8")):
            if r[11:12] == ["received"]:  # a copy on a recipient's page (#352)
                continue
            digest = r[col["digest"]]
            if (digest and r[col["recipient"]] and r[col["kind"]] == "pdf"
                    and (thumbs / f"{digest}.webp").exists()):
                out.append({"thumb": f"thumbs/{digest}.webp", "member": m["name"],
                            "member_id": m["id"], "to": r[col["recipient"]],
                            "subject": r[col["subject"]] or "",
                            "date": r[col["date"]] or "",
                            "url": f"https://web.archive.org/web/{r[col['timestamp']]}id_/"
                                   + urllib.parse.quote((r[col["url"]] if "url" in col else "") or r[col["key"]], safe=":/?&=%#~+,;@!$'()*[]")})
                break
        if len(out) >= n:
            break
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    layout.add_argument(ap)
    ap.add_argument("--explorers", type=Path, default=None,
                    help="default: this --layout's own output root")
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()
    lay = layout.for_scheme(args.layout)
    args.explorers = args.explorers or lay.root
    out = args.out or lay.home_dir()

    congresses = []
    for d in sorted(args.explorers.glob(lay.congress_glob())):
        n = lay.n_of_dir(d.name)
        idx = d / "index.json"
        if n is None or not idx.exists():
            continue
        k = json.loads(idx.read_text(encoding="utf-8")).get("congress") or {}
        if k.get("number") != n:
            sys.exit(f"{idx} says Congress {k.get('number')}, not {n}")
        entry = {"number": n,
                 "label": f"{k.get('ordinal', n)} Congress",
                 "path": lay.congress_link_from_home(n),
                 "samples": samples(d, PER_CONGRESS)}
        # The Download data file, from export_csv.py. Linked only when it
        # exists; without it the card says "coming soon".
        csvs = sorted((d / "data").glob("letters-from-congress-*.csv"))
        if csvs:
            entry["download"] = f"{entry['path']}data/{csvs[-1].name}"
        # Whether this explorer has a full-text index (build_search.py), so the
        # page merges only the indexes that exist rather than probing for them.
        entry["search"] = (d / "pagefind" / "pagefind-entry.json").exists()
        entry["last_harvest"] = k.get("last_harvest")
        congresses.append(entry)
    if not congresses:
        sys.exit(f"no explorers under {args.explorers}")
    congresses.sort(key=lambda c: c["number"])
    # The newest harvest date across every Congress (#1519), for this page's
    # own footer -- each explorer's own figure is its index.json's.
    last_harvest = max((c["last_harvest"] for c in congresses if c["last_harvest"]),
                       default=None)

    stamp = datetime.now().strftime("%Y%m%d%H%M%S")
    out.mkdir(parents=True, exist_ok=True)
    src = ROOT / "build" / "hub"
    html = (src / "index.html").read_text(encoding="utf-8")
    if html.count("hub.js?v=STAMP") != 1:
        sys.exit("build/hub/index.html: expected one hub.js?v=STAMP")
    html = last_updated.stamp(html.replace("hub.js?v=STAMP", f"hub.js?v={stamp}"),
                              label="build/hub/index.html", last_harvest=last_harvest)
    (out / "index.html").write_text(html, encoding="utf-8")
    shutil.copy2(src / "hub.js", out / "hub.js")
    # The Patterns page: pure static HTML, no data of its own to compute, so
    # it's copied here rather than needing its own build step -- it's
    # refreshed on every build_hub.py run, unlike topics.html and
    # knowledge-graph.html, which need their own scripts run first because
    # they each carry a data file the explorers alone don't have.
    if (src / "patterns.html").exists():
        shutil.copy2(src / "patterns.html", out / "patterns.html")
    # The Resources page (#1741): links to the teaching and research pages.
    shutil.copy2(src / "resources.html", out / "resources.html")
    # The lesson, assignments and research guide (#1741): real pages, not
    # Google Docs, each with its own locally-hosted "Download as a PDF" copy
    # under downloads/ so the PDF link never points off-site.
    for page in ("lesson.html", "assignments.html", "research-guide.html", "more-resources.html"):
        shutil.copy2(src / page, out / page)
    if (src / "downloads").exists():
        shutil.copytree(src / "downloads", out / "downloads", dirs_exist_ok=True)
    # Build your own (#2204), reached from Resources. Its script reads hub.json
    # and the Download data files, so it needs no data of its own.
    own = (src / "build-your-own.html").read_text(encoding="utf-8")
    if own.count("build-your-own.js?v=STAMP") != 1:
        sys.exit("build/hub/build-your-own.html: expected one build-your-own.js?v=STAMP")
    (out / "build-your-own.html").write_text(
        own.replace("build-your-own.js?v=STAMP", f"build-your-own.js?v={stamp}"), encoding="utf-8")
    shutil.copy2(src / "build-your-own.js", out / "build-your-own.js")
    # The vocabulary's tree, for the "By topic" view (build_vocabulary.py).
    tree = ROOT / "vocabulary" / "tree.json"
    if tree.exists():
        shutil.copy2(tree, out / "vocabulary-tree.json")
    # Images the page itself uses (the Capitol photograph), copied as they are.
    if (src / "img").exists():
        shutil.copytree(src / "img", out / "img", dirs_exist_ok=True)
    (out / "hub.json").write_text(json.dumps(
        {"built": stamp, "congresses": congresses}, indent=1), encoding="utf-8")
    # The platform layout serves one site from a bucket: a missing path
    # under it returns 403, not 404, and shows this file from the site
    # root (hand-off 2, item 4). Harmless for the classic layout too.
    (out / "404.html").write_text(NOT_FOUND, encoding="utf-8")
    print(f"{len(congresses)} Congresses "
          f"({congresses[0]['number']}th-{congresses[-1]['number']}th) -> {out}",
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
