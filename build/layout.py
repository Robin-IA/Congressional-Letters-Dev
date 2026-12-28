"""Where build output goes: one definition, used by every build script.

Two schemes:

- ``classic`` (default, unchanged from today): one GitHub Pages repository
  per Congress plus one for the home page, all beside this checkout at
  ``~/ia/explorers``. Congress *N* is
  ``Explorer-Congressional-Letters-<N>/``; home is ``Explorer-Letters/``.
  A page links to another with ``../<other-dir>/`` because every explorer
  and the home page are siblings, each its own origin's root.

- ``platform`` (the Archive-hosted bucket prototype): one site. Home is
  the root; Congress *N* is ``<N>/``, a child of the root, not a sibling.
  Output goes to a new folder beside ``~/ia/explorers``, never into it.
  Every link is relative, so the site also works mounted under a path
  prefix (e.g. served at ``/letters-from-congress/`` for a time).

With no ``--layout`` flag, a script's behaviour is exactly as today:
``classic`` is the default everywhere this module is used.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Beside the dev repository, not in it: each becomes a repository of its own.
CLASSIC_ROOT = ROOT.parent / "explorers"
# A new folder beside it, left untouched (hand-off 2, item 2).
PLATFORM_ROOT = ROOT.parent / "explorers-platform"

SCHEMES = ("classic", "platform")
_CONGRESS_DIR_RE = re.compile(r"Explorer-Congressional-Letters-(\d+)")


class Layout:
    """The output root, Congress/home folders, and the reverse lookup."""

    def __init__(self, scheme: str = "classic"):
        if scheme not in SCHEMES:
            raise ValueError(f"unknown layout scheme {scheme!r}; use one of {SCHEMES}")
        self.scheme = scheme

    @property
    def root(self) -> Path:
        return CLASSIC_ROOT if self.scheme == "classic" else PLATFORM_ROOT

    def congress_name(self, n: int) -> str:
        """The folder name for Congress N, under ``root``."""
        if self.scheme == "classic":
            return f"Explorer-Congressional-Letters-{n}"
        return str(n)

    def congress_dir(self, n: int) -> Path:
        return self.root / self.congress_name(n)

    def home_dir(self) -> Path:
        """Where the home page (build_hub.py) writes."""
        if self.scheme == "classic":
            return self.root / "Explorer-Letters"
        return self.root

    def congress_glob(self) -> str:
        """A glob, under ``root``, matching every built Congress folder."""
        return "Explorer-Congressional-Letters-*" if self.scheme == "classic" else "[0-9]*"

    def n_of_dir(self, name: str) -> int | None:
        """The folder name for a built Congress back to its N, or None."""
        if self.scheme == "classic":
            m = _CONGRESS_DIR_RE.fullmatch(name)
            return int(m.group(1)) if m else None
        return int(name) if name.isdigit() else None

    def congress_link_from_home(self, n: int) -> str:
        """Relative href from the home page to Congress N's page."""
        if self.scheme == "classic":
            return f"../{self.congress_name(n)}/"
        return f"{n}/"

    def home_link_from_congress(self) -> str:
        """Relative href from a Congress page back to the home page."""
        return "../Explorer-Letters/" if self.scheme == "classic" else "../"

    def preflight(self, repo_root: Path) -> None:
        """Check every input build_congress.py needs before writing anything.

        ``repo_root`` is the checkout root (build_congress.py's own ROOT),
        not ``self.root`` (the explorers output). Raises SystemExit with a
        message naming what is missing, rather than the silent empty-output
        failure mode in CLAUDE.md's "Traps that have cost real time" (a
        fresh worktree has none of these; building from one anyway
        overwrites real payload/member/*.json with nothing).
        """
        missing = []
        legislators_dir = repo_root / "data" / "legislators"
        legislators = sorted(legislators_dir.glob("*.json")) if legislators_dir.is_dir() else []
        if not legislators:
            missing.append(
                "data/legislators/*.json (congress-legislators reference data; "
                "gitignored, copy from a checkout that has it: "
                "cp ~/ia/congressional-member-letters/data/legislators/*.json "
                "data/legislators/)")
        parsed = repo_root / "data" / "letters-parsed.jsonl"
        if not parsed.exists() or parsed.stat().st_size == 0:
            missing.append(
                "data/letters-parsed.jsonl (parsed-letter cache; gitignored, "
                "regenerable: python3 build/parse_urls.py)")
        thumbs = repo_root / "thumbs"
        if not thumbs.is_dir() or not any(thumbs.glob("*.webp")):
            missing.append(
                "thumbs/*.webp (rendered thumbnails; none found under thumbs/)")
        ocr_tool = repo_root / "build" / "ocr"
        if not ocr_tool.exists():
            missing.append(
                "build/ocr (compiled from build/ocr.swift on each Mac; not tracked)")
        render_tool = repo_root / "build" / "render_pdf"
        if not render_tool.exists():
            missing.append(
                "build/render_pdf (compiled from build/render_pdf.swift on each Mac; "
                "not tracked)")
        if missing:
            lines = "\n".join(f"  - {m}" for m in missing)
            raise SystemExit(
                "preflight: missing input(s), refusing to build "
                f"(would silently write empty output):\n{lines}")


def for_scheme(scheme: str = "classic") -> Layout:
    return Layout(scheme)


def add_argument(parser) -> None:
    """A shared ``--layout`` flag for scripts that build output."""
    parser.add_argument("--layout", choices=SCHEMES, default="classic",
                        help="classic (default, today's per-repo explorers) "
                             "or platform (one site, prototype)")
