#!/usr/bin/env python3
"""Merge one PR; if GitHub reports a conflict, resolve append-only conflicts
by concatenating both sides, then push and merge. Run from the worktree root."""
import json
import re
import subprocess
import sys

REPO = "Robin-IA/Congressional-Letters-Dev"
MARKER_START = re.compile(r'^<{7} ')
MARKER_MID = re.compile(r'^={7}$')
MARKER_END = re.compile(r'^>{7} ')


def run(cmd, check=True, cwd=None):
    print("+", " ".join(cmd))
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if r.stdout:
        print(r.stdout[-3000:])
    if r.stderr:
        print(r.stderr[-3000:], file=sys.stderr)
    if check and r.returncode != 0:
        raise SystemExit(f"FAILED: {' '.join(cmd)}")
    return r


def resolve_conflicts(worktree):
    r = run(["git", "diff", "--name-only", "--diff-filter=U"], cwd=worktree)
    files = [f for f in r.stdout.splitlines() if f.strip()]
    if not files:
        return False
    for path in files:
        full = f"{worktree}/{path}"
        with open(full, encoding="utf-8") as f:
            lines = f.readlines()
        out = []
        i = 0
        n = 0
        while i < len(lines):
            line = lines[i]
            if MARKER_START.match(line):
                n += 1
                i += 1
                ours = []
                while not MARKER_MID.match(lines[i]):
                    ours.append(lines[i]); i += 1
                i += 1
                theirs = []
                while not MARKER_END.match(lines[i]):
                    theirs.append(lines[i]); i += 1
                i += 1
                out.extend(ours)
                out.extend(theirs)
            else:
                out.append(line)
                i += 1
        with open(full, "w", encoding="utf-8") as f:
            f.writelines(out)
        print(f"resolved {n} conflict block(s) in {path}")
    return True


def dupe_count(worktree):
    from collections import Counter
    import csv
    with open(f"{worktree}/vocabulary/letters-reviewed.csv", encoding="utf-8") as f:
        digests = [row[0] for row in csv.reader(f) if row]
    c = Counter(digests)
    return sum(1 for v in c.values() if v > 1)


def main():
    pr = sys.argv[1]
    worktree = "/Users/robinfay/ia/congressional-member-letters-merge-run2"

    info = json.loads(
        run(["gh", "pr", "view", pr, "--repo", REPO, "--json", "headRefName"]).stdout
    )
    head = info["headRefName"]
    print(f"PR #{pr}: head={head}")

    run(["git", "fetch", "dev", head], cwd=worktree)
    run(["git", "fetch", "dev", "harvest-member-letters"], cwd=worktree)

    # Always merge trunk into the PR branch locally -- a no-op if already an
    # ancestor, otherwise either a clean merge or conflicts to resolve. Don't
    # trust GitHub's cached mergeable status, which can be stale/UNKNOWN right
    # after a flurry of merges.
    branch = f"fix-{pr}"
    run(["git", "checkout", "-B", branch, f"dev/{head}"], cwd=worktree)
    r = run(["git", "merge", "dev/harvest-member-letters", "--no-edit"], cwd=worktree, check=False)
    if "Already up to date" in r.stdout:
        pass
    elif r.returncode != 0:
        resolved = resolve_conflicts(worktree)
        if not resolved:
            print("merge failed but no conflict markers found - needs manual look")
            sys.exit(2)
        run(["git", "add", "-A"], cwd=worktree)
        run(["git", "commit", "--no-edit"], cwd=worktree)
        run(["git", "push", "dev", f"{branch}:{head}"], cwd=worktree)
    else:
        # clean merge commit created locally -- only push if it actually added a new commit
        local_sha = run(["git", "rev-parse", "HEAD"], cwd=worktree).stdout.strip()
        remote_sha = run(["git", "rev-parse", f"dev/{head}"], cwd=worktree).stdout.strip()
        if local_sha != remote_sha:
            run(["git", "push", "dev", f"{branch}:{head}"], cwd=worktree)

    dc = dupe_count(worktree)
    print(f"duplicate digest count after merge-prep: {dc}")
    if dc > 29:
        print(f"!!! DUPLICATE COUNT REGRESSION on PR #{pr}: {dc} > 29 baseline. STOPPING.")
        sys.exit(3)

    r = run(["python3", "-m", "unittest", "discover", "-s", "tests"], cwd=worktree, check=False)
    tail = (r.stdout + r.stderr)[-2000:]
    print(tail)
    if "errors=2" not in tail and "FAILED (errors=2" not in tail and "OK" not in tail:
        print(f"!!! UNEXPECTED TEST RESULT on PR #{pr}. STOPPING for review.")
        print(tail)
        sys.exit(4)

    import time
    last_err = None
    for attempt in range(6):
        r = run(["gh", "pr", "merge", pr, "--repo", REPO, "--merge", "--delete-branch=false"], check=False)
        if r.returncode == 0:
            break
        last_err = r.stderr
        time.sleep(5)
    else:
        print(f"!!! gh pr merge kept failing for #{pr}: {last_err}")
        sys.exit(5)
    print(f"PR #{pr} merged OK, duplicate count {dc}")


if __name__ == "__main__":
    main()
