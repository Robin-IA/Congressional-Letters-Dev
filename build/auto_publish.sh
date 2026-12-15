#!/bin/bash
# Merge the PC's returns, every so often, and republish the explorers on a
# fixed daily schedule, until stopped.
#
#   build/auto_publish.sh                 # merge-check every 15 minutes
#   EVERY=1800 PUBLISH_SLOTS="13:00 23:00" CONDITIONAL_SLOT=06:00 build/auto_publish.sh
#
# Each round:
#   1. fetches the PC's return branches from the dev remote, and merges any
#      that moved since the last round (merge_render.py --apply, which adds
#      only what the Mac lacks) -- unchanged, and still every EVERY seconds,
#      so data stays current between scheduled publishes even though
#      publishing itself no longer happens on this timer;
#   2. if the clock (America/New_York) has reached a time in PUBLISH_SLOTS
#      that hasn't been done yet today, refreshes the committee-letters
#      corpus shard (committee_letters_to_corpus.py -- filed committee
#      letters never reach a build without this; see the project's
#      auto-memory note project_committee_letters_corpus_adapter), rebuilds
#      every explorer (build_congress.py --copy-thumbs), the Download data
#      CSVs, the vocabulary and the home page, then the Patterns page's own
#      four visualizations (build_topics_viz.py, build_topics_by_state_viz.py,
#      build_knowledge_graph.py and build_bills_viz.py -- these are not part
#      of build_hub.py itself and were going stale with no automatic publish
#      path at all, discovered 14 December 2026 chasing #2271: a state's
#      member breakdown and its state-shaped highlight both already worked
#      in the committed code, just never reached the live site), writes the
#      progress report (build/progress.py -> PROGRESS.md and progress.csv in
#      the letters-from-congress-OCR checkout, from the explorers just
#      built, so it describes what is about to go live), and runs
#      publish_explorers.sh. A failed report does not stop a publish.
#      build_bills_viz.py reuses whatever data/bills-119-*.json already
#      holds; it does not call the slow, resumable fetch_congress_bills.py,
#      which stays a manual, occasional step same as the Wayback harvests.
#      CONDITIONAL_SLOT is the same, except it only runs if
#      vocabulary/letters-reviewed.csv has more rows than at the last
#      publish -- new letters, not just new vocabulary or thumbnails.
#
# Robin asked for this on 13 December 2026: at most one publish between
# 11:15 PM and 6:30 AM EST (the 06:00 slot, conditional on new letters), and
# PUBLISH_SLOTS="13:00 23:00" otherwise. Replaces the earlier trigger
# (a PC merge, MIN_NEW new thumbnails, or MAX_AGE seconds elapsed with
# anything changed) with fixed clock times, so the publish cadence doesn't
# depend on how much happened to change recently.
#
# Each slot is decided once: the first round whose America/New_York clock is
# at or past the slot time, for a calendar date not already recorded against
# that slot in auto-publish-state, marks it done for today -- whether it
# published, skipped (CONDITIONAL_SLOT, no new letters), or failed. A failed
# attempt is NOT marked done, so the next round (EVERY seconds later, same
# day) retries it, the same way a plain publish failure always could before;
# the failure-issue safeguard below still applies either way.
#
# The vocabulary is rebuilt because its counts come from the explorers just
# built: new OCR can give a committee or caucus its first letter
# (committees.py, caucuses.py), and without this the letter is tagged but the
# term is missing from By topic until the next manual rebuild.
#
# GitHub Pages allows 10 builds an hour per repository; three publishes a day
# is well inside that regardless.
#
# Remembers which commit of each branch it merged, and which slot/date it
# last handled, in harvest/letters/auto-publish-state, so a restart does not
# merge or publish twice. Logs to harvest/letters/auto-publish.log.
#
# A publish failure files an issue instead of just retrying silently forever
# (Robin, 13 December 2026, #2041 -- a vocabulary gap failed every publish
# for over a day with nothing surfacing it until someone happened to read
# this log by hand). The failure is fingerprinted from the round's own build
# output (not this script's own timestamped log lines, which would make every
# round look like a new failure), stored in auto-publish-state, so a
# recurring identical failure is only filed once -- later rounds just note
# "still failing, see issue #N" -- and a publish that succeeds again closes
# the issue it filed, with a comment.
set -u
cd "$(dirname "$0")/.." || exit 1
EVERY="${EVERY:-900}"
REMOTE="${REMOTE:-dev}"
ISSUE_REPO="${ISSUE_REPO:-Robin-IA/Congressional-Letters-Dev}"
# HH:MM in America/New_York, space-separated: always publish once the clock
# reaches one of these and today's date isn't already recorded for it.
PUBLISH_SLOTS="${PUBLISH_SLOTS:-13:00 23:00}"
# Same, but only if vocabulary/letters-reviewed.csv has grown since the last
# publish (any slot) -- no new letters, no publish, even past this time.
CONDITIONAL_SLOT="${CONDITIONAL_SLOT:-06:00}"
# The PC's return branches, by name: a branch not listed here is never merged.
# PC_BRANCHES (space-separated) replaces the list without editing this file.
read -r -a BRANCHES <<< "${PC_BRANCHES:-pc-render-return-2 pc-render-return-3 pc-ocr-return-106-115 pc-ocr-return-116-119}"
STATE=harvest/letters/auto-publish-state
LOG=harvest/letters/auto-publish.log
mkdir -p "$(dirname "$STATE")"; touch "$STATE"

say() { echo "$(date '+%Y-%m-%d %H:%M:%S')  $*" | tee -a "$LOG"; }
now_hm() { TZ=America/New_York date +%H:%M; }
today() { TZ=America/New_York date +%Y-%m-%d; }
count_thumbs() { find thumbs -name '*.webp' | wc -l | tr -d ' '; }
count_letters() { tail -n +2 vocabulary/letters-reviewed.csv 2>/dev/null | wc -l | tr -d ' '; }
last_of() { grep "^$1 " "$STATE" | tail -1 | cut -d' ' -f2; }
remember() { grep -v "^$1 " "$STATE" > "$STATE.tmp"; echo "$1 $2" >> "$STATE.tmp"; mv "$STATE.tmp" "$STATE"; }

# The slot due right now, if any: the latest PUBLISH_SLOTS or CONDITIONAL_SLOT
# entry that is <= the current America/New_York HH:MM and not yet recorded
# for today. Prefers an unconditional slot over the conditional one if both
# are somehow due at once (e.g. after a long outage).
due_slot() {
  local hm; hm=$(now_hm); local d; d=$(today)
  local best="" conditional=0
  for slot in $PUBLISH_SLOTS; do
    if [[ "$hm" > "$slot" || "$hm" == "$slot" ]] && [ "$(last_of "slot-$slot")" != "$d" ] \
       && { [ -z "$best" ] || [[ "$slot" > "$best" ]]; }; then
      best="$slot"; conditional=0
    fi
  done
  if [ -z "$best" ] && [[ "$hm" > "$CONDITIONAL_SLOT" || "$hm" == "$CONDITIONAL_SLOT" ]] \
     && [ "$(last_of "slot-$CONDITIONAL_SLOT")" != "$d" ]; then
    best="$CONDITIONAL_SLOT"; conditional=1
  fi
  echo "$best $conditional"
}

say "=== auto publish: merge-check every ${EVERY}s; publish at ${PUBLISH_SLOTS} EST, and at ${CONDITIONAL_SLOT} EST only if new letters were filed ==="

# A slot whose time passed more than GRACE_MINUTES ago, the moment this
# process starts, is marked done for today WITHOUT publishing -- not
# caught up. A slot that passed only recently (within the grace window)
# is left alone, so a normal start shortly after its time still fires it
# once, the first time the main loop checks.
#
# Found the hard way (13 December 2026): starting mid-evening, after
# PUBLISH_SLOTS' 13:00 and CONDITIONAL_SLOT's 06:00 had both already
# passed hours earlier in the day, fired all three slots back-to-back
# within under an hour (23:16, 23:37, 23:59) -- three full
# rebuild-and-publish cycles in one evening, the opposite of what a
# fixed daily schedule is for, and one of them raced a concurrent manual
# publish on the same explorer repos (benign here, since both were
# publishing identical content, but not something to rely on).
GRACE_MINUTES="${GRACE_MINUTES:-30}"
to_minutes() {  # "HH:MM" -> minutes since midnight (10# guards leading zeros)
  local h="${1%%:*}" m="${1##*:}"
  echo $((10#$h * 60 + 10#$m))
}
hm0=$(now_hm); d0=$(today); now0_min=$(to_minutes "$hm0")
for slot in $PUBLISH_SLOTS $CONDITIONAL_SLOT; do
  if [[ "$hm0" > "$slot" || "$hm0" == "$slot" ]] && [ "$(last_of "slot-$slot")" != "$d0" ]; then
    if [ $((now0_min - $(to_minutes "$slot"))) -gt "$GRACE_MINUTES" ]; then
      remember "slot-$slot" "$d0"
      say "${slot} EST passed more than ${GRACE_MINUTES} minutes before this process started; skipping today, not catching up"
    fi
  fi
done

while true; do
  merged=0
  git fetch -q "$REMOTE" 2>>"$LOG" || say "fetch failed; trying again next round"
  for b in "${BRANCHES[@]}"; do
    sha=$(git rev-parse -q --verify "$REMOTE/$b" 2>/dev/null) || continue
    [ "$sha" = "$(last_of "$b")" ] && continue
    tmp=$(mktemp -d)
    if git archive "$REMOTE/$b" | tar -x -C "$tmp" \
       && python3 build/pc/merge_render.py "$tmp" --apply >>"$LOG" 2>&1; then
      remember "$b" "$sha"; merged=1
      say "$b: merged ${sha:0:9}"
    else
      say "$b: merge FAILED for ${sha:0:9}; see $LOG"
    fi
    rm -rf "$tmp"
  done

  read -r slot conditional <<< "$(due_slot)"
  if [ -n "$slot" ] && [ "$conditional" = 1 ]; then
    letters_now=$(count_letters)
    letters_last=$(last_of letters-at-publish); letters_last=${letters_last:-0}
    if [ "$letters_now" -le "$letters_last" ]; then
      say "${slot} EST slot: no new letters since the last publish ($letters_now, was $letters_last); not publishing"
      remember "slot-$slot" "$(today)"
      slot=""
    fi
  fi
  if [ -n "$slot" ]; then
    now=$(count_thumbs)
    say "publishing (${slot} EST slot): $now thumbnails"
    round_log=$(mktemp)
    if { python3 build/committee_letters_to_corpus.py \
         && python3 build/build_congress.py 105-119 --copy-thumbs \
         && python3 build/export_csv.py \
         && python3 build/build_vocabulary.py \
         && python3 build/build_hub.py \
         && python3 build/build_topics_viz.py \
         && python3 build/build_topics_by_state_viz.py \
         && python3 build/build_knowledge_graph.py \
         && python3 build/build_bills_viz.py \
         && { python3 build/progress.py || echo "progress report FAILED; publishing anyway"; } \
         && bash build/publish_explorers.sh; } >>"$round_log" 2>&1; then
      cat "$round_log" >> "$LOG"
      remember thumbs-at-publish "$now"
      remember letters-at-publish "$(count_letters)"
      remember "slot-$slot" "$(today)"
      failed=$(grep -c "PUSH FAILED\|not pushing" <(tail -40 "$LOG"))
      say "published$( [ "$failed" -gt 0 ] && echo "; $failed push problem(s), see the log")"
      prev_issue=$(last_of publish-failure-issue)
      if [ -n "$prev_issue" ]; then
        gh issue comment "$prev_issue" --repo "$ISSUE_REPO" \
          --body "Resolved: the next publish after this started failing succeeded, $(date '+%Y-%m-%d %H:%M:%S')." \
          >>"$LOG" 2>&1 \
          && gh issue close "$prev_issue" --repo "$ISSUE_REPO" >>"$LOG" 2>&1 \
          && say "closed publish-failure issue #$prev_issue"
        remember publish-failure-issue ""
        remember publish-failure-signature ""
      fi
    else
      cat "$round_log" >> "$LOG"
      say "publish FAILED; see $LOG (the ${slot} EST slot is not marked done, so the next round retries it)"
      # Fingerprinted from the round's own build output only (not this
      # script's timestamped "say" lines, which would make every round's
      # signature unique even for the identical underlying failure).
      sig=$(grep -v '^[[:space:]]*$' "$round_log" | tail -5 | shasum -a 256 | cut -c1-12)
      prev_sig=$(last_of publish-failure-signature)
      prev_issue=$(last_of publish-failure-issue)
      if [ -n "$prev_issue" ] && [ "$sig" = "$prev_sig" ]; then
        say "publish still failing the same way as issue #$prev_issue; not filing again"
      else
        body=$(mktemp)
        { echo "Auto-publish started failing. Last 40 lines of this round's build output:"
          echo; echo '```'; tail -40 "$round_log"; echo '```'
          echo; echo "Logged in \`$LOG\` on the machine running \`build/auto_publish.sh\`."
        } > "$body"
        title="auto_publish.sh failing: $(grep -v '^[[:space:]]*$' "$round_log" | tail -1 | cut -c1-80)"
        if created=$(gh issue create --repo "$ISSUE_REPO" --title "$title" \
                     --body-file "$body" 2>>"$LOG"); then
          issue_num=${created##*/}
          remember publish-failure-signature "$sig"
          remember publish-failure-issue "$issue_num"
          say "filed $created for this failure"
        else
          say "could not file an issue for this failure; see $LOG"
        fi
        rm -f "$body"
      fi
    fi
    rm -f "$round_log"
  fi
  sleep "$EVERY"
done
