#!/usr/bin/env python3
"""purchases_import.py - pull AliExpress orders from Gmail into the BOM Tracker database.

Version: 1.0.0

What it does, in plain English:
  1. Logs in to Gmail over IMAP (read-only: it never marks mail read, moves or deletes anything).
  2. Finds AliExpress "order confirmed" emails (sender transaction@notice.aliexpress.com).
  3. Reads each one and pulls out the order number, date, every item's name, option
     (the colour/size/model you picked), quantity, and the order total.
  4. Saves them in the `purchases` table of bom.db. Running it again never makes
     duplicates: each item gets a fixed id built from the order number and its place in the email.

The Gmail login comes from two small files on this machine (never from the command line):
  ~/.config/bom-tracker/gmail-imap.user   the Gmail address (defaults to mdeiter@gmail.com)
  ~/.config/bom-tracker/gmail-imap.pass   a Gmail app password (only readable by you, mode 600)

Usage:
  purchases_import.py                 # normal run: only mail from the last 14 days (nightly timer)
  purchases_import.py --all           # read every AliExpress order email (first import)
  purchases_import.py --eml DIR       # test mode: read saved .eml files instead of Gmail
  purchases_import.py --dry-run ...   # show what would be saved, save nothing
  add --db PATH to use another database (default ~/.local/share/bom-tracker/bom.db)

Item names come from the seller's listing text. They are stored as plain data and never run.
"""
import argparse, datetime, email, email.policy, email.utils, html, imaplib, os, re, sqlite3, sys, time
from html.parser import HTMLParser

VERSION = "1.2.0"
DEF_DB = os.path.expanduser("~/.local/share/bom-tracker/bom.db")
CFG = os.path.expanduser("~/.config/bom-tracker")
SENDER = "transaction@notice.aliexpress.com"
NOW = "CAST((julianday('now')-2440587.5)*86400000 AS INTEGER)"

# The purchases table. Kept identical to the one the C++ app and bom_web.py create.
SCHEMA = """create table if not exists purchases(
    id          integer primary key autoincrement,
    source      text    not null default 'AliExpress',
    order_no    text    not null default '',
    order_date  text    not null default '',     -- YYYY-MM-DD (the day the email arrived)
    item_name   text    not null default '',
    variant     text    not null default '',     -- the option picked: colour, size, model...
    quantity    integer not null default 1,
    order_total real    not null default 0,      -- total for the WHOLE order, not this one item
    currency    text    not null default 'USD',
    item_count  integer not null default 1,      -- how many different items share that order total
    status      text    not null default '',
    uuid        text, updated_at integer not null default 0)"""


def ensure_table(c):
    """Create the purchases table (and its sync bookkeeping) if this database doesn't have it yet."""
    c.execute(SCHEMA)
    c.execute("create unique index if not exists purchases_uuid on purchases(uuid)")
    # Same change-tracking triggers the other tables use, so bom_web.py can sync purchases too.
    c.executescript(f"""
    create trigger if not exists purchases_ai after insert on purchases when new.uuid is null begin
      update purchases set uuid=lower(hex(randomblob(16))), updated_at={NOW} where id=new.id; end;
    create trigger if not exists purchases_au after update on purchases when new.updated_at=old.updated_at begin
      update purchases set updated_at={NOW} where id=new.id; end;
    create trigger if not exists purchases_ad after delete on purchases when old.uuid is not null begin
      insert or replace into tombstones values(old.uuid,'purchase',{NOW}); end;""")
    c.commit()


# ─── Reading the email's HTML ────────────────────────────────────────────────
class RowParser(HTMLParser):
    """Turns the email's HTML into table rows (a list of cell texts per row).

    AliExpress emails are tables inside tables. We only keep the innermost rows, because
    those are the ones that hold one thing each (an item name, an "option | x2" line, a total).
    We also remember every picture's alt text and every link's title, because the full item
    name sometimes hides there when the visible one is cut short with "...".
    """
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows = []          # finished innermost rows: [[cell, cell], ...]
        self.row_stack = []     # rows being built: {"cells": [...], "nested": bool}
        self.cell_stack = []    # text of the <td> cells we're inside
        self.alts = []          # alt / title texts seen anywhere
        self.skip = 0           # inside <style> or <script>: ignore the text

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("style", "script"): self.skip += 1
        elif tag == "tr":
            if self.row_stack: self.row_stack[-1]["nested"] = True
            self.row_stack.append({"cells": [], "nested": False})
        elif tag in ("td", "th"): self.cell_stack.append([])
        elif tag == "br" and self.cell_stack: self.cell_stack[-1].append(" ")
        for k in ("alt", "title"):
            v = (a.get(k) or "").strip()
            if len(v) > 8: self.alts.append(" ".join(v.split()))

    def handle_endtag(self, tag):
        if tag in ("style", "script"): self.skip = max(0, self.skip - 1)
        elif tag in ("td", "th") and self.cell_stack:
            text = " ".join("".join(self.cell_stack.pop()).split())
            if text and self.row_stack: self.row_stack[-1]["cells"].append(text)
        elif tag == "tr" and self.row_stack:
            r = self.row_stack.pop()
            if not r["nested"] and r["cells"]: self.rows.append(r["cells"])

    def handle_data(self, data):
        if not self.skip and self.cell_stack: self.cell_stack[-1].append(data)


QTY = re.compile(r"^[x×]\s*(\d+)$", re.I)
MONEY = re.compile(r"(US\s*\$|\$|€|£|C\$|A\$)\s*([\d,]+(?:\.\d+)?)")
CUR = {"$": "USD", "US $": "USD", "US$": "USD", "€": "EUR", "£": "GBP", "C$": "CAD", "A$": "AUD"}


# Orders with several items only show a row of product pictures, no names. Each real picture is a
# table cell with background="https://..." and this class; unused slots hold template text instead.
PICTURE = re.compile(r'background="https://[^"]+"\s+class="EDM-ORDER-LOGISTICS-product-image')
LAST_PICTURES = 0      # how many item pictures the last email had (set by parse_html)


def parse_html(body):
    """Pull the items and the order total out of one confirmation email's HTML."""
    global LAST_PICTURES
    LAST_PICTURES = len(PICTURE.findall(body))
    p = RowParser(); p.feed(body); p.close()
    rows, items, total, cur = p.rows, [], 0.0, "USD"
    for i, cells in enumerate(rows):
        # An item looks like:  [name]  then  [option, "x2"]  (or just ["x2"] when there's no option)
        m = QTY.match(cells[-1])
        if m and i > 0:
            name = rows[i - 1][0]
            if QTY.match(name) or name.lower().startswith(("order total", "hi ", "thank")): continue
            variant = " ".join(cells[:-1]).strip()
            # Some AliExpress emails leave their template text in place of the option
            # (e.g. "$item.skuNew"). That isn't a real option, so store it as blank.
            if variant.startswith("$"): variant = ""
            items.append({"name": full_name(name, p.alts), "variant": variant, "qty": int(m.group(1))})
        # The order total row:  ["Order total", "$20.35"]
        if cells[0].lower().startswith("order total"):
            mm = MONEY.search(" ".join(cells[1:]))
            if mm:
                total = float(mm.group(2).replace(",", ""))
                cur = CUR.get(re.sub(r"\s+", " ", mm.group(1)).strip(), "USD")
    return items, total, cur


def full_name(name, alts):
    """If the visible name was cut short ("Gas Sensor Module..."), use a longer alt/title text
    that starts the same way, when the email has one."""
    if not name.endswith(("...", "…")): return name
    stem = name.rstrip(".…").strip().lower()
    longer = [a for a in alts if a.lower().startswith(stem) and len(a) > len(stem) + 3]
    return max(longer, key=len) if longer else name


def parse_message(raw):
    """One raw email -> (order number, date YYYY-MM-DD, items, total, currency), or None to skip."""
    msg = email.message_from_bytes(raw, policy=email.policy.default)
    subj = str(msg.get("Subject", ""))
    m = re.search(r"Order\s+(\d{8,})", subj)
    if not m or "confirmed" not in subj.lower(): return None
    try:   day = email.utils.parsedate_to_datetime(msg["Date"]).astimezone().date().isoformat()
    except Exception: day = ""
    part = msg.get_body(preferencelist=("html", "plain"))
    body = part.get_content() if part else ""
    if part is not None and part.get_content_type() == "text/plain":
        body = "<table>" + "".join("<tr><td>" + html.escape(l) + "</td></tr>" for l in body.splitlines()) + "</table>"
    items, total, cur = parse_html(body)
    return m.group(1), day, items, total, cur


# ─── Getting the emails ─────────────────────────────────────────────────────
def from_eml_dir(d):
    for fn in sorted(os.listdir(d)):
        if fn.endswith(".eml"):
            with open(os.path.join(d, fn), "rb") as f: yield f.read()


def from_gmail(all_mail, days):
    user_f, pass_f = os.path.join(CFG, "gmail-imap.user"), os.path.join(CFG, "gmail-imap.pass")
    user = open(user_f).read().strip() if os.path.exists(user_f) else "mdeiter@gmail.com"
    if not os.path.exists(pass_f):
        sys.exit(f"No Gmail app password saved yet ({pass_f}).")
    if os.stat(pass_f).st_mode & 0o077:
        os.chmod(pass_f, 0o600)                      # keep the password file private
    pw = open(pass_f).read().strip().replace(" ", "")  # Google shows it in groups of 4; spaces don't matter
    M = imaplib.IMAP4_SSL("imap.gmail.com")
    M.login(user, pw)
    del pw
    # "All Mail" covers the inbox and archived mail. readonly=True means nothing gets marked read.
    typ, _ = M.select('"[Gmail]/All Mail"', readonly=True)
    if typ != "OK": M.select("INBOX", readonly=True)
    query = f'from:{SENDER} subject:"order confirmed"'
    if not all_mail: query += f" newer_than:{days}d"
    typ, data = M.search(None, "X-GM-RAW", '"' + query.replace('"', '\\"') + '"')
    ids = data[0].split() if typ == "OK" and data and data[0] else []
    for i in ids:
        typ, d = M.fetch(i, "(BODY.PEEK[])")       # PEEK: reading doesn't mark it read
        if typ == "OK" and d and isinstance(d[0], tuple): yield d[0][1]
    M.logout()


# ─── Saving ──────────────────────────────────────────────────────────────────
def save(c, order, day, items, total, cur, dry):
    """Insert each item once. The uuid 'ae-<order>-<n>' makes re-runs harmless."""
    new = 0
    for n, it in enumerate(items, 1):
        u = f"ae-{order}-{n}"
        if c.execute("select 1 from tombstones where uuid=?", (u,)).fetchone():
            continue                      # you deleted this one on purpose; don't bring it back
        if dry:
            print(f"  {day}  {order}  x{it['qty']}  {it['name'][:70]}  [{it['variant']}]  total {total:.2f} {cur}")
            continue
        cur_ = c.execute("insert or ignore into purchases(source,order_no,order_date,item_name,variant,quantity,"
                         "order_total,currency,item_count,status,uuid,updated_at) values(?,?,?,?,?,?,?,?,?,?,?,"
                         + NOW + ")", ("AliExpress", order, day, it["name"], it["variant"], it["qty"],
                                       total, cur, len(items), "confirmed", u))
        new += cur_.rowcount
    return new


def main():
    ap = argparse.ArgumentParser(description="Import AliExpress orders into BOM Tracker v" + VERSION)
    ap.add_argument("--db", default=DEF_DB)
    ap.add_argument("--all", action="store_true", help="read every order email, not just recent ones")
    ap.add_argument("--days", type=int, default=14, help="how far back a normal run looks (default 14)")
    ap.add_argument("--eml", help="read .eml files from this folder instead of Gmail (testing)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    c = sqlite3.connect(a.db, timeout=10)
    c.execute("create table if not exists tombstones(uuid text primary key, kind text not null, deleted_at integer not null)")
    if not a.dry_run: ensure_table(c)

    src = from_eml_dir(a.eml) if a.eml else from_gmail(a.all, a.days)
    emails = orders = added = noitems = 0
    for raw in src:
        emails += 1
        r = parse_message(raw)
        if not r: continue
        order, day, items, total, cur = r
        if not items:
            # Orders with several items only show little pictures in the email, no names.
            # Save one line per picture so the order still shows up (by order number, date
            # and total); double-click it in the app to see the items on AliExpress.
            noitems += 1
            k = max(1, LAST_PICTURES)
            items = [{"name": f"Unnamed item {n} of {k} (see order)", "variant": "", "qty": 1}
                     for n in range(1, k + 1)]
        orders += 1
        added += save(c, order, day, items, total, cur, a.dry_run)
    if not a.dry_run: c.commit()
    print(f"{time.strftime('%Y-%m-%d %H:%M')} purchases_import {VERSION}: {emails} emails, {orders} orders read, "
          f"{added} new items saved" + (f", {noitems} orders without item names" if noitems else ""))


if __name__ == "__main__":
    main()
