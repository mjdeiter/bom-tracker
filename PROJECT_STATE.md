# BOM Tracker — Project State

_Last updated: 2026-12-14 (v1.11.0)_

## What it is
Desktop Bill of Materials tracker: Dear ImGui + GLFW + SQLite3, C++17, single file
`bom_tracker.cpp`. `build.sh` builds and installs to `~/.local/bin/bom-tracker`
(Linux and macOS branches). `bom_web.py` is the phone/web version (bom-web.service on
ELITEBOOK, Tailscale 100.64.0.2:8787) and also does sync.

Data: `~/.local/share/bom-tracker/bom.db`. 1.9.0 adds a `purchases` table (backup taken first:
`backups/bom-20261214-pre-purchases.db`).

## Current version: 1.11.0
- Projects column is clickable (Matt's ask): `PurchaseUse::hits` holds {project_id, part_id, label};
  one hit jumps straight away, several open a popup menu. The jump (in `draw_purchases_modal`, after
  EndTable) sets the selection, clears the filter, switches to Parts, scrolls and closes the window.
  Column 0's span-all Selectable has `AllowOverlap` so the cell gets the click.
- `bom_web.py` 1.7.0: `usedIn()` returns [{n, id}] (first matching part per project); names are links
  calling `jump(id)` with stopPropagation so the row's open-order click doesn't fire.

## Previous: 1.10.0
- Purchases window: Option column replaced by **Projects** (Matt's ask, 2026-12-14). Option data is
  kept in the db, shown in the item tooltip, searchable, and copyable from the right-click menu.
- Matching: `match_purchases_to_projects()` runs at the end of `db_load()` and fills
  `g_purchase_uses` (parallel to `g_purchases`). Rules in `is_model_word()` / `model_words()`:
  4+ chars with letters and digits, neighbour pairs joined, units and plain "esp32" skipped; or the
  part's whole compact part number inside the item text. Nothing stored. On 2026-12-14 data: 8 of 76
  purchases match (SHT31, ESP32-C3 x2, MAX98357A, ESP32-S3 N16R8, MAX30102, 004T x2).
- `--find-purchase` prints projects as a 7th column.
- `bom_web.py` 1.6.0: same matcher in JS (`isMW`, `mwords`, `usedIn`, cached per data load);
  Bought rows show "Used in: ...". Desktop and phone give identical results (checked).

## Previous: 1.9.0
- New: **Purchases** window (Ctrl+P / sidebar button / Project menu), read-only list of AliExpress
  items from order emails. Code: `Purchase`, `db_load_purchases()`, `find_purchases()`,
  `draw_purchases_modal()`, `open_purchases()`. Find Part # shows "Already bought" matches.
- New CLI: `bom-tracker --find-purchase TEXT` (exit 0 = matches, 1 = none, 2 = no text).
- `purchases_import.py` 1.1.0 fills the table from Gmail over IMAP (read-only). Uuid is
  `ae-<order>-<n>`, so re-runs add nothing twice, and a purchase you delete stays deleted.
  Nightly: `bom-purchases.timer` (user unit, 2:30 AM, 14-day look-back). Log:
  `journalctl --user -u bom-purchases.service`. Imported 2026-12-14: 76 orders since 2025-10-13.
  Picture-only orders (no names in the email): importer 1.2.0 saves "Unnamed item N of K (see order)"
  rows. The 5 existing ones were renamed from their pictures, "(from picture)" (81 rows total,
  backup backups/bom-20261214-pre-picture-names.db). Re-runs never overwrite a row (insert or ignore).
- `bom_web.py` 1.4.0: purchases in `/api/data` and sync; **Bought** tab; Find # shows matches.
  1.5.0: `/api/purchases?since=` and the `pull-purchases` command (touches only the purchases
  table; used by the Dell). Upgraded machines do one full pull (state file gets "v": 2).
- App password lives only in `~/.config/bom-tracker/gmail-imap.pass` (600). If Gmail rejects it,
  make a new app password and save it there.

## Previous: 1.8.0
- New: **Find Part Number** (Ctrl+F / "Find Part #" sidebar button / Project menu).
  Searches `part_number` across all projects, partial + case-insensitive, with a
  letters-and-digits-only fallback. Click a result to jump to the project/part.
  Code: `pn_compact()`, `find_parts_by_pn()`, `draw_find_pn_modal()`, `open_find_pn()`.
- New CLI: `bom-tracker --find-pn TEXT` (headless; exit 0 = matches, 1 = none, 2 = no text).
- Web/phone page (`bom_web.py` 1.3.0): **Find #** tab does the same cross-project search in the
  browser (JS `findPN()`, `renderFind()`, `jump()` in PAGE). bom-web.service restarted 2026-12-13
  and serving 1.3.0. Sync/API unchanged from 1.2.0.

## Machines
- ELITEBOOK: source ~/Projects/bom-tracker (git, GitHub mjdeiter/bom-tracker).
- Dell 3390 (Devuan): separate copy at ~/Projects/bom-tracker with its own db
  (copied 2026-12-13, not synced). Rebuilt with each release by copying bom_tracker.cpp.
  On 1.9.0 since 2026-12-14. Gets purchases only (not projects) via
  `bom_web.py pull-purchases` from cron at 3:00 AM (after the ELITEBOOK's 2:30 import);
  log ~/.local/share/bom-tracker/purchases-pull.log. Has all 76 as of 2026-12-14.
- MacBook Air: git clone at ~/Projects/bom-tracker, `./build.sh` makes BOM Tracker.app.
  Syncs with ELITEBOOK via launchd agent com.matt.bom-sync (`bom_web.py sync --watch`,
  log ~/.local/share/bom-tracker/sync.log). On 1.9.0 with all purchases since 2026-12-14.

## Testing notes
- Search logic is shared by the window and `--find-pn`, so the CLI tests it headlessly.
- Phone page checked with headless Brave (DevTools protocol script) against a spare server on
  127.0.0.1 with a db copy: search, no-match, and tap-to-jump with highlight.
- Window checked on a virtual screen (xvfb-run + a throwaway test build with a
  preset query and a scripted click), against a copy of the db under a fake HOME.

## Leftovers / ideas
- `bom-tracker.svg` custom icon and the `.desktop` file pointing at it (added 2026-12-13).
- Old one-off patch scripts (bom_patch.py, bom_section_patch.py, *.inc) are from June.
