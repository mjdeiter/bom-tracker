# BOM Tracker

A lightweight Bill of Materials tracker built with [Dear ImGui](https://github.com/ocornut/imgui) and SQLite3.
Designed for hardware hobbyists, makers, and homelab builders who want a fast, offline, no-nonsense parts tracker.

Also has a phone-friendly web UI and live sync between machines: see [WEB.md](WEB.md).

![BOM Tracker](https://raw.githubusercontent.com/mjdeiter/bom-tracker/master/screenshot.png)

## Features

- **Markdown Import** — drop a `.md` file on the window, run `bom-tracker file.md`
  (or `bom-tracker --import file.md` with no window), or use
  `Project → Import from Markdown...` to create a project from any Markdown BOM;
  columns matched by name, any other column is kept in the part's notes, `##` headings
  become section groups, and re-importing a project that already exists syncs it
  (adds new parts, fills empty fields, never overwrites your edits)
- **Resizable sidebar** — drag the divider between the Projects panel and parts area to
  adjust the sidebar width (140 px – 480 px)
- **Section grouping** — parts are grouped under collapsible `▸ Section` header rows
  matching the `##` structure of the source Markdown
- **Projects** — organize parts into named projects with an optional description
- **Parts list** — track name, part number, vendor, URL, quantity, unit price, status, and section
- **Status tracking** — Needed / Ordered / In Stock / Installed with color coding
- **Auto-totals** — per-project cost total and installed/total part count in the header
- **Sortable table** — click any column header to sort (section grouping preserved)
- **Search** — filter parts by name, part number, vendor, notes, or URL
- **Find Part Number** — search part numbers across every project at once (`Ctrl+F`, the
  `Find Part #` button, or `Project → Find Part Number...`); partial, case-insensitive, and
  dashes/spaces don't matter. Shows each match's project and section; click one to jump to it.
  From a terminal: `bom-tracker --find-pn LM2596`
- **Purchases** — everything you've bought on AliExpress, read from your order emails by
  `purchases_import.py` and searchable with `Ctrl+P`. Find Part Number shows matches as
  "Already bought". The **Projects** column shows which of your projects use each item,
  matched by model number. Click a project to open the part. From a terminal: `bom-tracker --find-purchase scd41`
- **One-click URLs** — double-click any part row (or use Open URL button) to open in browser
- **Print BOM** — generates a print-ready HTML file for the selected project (notes included)
- **Shop notes & blueprints** — a Notes tab per project for wiring, assembly and safety notes
  (plain text, spacing kept), with photos, PDFs and drawings attached (up to 15 MB each);
  they sync to your other machines and the phone page
- **Persistent storage** — SQLite3 database at `~/.local/share/bom-tracker/bom.db`
- **Embedded icon** — gold BOM-themed icon in both window title bar and taskbar
- **Keyboard shortcuts** — `Ctrl+N` new project, `Ctrl+F` find part number, `Ctrl+P` purchases

## Requirements

- Linux (X11 or Wayland/XWayland)
- GCC / G++ with C++17
- GLFW3, OpenGL, SQLite3 development headers

```bash
# Arch / CachyOS
sudo pacman -S glfw sqlite3 mesa

# Debian / Ubuntu
sudo apt install libglfw3-dev libsqlite3-dev libgl-dev
```

You also need ImGui vendored in an `imgui/` subdirectory (not included in this repo — see Build section).

## Build

```bash
git clone https://github.com/mjdeiter/bom-tracker
cd bom-tracker

# Vendor ImGui (copy from your existing project or clone separately)
git clone https://github.com/ocornut/imgui imgui
# Checkout a recent stable tag if you like: cd imgui && git checkout v1.90.x

bash build.sh
```

`build.sh` compiles and installs to `~/.local/bin/bom-tracker`.

## Install desktop entry (taskbar / app launcher)

```bash
mkdir -p ~/.local/share/applications
cat > ~/.local/share/applications/bom-tracker.desktop << 'DESKTOP'
[Desktop Entry]
Name=BOM Tracker
Comment=Bill of Materials tracker
Exec=/home/$USER/.local/bin/bom-tracker
Icon=utilities-system-monitor
Terminal=false
Type=Application
Categories=Utility;
DESKTOP
```

## Usage

| Action | How |
|---|---|
| New project | `+ New Project` button or `Ctrl+N` |
| Import from Markdown | `Project → Import from Markdown...`, browse to a `.md` file, Preview, Import |
| Edit/delete project | Select project, use `Project` menu or toolbar |
| Add part | Select a project, click `+ Add Part` |
| Edit/delete part | Select a row, click `Edit` or `Delete` |
| Open part URL | Double-click a row, or select + `Open URL` |
| Print BOM | Select a project, click `Print BOM` |
| Search | Type in the search box (top-right of parts panel) |
| Find a part number in any project | `Ctrl+F` or `Find Part #`, type all or part of the number, click a result |
| Resize sidebar | Drag the divider between the Projects panel and the parts area |

### Markdown Import Format

The importer is flexible — columns are matched by name in any order. A minimal example:

```markdown
# My Project Name
Optional description text.

| Part Name | Part # | Vendor | Qty | Unit Price | Status | Notes | URL |
|-----------|--------|--------|-----|------------|--------|-------|-----|
| ESP32-S3 DevKit | ESP32-S3-DEVKITC-1 | Adafruit | 1 | 13.95 | Needed | Main MCU | https://... |
```

Use `## Section Name` headings between tables to create named groups in the parts view.
Column aliases recognised: `Item`, `Component`, `Material` → Part Name; `SKU`, `MPN` → Part #;
`Description / Specification` → Notes; `Qty` / `Quantity` / `Count` → Qty; etc.

## Data

Database lives at `~/.local/share/bom-tracker/bom.db` — plain SQLite3, back it up or inspect it with any SQLite browser.
Attached files are stored in it too, so it grows with them.

## License

MIT
