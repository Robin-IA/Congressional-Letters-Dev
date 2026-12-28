#!/usr/bin/env bash
# Sync a one-site platform build to the Archive-hosted storage bucket
# (hand-off 2, item 5). NOT RUN FOR REAL by this session -- dry-run only,
# and there is no real bucket/endpoint/keys yet to try it against.
#
# Usage:
#   build/publish_platform.sh <built-folder>              # dry run (default)
#   build/publish_platform.sh <built-folder> --write       # the real sync
#
# Bucket, endpoint and keys come ONLY from the environment -- never a
# command-line argument (which `ps` and shell history would expose) and
# never hardcoded here:
#   PLATFORM_BUCKET            e.g. s3://congressional-member-letters
#   PLATFORM_S3_ENDPOINT       the Archive's S3-compatible endpoint
#   AWS_ACCESS_KEY_ID          read by `aws` itself, not by this script
#   AWS_SECRET_ACCESS_KEY      read by `aws` itself, not by this script
#
# Never point this at ~/ia/explorers or any folder under it: each is a
# git clone of a published classic-layout explorer repository, not a
# platform build, and `--delete` would read as a mass unexpected deletion
# there (see CLAUDE.md, "A fresh worktree cannot safely publish").
set -euo pipefail

SRC="${1:-}"
WRITE=0
if [ "${2:-}" = "--write" ]; then
  WRITE=1
fi

if [ -z "$SRC" ] || [ "$SRC" = "--write" ]; then
  echo "usage: $0 <built-folder> [--write]" >&2
  exit 1
fi
if [ ! -d "$SRC" ]; then
  echo "not a directory: $SRC" >&2
  exit 1
fi

# Refuse a source under ~/ia/explorers (or that literal name anywhere in
# the path), classic-layout territory this script must never touch.
case "$(cd "$SRC" && pwd)" in
  */explorers|*/explorers/*)
    echo "refusing: $SRC is under an 'explorers' folder -- that is the" >&2
    echo "classic layout's published output (git clones); point this at a" >&2
    echo "platform build instead (layout.PLATFORM_ROOT)." >&2
    exit 1
    ;;
esac

if [ -z "${PLATFORM_BUCKET:-}" ]; then
  echo "PLATFORM_BUCKET is not set (e.g. s3://congressional-member-letters)" >&2
  exit 1
fi

CMD=(aws s3 sync "$SRC" "$PLATFORM_BUCKET/" --acl public-read --delete)
if [ -n "${PLATFORM_S3_ENDPOINT:-}" ]; then
  CMD+=(--endpoint-url "$PLATFORM_S3_ENDPOINT")
fi

if [ "$WRITE" = "1" ]; then
  echo "WRITING: ${CMD[*]}" >&2
  "${CMD[@]}"
else
  echo "DRY RUN (pass --write for the real sync): ${CMD[*]}" >&2
  "${CMD[@]}" --dryrun
fi
