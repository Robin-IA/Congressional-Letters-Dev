#!/usr/bin/env python3
"""Trigger fresh Wayback (Save Page Now) captures for stale 119th-Congress sites.

    python3 build/trigger_wayback_captures.py --limit 5     # smoke test, 3-5 sites
    python3 build/trigger_wayback_captures.py                # full run (145 sites)
    python3 build/trigger_wayback_captures.py --dry-run       # print what would run

Reads the ``needs_reharvest == True`` rows from
``data/congress119-wayback-status.csv`` (written by
``build/wayback_status_report.py``, the check/report half of issue #1570) and
submits each site's home page to Wayback's Save Page Now (SPN), one at a
time, with a long pause between submissions.

This is a *write* to Wayback's infrastructure, not a CDX read, so it is paced
far more conservatively than ``build/wayback_lookup.py``: Robin's explicit
instruction for this run is that it must not get throttled, even if that
means finishing slowly or finishing only part of the list.

Credentials
-----------
If ``IA_ACCESS_KEY``/``IA_SECRET_KEY`` (also accepts ``IA_ACCESS``/
``IA_SECRET``) are set, this uses the authenticated SPN2 API
(``POST https://web.archive.org/save`` with ``Accept: application/json`` and
``Authorization: LOW <access>:<secret>``), which returns a job id pollable at
``https://web.archive.org/save/status/<job_id>``. As of this script being
written, no such credentials were found anywhere: not in the environment, not
in ``~/.netrc``, not in any config file in this repo or home directory, and
``HISTORY.md`` (#545) already notes the project doesn't have an SPN S3 key
yet. So this run falls back to the **unauthenticated**
``GET https://web.archive.org/save/<url>`` endpoint, which is less reliable
and more prone to rate limiting. Any report from this script should say so
plainly.

Resumable
---------
State lives in ``harvest/wayback/capture-state.json`` (gitignored, same as
``harvest/wayback/cache/``): one record per URL with its outcome
(submitted / confirmed / failed / rate-limited / not-attempted), so re-running
does not resubmit a URL already confirmed or permanently failed.

Rate limiting
-------------
One URL at a time, with a long pause between each (``--pause``, default 18s).
On a 429 or 503 from *either* the save request or the CDX verification
request: stop submitting immediately, sleep at least 2 minutes
(``--backoff-sleep``), then resume at a slower pace (``--slow-pause``,
default 30s). A second 429/503 after that backoff stops the run entirely --
whatever is confirmed so far is kept and written out.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
import wayback_lookup as wl  # noqa: E402  (reuses target() and the CDX endpoint)

STATUS_CSV = ROOT / "data" / "congress119-wayback-status.csv"
STATE_FILE = ROOT / "harvest" / "wayback" / "capture-state.json"
SAVE_UNAUTH = "https://web.archive.org/save/"
SAVE_API = "https://web.archive.org/save"
SAVE_STATUS_API = "https://web.archive.org/save/status/"
UA = {"User-Agent": "ia-congressional-member-letters/0.1 "
                    "(Internet Archive; collections research; contact via Robin-IA GitHub)"}

RATE_LIMIT_CODES = {429, 503}


def load_credentials() -> tuple[str, str] | None:
    import os
    access = os.environ.get("IA_ACCESS_KEY") or os.environ.get("IA_ACCESS")
    secret = os.environ.get("IA_SECRET_KEY") or os.environ.get("IA_SECRET")
    if access and secret:
        return access, secret
    return None


def load_state() -> dict:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text())
    return {}


def save_state(state: dict) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n")


def read_targets(threshold_congress_csv: Path) -> list[dict]:
    rows = list(csv.DictReader(open(threshold_congress_csv, encoding="utf-8")))
    return [r for r in rows if r.get("needs_reharvest") == "True" and r.get("url")]


class RateLimited(Exception):
    pass


def submit_unauthenticated(url: str) -> tuple[bool, str]:
    """GET the unauthenticated SPN endpoint. Returns (ok, note)."""
    target_url = SAVE_UNAUTH + url
    req = urllib.request.Request(target_url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            code = r.getcode()
            r.read(2048)  # drain a bit; don't need the body
            return True, f"http {code}"
    except urllib.error.HTTPError as e:
        if e.code in RATE_LIMIT_CODES:
            raise RateLimited(f"http {e.code} from save endpoint")
        return False, f"http {e.code}"
    except Exception as e:  # noqa: BLE001
        return False, f"error: {e}"


def submit_authenticated(url: str, access: str, secret: str) -> tuple[bool, str]:
    """POST to the SPN2 API. Returns (ok, note-or-job-id)."""
    data = urllib.parse.urlencode({"url": url, "capture_all": "1"}).encode()
    req = urllib.request.Request(
        SAVE_API, data=data, method="POST",
        headers={**UA, "Accept": "application/json",
                 "Authorization": f"LOW {access}:{secret}"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            body = json.loads(r.read().decode("utf-8"))
            job_id = body.get("job_id")
            if not job_id:
                return False, f"no job_id in response: {body}"
            return True, job_id
    except urllib.error.HTTPError as e:
        if e.code in RATE_LIMIT_CODES:
            raise RateLimited(f"http {e.code} from save endpoint")
        return False, f"http {e.code}: {e.read()[:300]}"
    except Exception as e:  # noqa: BLE001
        return False, f"error: {e}"


def poll_job(job_id: str, access: str, secret: str, pause: float) -> tuple[bool, str]:
    req = urllib.request.Request(
        SAVE_STATUS_API + job_id,
        headers={**UA, "Accept": "application/json",
                 "Authorization": f"LOW {access}:{secret}"})
    for _ in range(10):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                body = json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code in RATE_LIMIT_CODES:
                raise RateLimited(f"http {e.code} from status endpoint")
            return False, f"http {e.code}"
        status = body.get("status")
        if status == "success":
            return True, body.get("timestamp", "")
        if status == "error":
            return False, body.get("message", "unknown error")
        time.sleep(pause)
    return False, "timed out polling job status"


def verify_new_capture(url: str, since: str, pause: float) -> str | None:
    """CDX-check for a capture of ``url``'s home page on/after ``since`` (YYYYMMDD).

    Returns the new capture's timestamp, or None if not (yet) visible.
    Raises RateLimited on 429/503.
    """
    tgt, _ = wl.target(url)
    params = {"url": tgt, "from": since, "to": date.today().strftime("%Y%m%d") + "235959",
              "fl": "timestamp,statuscode,mimetype", "collapse": "timestamp:14", "limit": "20"}
    q = wl.CDX + "?" + urllib.parse.urlencode(params)
    try:
        req = urllib.request.Request(q, headers=UA)
        with urllib.request.urlopen(req, timeout=120) as r:
            body = r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        if e.code in RATE_LIMIT_CODES:
            raise RateLimited(f"http {e.code} from CDX verify")
        return None
    except Exception:  # noqa: BLE001
        return None
    if "<html" in body[:500].lower():
        return None
    rows = [ln.split(" ") for ln in body.splitlines() if ln.strip()]
    good = [r[0] for r in rows if len(r) >= 2 and (r[1] == "200" or r[1][:1] == "3")]
    return sorted(good)[-1] if good else None


def run(limit: int | None, pause: float, slow_pause: float, backoff_sleep: float,
        dry_run: bool, retry_failed: bool) -> None:
    today = date.today()
    today_ts = today.strftime("%Y%m%d")
    creds = load_credentials()
    mode = "authenticated SPN2" if creds else "UNAUTHENTICATED (no IA_ACCESS_KEY/IA_SECRET_KEY found)"
    print(f"Mode: {mode}", flush=True)

    targets = read_targets(STATUS_CSV)
    if limit:
        targets = targets[:limit]
    print(f"{len(targets)} candidate site(s) from {STATUS_CSV.name}", flush=True)

    state = load_state()
    current_pause = pause
    rate_limit_strikes = 0

    for i, row in enumerate(targets, 1):
        url = row["url"]
        rec = state.get(url, {})
        if not retry_failed and rec.get("status") in ("confirmed", "failed"):
            print(f"[{i}/{len(targets)}] skip (already {rec['status']}): {url}", flush=True)
            continue

        if dry_run:
            print(f"[{i}/{len(targets)}] would submit: {url}", flush=True)
            continue

        print(f"[{i}/{len(targets)}] submitting: {url}", flush=True)
        try:
            if creds:
                ok, note = submit_authenticated(url, *creds)
                job_id = note if ok else None
            else:
                ok, note = submit_unauthenticated(url)
                job_id = None
        except RateLimited as e:
            rate_limit_strikes += 1
            print(f"    RATE LIMITED on submit: {e}", flush=True)
            state[url] = {"status": "rate-limited", "note": str(e),
                          "checked_on": today.isoformat()}
            save_state(state)
            if rate_limit_strikes >= 2:
                print("    second rate-limit hit -- stopping the run entirely.", flush=True)
                break
            print(f"    backing off {backoff_sleep:.0f}s, then resuming at {slow_pause:.0f}s/submission.",
                  flush=True)
            time.sleep(backoff_sleep)
            current_pause = slow_pause
            continue

        if not ok:
            print(f"    submit failed: {note}", flush=True)
            state[url] = {"status": "failed", "note": note, "checked_on": today.isoformat()}
            save_state(state)
            time.sleep(current_pause)
            continue

        if creds and job_id:
            try:
                success, info = poll_job(job_id, *creds, pause=5.0)
            except RateLimited as e:
                rate_limit_strikes += 1
                print(f"    RATE LIMITED on status poll: {e}", flush=True)
                state[url] = {"status": "rate-limited", "note": str(e),
                              "checked_on": today.isoformat()}
                save_state(state)
                if rate_limit_strikes >= 2:
                    print("    second rate-limit hit -- stopping the run entirely.", flush=True)
                    break
                time.sleep(backoff_sleep)
                current_pause = slow_pause
                continue
            if success:
                print(f"    confirmed via SPN2 job: capture timestamp {info}", flush=True)
                state[url] = {"status": "confirmed", "timestamp": info,
                              "checked_on": today.isoformat(), "via": "spn2-job"}
            else:
                print(f"    SPN2 job did not succeed: {info}", flush=True)
                state[url] = {"status": "failed", "note": info, "checked_on": today.isoformat()}
            save_state(state)
            time.sleep(current_pause)
            continue

        # Unauthenticated path: wait, then verify by re-querying CDX.
        verify_wait = min(current_pause, 20.0)
        time.sleep(verify_wait)
        try:
            new_ts = verify_new_capture(url, today_ts, pause=1.0)
        except RateLimited as e:
            rate_limit_strikes += 1
            print(f"    RATE LIMITED on CDX verify: {e}", flush=True)
            state[url] = {"status": "submitted-unverified", "note": str(e),
                          "checked_on": today.isoformat()}
            save_state(state)
            if rate_limit_strikes >= 2:
                print("    second rate-limit hit -- stopping the run entirely.", flush=True)
                break
            time.sleep(backoff_sleep)
            current_pause = slow_pause
            continue

        if new_ts:
            print(f"    confirmed: new capture {new_ts}", flush=True)
            state[url] = {"status": "confirmed", "timestamp": new_ts,
                          "checked_on": today.isoformat(), "via": "cdx-verify"}
        else:
            print("    submitted, no new capture visible yet in CDX", flush=True)
            state[url] = {"status": "submitted", "note": note,
                          "checked_on": today.isoformat()}
        save_state(state)
        time.sleep(max(current_pause - verify_wait, 0))

    if dry_run:
        return

    confirmed = sum(1 for v in state.values() if v.get("status") == "confirmed")
    failed = sum(1 for v in state.values() if v.get("status") == "failed")
    rate_limited = sum(1 for v in state.values() if v.get("status") == "rate-limited")
    submitted_unconfirmed = sum(1 for v in state.values()
                                 if v.get("status") in ("submitted", "submitted-unverified"))
    print(f"\n{confirmed} confirmed, {failed} failed, {rate_limited} rate-limited, "
          f"{submitted_unconfirmed} submitted-but-unconfirmed, "
          f"{len(targets) - len(state)} not attempted this run", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                  formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--limit", type=int, help="only the first N candidate sites (smoke test)")
    ap.add_argument("--pause", type=float, default=18.0, help="seconds between submissions")
    ap.add_argument("--slow-pause", type=float, default=30.0,
                    help="seconds between submissions after a rate-limit backoff")
    ap.add_argument("--backoff-sleep", type=float, default=120.0,
                    help="seconds to sleep after a 429/503 before resuming")
    ap.add_argument("--retry-failed", action="store_true",
                    help="also retry URLs already marked failed/confirmed in the state file")
    ap.add_argument("--dry-run", action="store_true", help="print candidates, submit nothing")
    a = ap.parse_args()
    run(a.limit, a.pause, a.slow_pause, a.backoff_sleep, a.dry_run, a.retry_failed)


if __name__ == "__main__":
    main()
