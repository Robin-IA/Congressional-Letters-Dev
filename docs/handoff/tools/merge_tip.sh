#!/bin/bash
# Merge one tip branch into the current branch; resolve CSV conflicts by union
# (ours then theirs), stop on any non-CSV conflict.
set -u
tip="$1"
if git merge --no-ff --no-edit "dev/$tip" >/dev/null 2>&1; then echo "$tip: clean"; exit 0; fi
bad=0
for f in $(git diff --name-only --diff-filter=U); do
  case "$f" in
    *.csv)
      git show ":1:$f" > /tmp/m_base 2>/dev/null || : > /tmp/m_base
      git show ":2:$f" > /tmp/m_ours; git show ":3:$f" > /tmp/m_theirs
      git merge-file -p --union /tmp/m_ours /tmp/m_base /tmp/m_theirs > "$f"
      git add "$f";;
    *) echo "$tip: NON-CSV CONFLICT in $f"; bad=1;;
  esac
done
if [ $bad = 1 ]; then echo "$tip: stopped, resolve by hand"; exit 1; fi
git commit -q --no-edit && echo "$tip: resolved CSV conflicts: $(git show --stat --format= HEAD | tail -1)"
