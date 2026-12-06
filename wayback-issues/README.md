# Wayback access faults

A record of specific Wayback Machine captures that CDX's own index says
exist — listed with a status and a content digest — but that cannot
actually be retrieved on replay. One row per encounter in `access-faults.csv`.

## What belongs here

A URL + timestamp CDX lists as a capture with a real status (almost always
`200`) and a digest, where replaying it
(`web.archive.org/web/<timestamp>/<url>`) returns an error instead of the
file, confirmed reproducible — retried on a day Wayback was otherwise
working normally, not during a rate-limit or an outage.

## What does not belong here

- **A URL simply not yet captured.** No row in CDX for it at all, or no
  capture near the date needed. This is normal and expected — not every
  live page has been archived — and is a harvesting/coverage gap, not a
  Wayback fault. Nothing to log here.
- **Ordinary rate-limiting or a temporary outage.** The periodic full
  "Internet Archive: Temporarily Offline" banner, a 429/503, or a
  "connection refused" that clears on retry a few seconds later. These
  clear on their own and say nothing about a specific capture being
  genuinely broken. (One real instance already excluded on this basis:
  during #559's work, a "connection refused" on an Ernst/Barr CDX retry
  turned out to be transient — every query succeeded on a second try —
  so it was not logged here.)
- **A capture that replays fine but is truncated or corrupt at the
  source** (crawled incompletely, cut at a byte cap, a broken PDF
  structure). The capture *works*; the bytes it holds are just
  incomplete. That is a salvage/OCR problem, tracked in
  `docs/methodologies/ocr-recovery-status.md`, not a Wayback access fault.
- **A capture CDX lists as something other than 200** (a 404, a redirect)
  that replays consistently with what CDX says. That is CDX correctly
  describing a real 404/redirect, not a fault.

## Columns

`access-faults.csv`: `url, capture_timestamp, date_encountered,
alternate_capture_tried, alternate_resolved, overview`

- `url` / `capture_timestamp`: the exact capture CDX lists as good.
- `date_encountered`: when this project found the fault (not the capture's
  own timestamp).
- `alternate_capture_tried`: `none` if CDX has no other capture of the
  same URL to fall back on, otherwise the timestamp of the alternate
  capture tried.
- `alternate_resolved`: `yes`/`no`/`n/a` (n/a when `alternate_capture_tried`
  is `none`).
- `overview`: one or two sentences — what CDX claims, what actually
  happens on replay, and anything specific noticed about the failure
  (an error code, a metadata anomaly).

Append-only, newest first is not required — add new rows at the end.
