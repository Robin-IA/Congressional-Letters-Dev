#!/bin/bash
# Publish the built explorers and the home page to GitHub Pages under Robin-IA.
#
#   python3 build/build_congress.py 105-119 --copy-thumbs
#   python3 build/export_csv.py
#   python3 build/build_hub.py
#   python3 build/build_topics_viz.py       # after build_hub.py: needs Explorer-Letters/ to exist
#   python3 build/build_topics_by_state_viz.py  # after build_hub.py: needs Explorer-Letters/ to exist
#   python3 build/build_knowledge_graph.py  # after build_hub.py: needs Explorer-Letters/ to exist
#   python3 build/fetch_congress_bills.py --members data/bills-119-members.json  # slow; rerun to resume
#   python3 build/build_bills_viz.py        # after build_hub.py and fetch_congress_bills.py
#   build/publish_explorers.sh
#
# auto_publish.sh runs the topics/topics-by-state/knowledge-graph/bills-viz
# builds itself as part of its own chain (added 14 December 2026, #2271 --
# these four were going stale with no automatic path to a publish at all).
# This manual order is for a one-off run outside that loop.
#
# Creates a repository only if it does not exist (creating one is Robin's call:
# run this only when asked). CONGRESSES="105" publishes only those explorers
# (and the home page), leaving the others as they are. Refuses to push to a name that forwards to another
# repository, and checks the remote main is the commit just made.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"   # before the cd below, for publish_iac.sh
cd ~/ia/explorers || exit 1
OWNER=Robin-IA
LOG=~/ia/explorers/publish.log
say() { echo "$(date '+%H:%M:%S')  $*" | tee -a "$LOG"; }

# Full-text search: every explorer's Pagefind index, from the text and OCR so
# far, built just before publishing so no explorer goes out without one. A
# failure stops the publish, because pushing an explorer without its
# pagefind/ folder would take its search down. BUILD_SEARCH=0 skips it.
if [ "${BUILD_SEARCH:-1}" != 0 ]; then
  if python3 "$HERE/build_search.py" "${CONGRESSES_RANGE:-105-119}" >>"$LOG" 2>&1; then
    say "full-text indexes built"
    # The home page lists which explorers have an index; rebuild it now they do.
    python3 "$HERE/build_hub.py" >>"$LOG" 2>&1 || { say "home page rebuild FAILED; not publishing"; exit 1; }
  else
    say "full-text index FAILED (see above); not publishing"; exit 1
  fi
fi

# Guard against publishing a smaller corpus than is already live (#1585-adjacent
# incident, 2 December 2026): a `git stash` left popped too late meant
# build_congress.py silently read fewer letters (in-progress harvest batches
# under harvest/letters/ were stashed away), and nothing stopped the publish
# from going out at 72,894 when the site was already at 115,256 -- caught only
# because Robin noticed the number on the page. Checked here, before anything
# is pushed, against the dev repository's own description (the last total it
# actually published, so this survives a move to another machine). A real,
# reviewed trim of the corpus still goes through: PUBLISH_FORCE=1 skips this
# check; PUBLISH_MAX_DROP (default 200) is how many fewer letters are allowed
# before refusing, since ordinary QA corrections remove a handful, not hundreds.
new_total=$(python3 -c '
import json, glob, os
print(sum(json.load(open(f))["letters"]
          for f in glob.glob(os.path.expanduser("~/ia/explorers/Explorer-Congressional-Letters-*/index.json"))))' 2>/dev/null)
last_total=$(gh api "repos/$OWNER/Congressional-Letters-Dev" --jq .description 2>/dev/null \
  | grep -oE '[0-9][0-9,]*' | head -1 | tr -d ',')
if [ "${PUBLISH_FORCE:-0}" = 0 ] && [ -n "${new_total:-}" ] && [ "$new_total" != 0 ] \
   && [ -n "${last_total:-}" ] && [ "$last_total" != 0 ]; then
  drop=$(( last_total - new_total ))
  if [ "$drop" -gt "${PUBLISH_MAX_DROP:-200}" ]; then
    say "REFUSING TO PUBLISH: $new_total letters built vs $last_total already live" \
        "(a drop of $drop, over PUBLISH_MAX_DROP=${PUBLISH_MAX_DROP:-200})."
    say "Check for a stashed working tree, a harvest/letters/ batch gone missing," \
        "or an incomplete merge before rebuilding. PUBLISH_FORCE=1 overrides this" \
        "for a real, reviewed trim of the corpus."
    exit 1
  fi
fi

publish() {   # $1 = folder name, $2 = description
  local name="$1" desc="$2"
  cd ~/ia/explorers/"$name" || { say "$name: no folder"; return 1; }
  touch .nojekyll
  if [ ! -f README.md ]; then
    cat > README.md <<EOF
# $name

$desc

Built output, published with GitHub Pages at <https://robin-ia.github.io/$name/>.
Never edited by hand: it is built from
[Congressional-Letters-Dev](https://github.com/Robin-IA/Congressional-Letters-Dev)
(\`build/build_congress.py\`, \`build/export_csv.py\`, \`build/build_hub.py\`) and
pushed from there. The letters themselves are not stored here: every one opens
from the Wayback Machine.
EOF
  fi
  if [ ! -d .git ]; then
    git init -q -b main
    git config core.autocrlf false
  fi
  git add -A
  git commit -q -m "Build of $(date '+%Y-%m-%d %H:%M')" || say "$name: nothing new to commit"
  if ! gh repo view "$OWNER/$name" >/dev/null 2>&1; then
    # --homepage puts the Pages address in the repository's About panel, so
    # the live site is one click from the code.
    gh repo create "$OWNER/$name" --public --description "$desc" \
      --homepage "https://robin-ia.github.io/$name/" >/dev/null || { say "$name: create failed"; return 1; }
    say "$name: repository created"
  fi
  local real; real=$(gh api "repos/$OWNER/$name" --jq .full_name 2>/dev/null)
  if [ "$real" != "$OWNER/$name" ]; then say "$name: resolves to $real, not $OWNER/$name; not pushing"; return 1; fi
  git remote get-url origin >/dev/null 2>&1 || git remote add origin "https://github.com/$OWNER/$name.git"
  git push -q -u origin main 2>&1 | tail -2 || true
  # The remote's main must now BE this commit. A push to a forwarded name
  # (a moved repository) is refused, and "main exists" would not notice.
  if [ "$(git ls-remote origin refs/heads/main | cut -f1)" = "$(git rev-parse HEAD)" ]; then
    say "$name: pushed ($(du -sh . | cut -f1))"
  else
    say "$name: PUSH FAILED"; return 1
  fi
  gh api -X POST "repos/$OWNER/$name/pages" -f "source[branch]=main" -f "source[path]=/" >/dev/null 2>&1 \
    && say "$name: Pages turned on" \
    || say "$name: Pages already on, or could not be turned on (check)"
}

for n in ${CONGRESSES:-$(seq 105 119)}; do
  ord="${n}th"
  # The home page is the starting point, so every explorer's description names it.
  publish "Explorer-Congressional-Letters-$n" \
    "Letters from Congress: letters members of the $ord Congress published on their own websites, preserved by the Wayback Machine. Start at the Letters from Congress home page, all letters from every Congress: https://robin-ia.github.io/Explorer-Letters/"
done
publish "Explorer-Letters" \
  "Letters from Congress: start here. All letters from every Congress, 105th to 119th, that members published on their own websites, preserved by the Wayback Machine. Search across all of them, then open any Congress's explorer."
say "=== all done ==="

# The development repository's description gives the collection's size, and
# went stale at 69,650 while the explorers grew past 113,000 (14 November
# 2026). Set it from the explorers just published: the sum of their letters,
# the same total the home page shows.
total=$(python3 -c '
import json, glob, os
print(format(sum(json.load(open(f))["letters"]
                 for f in glob.glob(os.path.expanduser("~/ia/explorers/Explorer-Congressional-Letters-*/index.json"))), ","))' 2>/dev/null)
# publish() leaves the shell in the last repository's folder, so the glob is
# absolute; a total of 0 means it found no explorers, never a real count.
if [ -n "$total" ] && [ "$total" != 0 ] && gh repo edit "$OWNER/Congressional-Letters-Dev" --description \
     "Letters from Congress: explorer, harvest pipeline and the departed-member backfill. Working copy — development happens here. $total letters from members' own websites, preserved by the Wayback Machine." >/dev/null 2>&1; then
  say "Congressional-Letters-Dev: description says $total letters"
else
  say "Congressional-Letters-Dev: description NOT updated"
fi

# The same build to Internet Archive Canada, so the two never drift apart:
# auto_publish.sh calls this script every round and gets both. PUBLISH_IAC=0
# publishes to Robin-IA only.
if [ "${PUBLISH_IAC:-1}" != 0 ]; then
  bash "$HERE/publish_iac.sh"
fi
