# BOM Tracker — Project State

_Last updated: 2026-12-13 (v1.8.0)_

## What it is
Desktop Bill of Materials tracker: Dear ImGui + GLFW + SQLite3, C++17, single file
`bom_tracker.cpp`. `build.sh` builds and installs to `~/.local/bin/bom-tracker`
(Linux and macOS branches). `bom_web.py` is the phone/web version (bom-web.service on
ELITEBOOK, Tailscale 100.64.0.2:8787) and also does sync.

Data: `~/.local/share/bom-tracker/bom.db` (no schema change in 1.8.0).

## Current version: 1.8.0
- New: **Find Part Number** (Ctrl+F / "Find Part #" sidebar button / Project menu).
  Searches `part_number` across all projects, partial + case-insensitive, with a
  letters-and-digits-only fallback. Click a result to jump to the project/part.
  Code: `pn_compact()`, `find_parts_by_pn()`, `draw_find_pn_modal()`, `open_find_pn()`.
- New CLI: `bom-tracker --find-pn TEXT` (headless; exit 0 = matches, 1 = none, 2 = no text).
- Web/phone page (`bom_web.py` 1.2.0) does NOT have the cross-project search yet; its search
  box still filters only the open project.

## Machines
- ELITEBOOK: source ~/Projects/bom-tracker (git, GitHub mjdeiter/bom-tracker).
- Dell 3390 (Devuan): separate copy at ~/Projects/bom-tracker with its own db
  (copied 2026-12-13, not synced). Rebuilt with each release by copying bom_tracker.cpp.
- MacBook Air: see below.

## Testing notes
- Search logic is shared by the window and `--find-pn`, so the CLI tests it headlessly.
- Window checked on a virtual screen (xvfb-run + a throwaway test build with a
  preset query and a scripted click), against a copy of the db under a fake HOME.

## Leftovers / ideas
- `bom-tracker.svg` custom icon and the `.desktop` file pointing at it (added 2026-12-13).
- Old one-off patch scripts (bom_patch.py, bom_section_patch.py, *.inc) are from June.
