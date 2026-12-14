# Changelog

## [1.11.0] - 2026-12-14

Pairs with `bom_web.py` 1.7.0.

### Added
- **Purchases** window: click a project name in the **Projects** column to open the matching part.
  One match opens straight away; several show a small menu ("Project: part") to pick from. The
  window closes and the part is selected on the Parts tab.
- **Phone page** (`bom_web.py` 1.7.0): each project name after "Used in:" on the **Bought** tab is a
  link that opens that part on the Parts tab (tapping elsewhere on the row still opens the order).

## [1.10.0] - 2026-12-14

Pairs with `bom_web.py` 1.6.0.

### Changed
- **Purchases** window: the **Option** column is now **Projects**, the projects that use each
  item. Hover a project name to see which part matched. The option is still saved and still
  searchable; it shows when you hover the item name, and right-click has **Copy option**.
- **Phone page** (`bom_web.py` 1.6.0): each item on the **Bought** tab says "Used in: ..." (or
  "Not used in a project"); the option moved to the end of the date line.
- `bom-tracker --find-purchase` adds the projects as a last column.

### Fixed
- `purchases_import.py` 1.1.1: some emails put AliExpress template text (`$item.skuNew`) where the
  option should be; it's now saved as blank, and the 12 rows that had it were cleaned up.
- `purchases_import.py` 1.2.0: an order whose email shows only pictures now gets one line per
  picture ("Unnamed item 1 of 2 (see order)") instead of one cut-off "Several items" line.
  The 5 such orders so far were named by hand from their pictures; those names end in
  "(from picture)" because they are a best guess.

### How the matching works
- AliExpress emails don't say what a part is for, so items are matched by model number: a word
  of 4+ characters with both letters and digits (`MAX30102`, `N16R8`, `004T`), plus two
  neighbouring words joined (`ESP32-S3` gives `esp32s3`). Sizes and counts (`10pcs`, `12V`) and
  plain `esp32` are ignored. A part matches when it shares one of these words (from its part
  number or name), or its whole part number appears in the item name or option.
- Matches are worked out each time the data loads; nothing new is stored.

## [1.9.0] - 2026-12-14

Pairs with `bom_web.py` 1.4.0 and `purchases_import.py` 1.1.0.

### Added
- **Purchases** — a searchable list of everything you've bought on AliExpress. Open it with
  `Ctrl+P`, the **Purchases (N)** button under **Find Part #**, or **Project → Purchases...**.
  Every word you type has to appear in the item name, option or order number, with a
  letters-and-digits-only fallback (`scd41` finds `SCD-41`). Double-click a row to open that
  order on AliExpress; right-click to copy the item name or order number.
- **Find Part Number** now also lists matching purchases under **Already bought**, with a
  button to see them all in Purchases.
- `bom-tracker --find-purchase TEXT` prints matching purchases (tab-separated) without a window.
- **`purchases_import.py`** reads AliExpress "order confirmed" emails from Gmail (IMAP, read-only,
  nothing is marked read) and saves each item: date, name, option, quantity, order total and
  order number. A nightly user timer (`bom-purchases.timer`, 2:30 AM) looks back 14 days;
  `--all` reads every order email. Login comes from `~/.config/bom-tracker/gmail-imap.pass`
  (a Gmail app password, mode 600) and is never printed or logged.
- **Phone page** (`bom_web.py` 1.4.0) — new **Bought** tab with the same search, and
  **Already bought** matches on the Find # tab. Tap a purchase to open the order.
- Purchases sync like everything else (new `purchases` table, tombstone kind `purchase`).

- **`bom_web.py` 1.5.0** — `pull-purchases` copies only purchases from the server (new
  `/api/purchases`), for a machine that keeps its own projects. The Dell runs it nightly at 3 AM.

### Limits
- AliExpress cuts item names to about 30 characters in its emails, so that's all we have.
  The option text (e.g. `SCD41 Module`) usually carries the model number.
- Orders with many items only show thumbnails in the email; those are saved as one
  "Several items" line with the order number, date and total.
- The email gives only the order total, not each item's price.

## [1.8.0] - 2026-12-13

Pairs with `bom_web.py` 1.3.0.

### Added
- **Find Part Number** — search part numbers across every project at once. Open it with
  `Ctrl+F`, the **Find Part #** button under **+ New Project**, or **Project → Find Part
  Number...**. Matching is partial and case-insensitive, and spaces, dashes and dots are
  ignored as a fallback (so `lm 2596`, `2596` and `LM2596` all find `LM2596`). Results show
  the part number, part name, project, section, quantity and status, with exact matches
  first. Click a result to open that project with the part selected and scrolled into view.
- `bom-tracker --find-pn TEXT` prints matching parts (tab-separated) without opening a window.
- **Phone page** (`bom_web.py` 1.3.0) — new **Find #** tab with the same part number search
  across all projects; tap a result to open its project with the part highlighted. Page-only
  change: sync and the API are unchanged, so other machines don't need the update to keep syncing.

## [1.7.0] - 2026-10-07

Pairs with `bom_web.py` 1.2.0.

### Added
- **Shop notes & blueprints** — every project has a **Notes** tab next to Parts. A note has a
  title, a type (Shop Note, Blueprint, Wiring, Assembly, Safety or Reference) and plain text
  that keeps its spacing, so ASCII sketches and wiring tables survive. Add, edit, delete,
  search, and Copy Text.
- **File attachments** — attach photos, PDFs, drawings or CAD files (up to 15 MB each) to a
  note with **Attach File...** (native file picker, or paste a path). **Open** writes the file
  to a private temp folder and hands it to your default viewer. Files are stored in the
  database, so they sync to your other machines and are included in its backups.
- **Notes in Print BOM** — notes and their attached file names are printed after the parts.
- **Sync and phone** (`bom_web.py` 1.2.0) — notes and attachments sync like parts, and the
  phone page has a Notes tab with upload from the camera or file picker.

### Changed
- The Delete Project confirmation now says the project's notes are deleted with it.
- Update `bom_web.py` on every machine that syncs: older sync clients ignore notes and files.

### Security
- Opening an attachment never launches program or script types (`.sh`, `.desktop`, `.exe`,
  and similar). They are saved to the temp folder and the path is shown instead.

## [1.6.0] - 2026-10-06

### Added
- **Live refresh** — the app notices when another connection changes the database (the
  phone web app, the sync agent, or a second desktop instance) and reloads within about a
  second, keeping your selected project and part. The reload waits until any open dialog is
  closed. A brief "Updated from another device" message appears in the status bar.

### Changed
- The database connection now waits up to 3 s for a lock instead of failing immediately,
  since the web app and sync agent write to the same file.

## [1.5.0] - 2026-10-05

### Added
- **Drag-and-drop import** — drop a `.md` BOM onto the window and the project and its
  parts are created immediately (no dialog).
- **Command-line import** — `bom-tracker file.md ...` imports then opens the app;
  `bom-tracker --import file.md ...` imports headlessly (prints a summary, exit code 1 on
  failure), handy for scripts.
- **Smart re-import (sync)** — importing a BOM for a project that already exists no longer
  creates a duplicate. New parts are added and *empty* fields (part #, vendor, URL, notes)
  are filled in; quantity, price, status and anything you've typed are never overwritten.
  A renamed project is recognised when >= 60% of the incoming parts already live in it.

### Changed
- **Unrecognised table columns are kept** — columns such as `Recommendation`, `Function`,
  `Requirement` or `Material Recommendation` are now merged into the part's notes instead
  of being dropped. Row-number columns (`#`, `No.`, `ID`) are ignored.
- Tables with no recognisable name column are still imported if they look like a parts
  table (they have Part #, Vendor, Qty, Price or URL columns); the first free column is
  used as the name. Pinout / spec tables are skipped as before.
- The Import dialog now goes through the same sync logic as drag-and-drop.

## [1.4.0] - 2026-06-29

### Added
- **Draggable sidebar** — the Projects panel can now be resized by dragging the
  divider between it and the parts area. Width is clamped between 140 px and 480 px.
  The splitter highlights gold on hover (matching the app accent colour) and grey
  otherwise.

## [1.3.0] - 2026-06-29

### Added
- **Markdown BOM Import** — `Project → Import from Markdown...` parses any Markdown file
  and creates a project with all parts pre-populated.
  - First `# Heading` becomes the project name; body text before the first table becomes
    the description.
  - Common title prefixes (`Bill of Materials (BOM):`, `BOM:`, etc.) are stripped
    automatically from the project name.
  - All tables in the file are scanned and merged into one project.
  - Columns matched case-insensitively by name: `Part Name` / `Item` / `Component` /
    `Material`, `Part #` / `SKU`, `Vendor`, `Qty`, `Unit Price`, `Status`,
    `Description` / `Description / Specification`, `Notes`, `URL`.
  - Inline Markdown formatting (`**bold**`, `*italic*`, `` `code` ``) stripped from
    cell values automatically.
  - Non-integer quantities (`As needed`, `1 spool`, `2–4`) handled gracefully — falls
    back to qty 1 with the raw value appended to notes.
  - `Description` and `Notes` columns merged as `spec — note` when both are present.
  - **Preview step** shows project name, description, and up to 8 parts before
    committing to the database.
  - **Browse button** uses `kdialog` (KDE/Plasma) with `zenity` (GNOME/GTK) as fallback.
- **Section grouping** — `## Headings` in Markdown files are tracked during import and
  stamped onto each part as its section. Parts table displays dim `▸ Section Name` header
  rows between groups. Section is the primary sort key; the user-chosen column sort is
  secondary within each section.
- **`section` field** added to `Part` and SQLite schema. Existing databases are
  auto-migrated via `ALTER TABLE parts ADD COLUMN section` on first launch.

### Fixed
- **Column resize** — switched parts table from `SizingStretchProp` to `SizingFixedFit`
  so dragging a column border only affects that column; `Notes` column uses
  `WidthStretch` to fill remaining space.
- **Browse button** — now correctly finds and uses `kdialog` on KDE/Plasma systems
  where `zenity` is not installed.

## [1.2.0] - 2026-05-29

### Added
- **Print BOM** — toolbar button and Project menu item that generate a print-ready HTML file
  for the selected project and open it in the default browser. The page auto-triggers
  `window.print()` on load, shows all columns (Part Name, Part #, Vendor, Qty, Unit Price,
  Total, Status, Notes), includes a grand total footer row, links part names to their URLs,
  and uses `@media print` CSS for clean output. File written to `/tmp/bom_<project>.html`.

## [1.1.2] - 2026-05-29

### Fixed
- **No emoji in search hint** — removed 🔍 glyph from search placeholder; ImGui font atlas does not cover emoji codepoints, causing startup font errors
- **Shell injection in open_url** — replaced `system()` call with `fork()`+`execl()` to prevent malicious URLs from executing shell code
- **NULL crash in db_load** — `sqlite3_column_text` can return NULL for empty columns; added `col_str()` helper with null guard throughout
- **Status bar never clears** — DB error messages now fade out over 3 s and clear after 8 s
- **Double sort per frame** — sort lambda extracted to `do_sort()` and called once; the redundant duplicate inside `SpecsDirty` replaced with the shared call
- **Selected project lost after db_load** — added `g_sel_project_id` mirroring the pattern used for parts; selection survives reloads and reorders

### Changed
- Header bar no longer duplicates the subtotal — shows part count and installed progress only; cost is shown exclusively in the footer
- Added `PRAGMA synchronous = NORMAL` for faster writes under WAL mode

## [1.1.1] - 2026-05-29

### Added
- **Running subtotal footer** — bottom of the parts panel shows a live subtotal (excl. tax & shipping) in accent gold
- Footer is filter-aware: subtotal only counts rows matching the current search filter
- Left side shows part count; updates to "X / Y parts shown" when a search is active

### Fixed
- Sort/filter state hoisted above `BeginTable` so footer and table rows always walk the same ordered, filtered view

## [1.1.0] - 2026-05-29

### Fixed
- **Selection ID bug** — `g_sel_part_id` was always updated regardless of whether
  a row was clicked (missing braces around the `if(Selectable)` body). Selection
  now correctly tracks across `db_load()` reloads.
- **PRAGMA foreign_keys** — was combined in a multi-statement `sqlite3_exec` call;
  now called as a dedicated single statement immediately after `sqlite3_open`, so
  cascade deletes reliably fire.
- **About modal from menu bar** — `ImGui::OpenPopup()` called inside `BeginMenuBar`
  context caused the dialog to never open. Fixed by setting `g_show_about = true`
  and letting `draw_modals()` fire `OpenPopup` from the correct stack context.
- **WAL mode** — added `PRAGMA journal_mode = WAL` for better concurrent safety.
- **DB open error** — no feedback when `sqlite3_open` fails; now populates status bar.
- **NULL HOME env** — graceful fallback to `/tmp` if `$HOME` is not set.
- **Delete Project menu item** — was always enabled; now greyed out when no project
  is selected.
- **`g_show_edit_project = false` dead code** — redundant flag clears inside modal
  success blocks removed (flag is cleared on `OpenPopup` call, not inside the modal).
- **`io.IniFilename = nullptr`** — suppressed imgui.ini being written to the working
  directory on every run.

### Added
- **Embedded window icon** — 32×32 RGBA BOM-themed icon (gold circuit aesthetic)
  set on the GLFW window via `glfwSetWindowIcon` (appears in title bar and taskbar).
- **Ctrl+N keyboard shortcut** — opens New Project dialog from anywhere in the app.
- **Installed parts counter** — header now shows `(X/Y installed)` progress alongside
  the project total cost.
- **Newly-added part auto-select** — after adding a part, that part is automatically
  selected in the table.
- **Project description tooltip** — hovering a project name in the sidebar shows the
  description as a tooltip.
- **Case-insensitive sort** — `ORDER BY name COLLATE NOCASE` for both projects and
  parts in all queries.
- **Hand cursor on clickable About links** — repo URL and DB path in About dialog now
  show a hand cursor on hover.
- **`format_price` zero_as_dash flag** — Total column now shows `$0.00` for free
  parts (previously showed em-dash, making free items look like they had no price).
- **`reinterpret_cast`** — replaced C-style casts on `sqlite3_column_text` return values.
- **README.md** and **CHANGELOG.md** added.
- **`.desktop` file** install instructions in README.

### Changed
- Version bumped to `1.1.0`.
- Default window size increased to 1160×700.
- Search box width increased to 220px.
- Notes truncation now uses a Unicode ellipsis (`…`) instead of `...`.
- Em-dash (`—`) used consistently for empty part number, vendor, notes cells.

## [1.0.0] - 2026-05-26

Initial release. Dear ImGui + SQLite3 BOM tracker with projects, parts, status
tracking, sortable table, search, and URL support.
