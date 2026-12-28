#!/usr/bin/env python3
"""Pack one archive.org item's worth of files per Congress, locally (hand-off 2, item 7).

    python3 build/pack_for_archive.py <built-folder> <out-dir>

For each built Congress, writes into ``<out-dir>/<N>/``:

- ``thumbs-<N>.zip``        every thumbnail this Congress's pages use
- ``letters-from-congress-<N>.csv``  copied from the built folder, if present
- ``manifest-<N>.csv``      every file packed, with its size and sha256

Nothing is uploaded. archive.org holds the permanent copy only; the
Archive-hosted bucket (not archive.org) is what the live pages read from
(hand-off 2, "Where things stand"). The first real upload is the 105th,
done with Jude watching the item's task log -- not this script's job.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import layout  # noqa: E402


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def congress_dirs(root: Path) -> list[tuple[int, Path]]:
    """Every built Congress folder directly under root, either layout."""
    out = []
    classic, platform = layout.Layout("classic"), layout.Layout("platform")
    for d in sorted(root.iterdir()):
        if not d.is_dir():
            continue
        n = classic.n_of_dir(d.name)
        if n is None:
            n = platform.n_of_dir(d.name)
        if n is not None:
            out.append((n, d))
    return sorted(out)


def pack_one(n: int, src: Path, out_dir: Path) -> dict:
    dest = out_dir / str(n)
    dest.mkdir(parents=True, exist_ok=True)
    manifest_rows = []

    thumbs = sorted((src / "thumbs").glob("*.webp")) if (src / "thumbs").is_dir() else []
    zip_path = dest / f"thumbs-{n}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_STORED) as zf:
        for t in thumbs:
            zf.write(t, arcname=t.name)
    if thumbs:
        manifest_rows.append({"file": zip_path.name, "bytes": zip_path.stat().st_size,
                              "sha256": sha256(zip_path),
                              "note": f"{len(thumbs)} thumbnails"})
    else:
        zip_path.unlink()  # no thumbnails built for this Congress; don't pack an empty zip

    csvs = sorted((src / "data").glob("letters-from-congress-*.csv")) if (src / "data").is_dir() else []
    csv_note = "not built in this source (run build/export_csv.py first)"
    if csvs:
        target = dest / csvs[-1].name
        target.write_bytes(csvs[-1].read_bytes())
        manifest_rows.append({"file": target.name, "bytes": target.stat().st_size,
                              "sha256": sha256(target), "note": ""})
        csv_note = ""

    manifest_path = dest / f"manifest-{n}.csv"
    with manifest_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["file", "bytes", "sha256", "note"])
        w.writeheader()
        for row in manifest_rows:
            w.writerow(row)

    return {"congress": n, "thumbnails": len(thumbs),
            "zip_bytes": zip_path.stat().st_size if thumbs else 0,
            "csv": bool(csvs), "csv_note": csv_note}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("built_folder", type=Path)
    ap.add_argument("out_dir", type=Path)
    args = ap.parse_args()
    if not args.built_folder.is_dir():
        sys.exit(f"not a directory: {args.built_folder}")

    results = []
    for n, d in congress_dirs(args.built_folder):
        results.append(pack_one(n, d, args.out_dir))
    if not results:
        sys.exit(f"no built Congress folders under {args.built_folder}")

    print(f"{'Congress':<10}{'thumbs':>8}{'zip':>12}{'csv':>14}")
    for r in results:
        csv_col = "ok" if r["csv"] else r["csv_note"]
        print(f"{r['congress']:<10}{r['thumbnails']:>8,}{r['zip_bytes']:>12,}{csv_col:>14}")
    print(f"\nwritten under {args.out_dir} -- not uploaded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
