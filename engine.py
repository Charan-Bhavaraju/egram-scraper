"""eGramSwaraj voucher collector engine. Used by app.py (the local website) and the notebook.
Set CFG (financial_year, account_codes, work_dir, cache_dir, output_path) before calling anything."""
import difflib, hashlib, html, os, re, threading, time, urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser

BASE = "https://egramswaraj.gov.in/"
# Speed presets: (pages fetched at once, seconds to wait before every page, pages/minute for estimates).
# "gentle" is the default and the recommendation. Don't add faster presets: a burst of ~550 pages/min
# once coincided with the site going blank for hours.
SPEEDS = {"gentle": (1, 1.0, 40), "faster": (1, 0.3, 80), "fastest": (2, 0.3, 150)}
SLOW = 5                  # a page slower than this many seconds = site is struggling -> rest 60 s


def speed():
    name = CFG.get("speed") or "gentle"
    if name not in SPEEDS:
        raise Problem(f'Speed "{name}" is not one of: {", ".join(SPEEDS)}')
    return SPEEDS[name]


CFG = {}
STOP = threading.Event()   # set it to stop a running collection after the current page
say = print                # app.py replaces this to show progress in the browser
PROGRESS = {"village": "", "vouchers_done": 0, "vouchers_total": 0}   # current village, for progress bars


class Problem(Exception):
    pass


class Stopped(Exception):
    pass


class EmptyPage(ValueError):
    pass


# ---------- fetching (every page is saved, so re-runs never fetch it twice) ----------

def get(path, valid=None, retry_empty=True):
    """valid(body) -> False means the site sent an error/empty page: retry (or, with retry_empty=False,
    raise EmptyPage at once), and never save it.
    Saved pages are re-checked too, so a bad page saved by an older version is fetched again."""
    if STOP.is_set():
        raise Stopped()
    f = os.path.join(CFG["cache_dir"], hashlib.md5(path.encode()).hexdigest() + ".html")
    if os.path.exists(f):
        body = open(f, encoding="utf-8").read()
        if not valid or valid(body):
            return body
        os.remove(f)
    for attempt in range(5):
        if attempt and STOP.is_set():
            raise Stopped()
        try:
            time.sleep(speed()[1])
            req = urllib.request.Request(BASE + path, headers={"User-Agent": "Mozilla/5.0"})
            t0 = time.time()
            body = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
            if time.time() - t0 > SLOW:
                say("  website is slow - resting 60s to go easy on it")
                time.sleep(60)
            if valid and not valid(body):
                raise EmptyPage("website returned an empty page")
            open(f, "w", encoding="utf-8").write(body)
            return body
        except EmptyPage:
            if not retry_empty:
                raise
            wait = 30 * (attempt + 1)
            say(f"  ! website returned an empty page - waiting {wait}s and retrying")
            STOP.wait(wait)
        except Exception as e:
            wait = 30 * (attempt + 1)
            say(f"  ! {e} - waiting {wait}s and retrying")
            STOP.wait(wait)
    raise RuntimeError("website kept failing for " + path)


class Rows(HTMLParser):
    """Table rows as [(cell_text, [hrefs])]."""
    def __init__(s):
        super().__init__(); s.rows = []; s.row = None; s.cell = None
    def handle_starttag(s, t, a):
        if t == "tr": s.row = []
        elif t in ("td", "th") and s.row is not None: s.cell = ["", []]
        elif t == "a" and s.cell is not None: s.cell[1].append(dict(a).get("href") or "")
        elif t == "br" and s.cell is not None: s.cell[0] += "\n"
    def handle_endtag(s, t):
        if t in ("td", "th") and s.cell is not None:
            s.row.append((s.cell[0].strip(), s.cell[1])); s.cell = None
        elif t == "tr" and s.row is not None:
            if s.row: s.rows.append(s.row)
            s.row = None
    def handle_data(s, d):
        if s.cell is not None: s.cell[0] += d


def parse(body):
    p = Rows(); p.feed(body); return p.rows


def rows(path, valid=None):
    return parse(get(path, valid))


def month_page_ok(body):
    return "Month wise Summary" in body


def voucher_list_ok(body):
    # only opened for months that HAVE payments, so "No Data Found" means the site failed
    return "Voucher Wise Summary" in body and "No Data Found" not in body


def voucher_detail_ok(body):
    cells = [c[0] for r in parse(body) for c in r]
    return any(c == "Voucher No" and i + 1 < len(cells) and cells[i + 1].strip()
               for i, c in enumerate(cells))


def norm(s):
    return re.sub(r"[^a-z]", "", str(s or "").lower())


# ---------- website hierarchy: state > district > block > village ----------

def first_col_links(path):
    """[(name, href)] for the place-name links in the first column of a summary page."""
    return [(r[0][0], html.unescape(r[0][1][0])) for r in rows(path)
            if r and r[0][1] and r[0][0] not in ("", "Export To Excel", "Back")]


def villages_in_block(path):
    """[(village, month-page href, payment voucher count)] from a block page."""
    out = []
    for r in rows(path):
        if len(r) > 1 and not r[0][1] and r[-1][1] and "FinancialYear" in r[-1][1][0]:
            pv = re.search(r"PV-(\d+)", r[-1][0])
            out.append((r[0][0], html.unescape(r[-1][1][0]), int(pv.group(1)) if pv else 0))
    return out


def blocks_in_district(path):
    """[(block, path)]. Some states (e.g. Goa) have no blocks: the district page lists villages directly,
    so it becomes one nameless block."""
    return [("", path)] if villages_in_block(path) else first_col_links(path)


def place_name(v, keys=("district", "block", "village"), sep=" - "):
    return sep.join(v[k] for k in keys if v[k])


def pick(name, options, what, where):
    """Match a typed name to the website's list (ignoring case/spaces/punctuation), else suggest."""
    by = {norm(o[0]): o for o in options}
    if norm(name) in by:
        return by[norm(name)]
    close = difflib.get_close_matches(str(name), [o[0] for o in options], n=3, cutoff=0.6)
    hint = f" Did you mean: {', '.join(close)}?" if close else ""
    raise Problem(f'{what} "{name}" is not on the website{where}.{hint}')


_cache = {}
def cached(fn, path):
    if (fn, path) not in _cache:
        _cache[(fn, path)] = fn(path)
    return _cache[(fn, path)]


def resolve(targets):
    """targets: [{state, district, block, village}] (block/village may be blank = all).
    Returns (villages, problems); villages are unique dicts with the month-page link and voucher count."""
    fy = CFG["financial_year"]
    states = cached(first_col_links, f"FileRedirect.jsp?FD=SummaryReport{fy}&name=StateSummaryReport.html")
    found, problems = {}, []
    for t in targets:
        label = " / ".join(x for x in (t["state"], t["district"], t["block"], t["village"]) if x)
        try:
            if not t["state"] or not t["district"]:
                raise Problem("State and District are both needed")
            s_name, s_path = pick(t["state"], states, "State", "")
            d_name, d_path = pick(t["district"], cached(first_col_links, s_path), "District", f" in {s_name}")
            blocks = cached(blocks_in_district, d_path)
            if t["block"] and blocks[0][0] == "":
                if not t["village"]:
                    raise Problem(f"{d_name} has no blocks on the website. Leave Block empty")
                # a village was given, so the block name isn't needed
            elif t["block"]:
                blocks = [pick(t["block"], blocks, "Block", f" in {d_name}")]
            for b_name, b_path in blocks:
                vills = cached(villages_in_block, b_path)
                if t["village"]:
                    vills = [pick(t["village"], vills, "Village", f" in block {b_name}")]
                for v_name, v_path, pv in vills:
                    found[v_path] = {"state": s_name, "district": d_name, "block": b_name,
                                     "village": v_name, "path": v_path, "payment_vouchers": pv}
        except Problem as e:
            problems.append(f"{label}: {e}")
    return list(found.values()), problems


def estimate_minutes(villages):
    pages = sum(v["payment_vouchers"] + 13 for v in villages)   # vouchers + ~13 summary pages per village
    return pages / speed()[2]


def show_preview(villages, problems):
    if problems:
        say("COULD NOT FIND (fix these in Step 1 / your Excel, or carry on without them):")
        for p in problems:
            say("  - " + p)
        say()
    if not villages:
        say("Nothing to collect."); return
    groups = defaultdict(list)
    for v in villages:
        groups[(v["state"], v["district"], v["block"])].append(v)
    say(f"{'State':16} {'District':22} {'Block':22} {'Villages':>8} {'Payment vouchers':>17} {'~Time':>8}")
    for (s, d, b), vs in sorted(groups.items()):
        say(f"{s[:16]:16} {d[:22]:22} {b[:22]:22} {len(vs):8} {sum(v['payment_vouchers'] for v in vs):17,} "
              f"{fmt(estimate_minutes(vs)):>8}")
    total = sum(v["payment_vouchers"] for v in villages)
    say(f"\nTOTAL: {len(villages):,} village{'s' if len(villages) != 1 else ''}, {total:,} payment vouchers to check -> about "
          f"{fmt(estimate_minutes(villages))} (already-fetched pages are skipped, so re-runs are faster)")


def fmt(minutes):
    if minutes < 1:
        return "<1 min"
    return f"{minutes:.0f} min" if minutes < 90 else f"{minutes / 60:.1f} hrs"


# ---------- vouchers ----------

def voucher_detail(path):
    """None if the voucher page is empty (some really are, so no retry: it is listed to check by hand)."""
    try:
        cells = [c[0] for r in parse(get(path, voucher_detail_ok, retry_empty=False)) for c in r]
    except EmptyPage:
        return None
    def after(label):
        for i, c in enumerate(cells):
            if c == label and i + 1 < len(cells):
                return cells[i + 1]
        return ""
    head = after("Account Head").replace("Expenditure Heads", "")
    head = "\n".join(re.sub(r"\s+", " ", l).strip() for l in head.splitlines() if l.strip())
    return {"scheme": after("Scheme Name"), "voucher_no": after("Voucher No"),
            "voucher_date": after("Voucher Date"), "account_head": head,
            "particulars": after("Particulars"), "amount": after("Amount (in Rs.)").replace(",", "")}


def village_vouchers(month_page):
    """(payment vouchers checked, matching vouchers, links of empty voucher pages) for one village."""
    todo = []
    for r in rows(month_page, month_page_ok):
        if len(r) >= 3 and r[0][1] and "voucherWiseReport" in r[0][1][0]:
            if r[2][0].strip() in ("", "0"):
                continue                      # no payments this month
            for vr in rows(html.unescape(r[0][1][0]), voucher_list_ok):
                for _, hrefs in vr:
                    todo += [(r[0][0], html.unescape(h)) for h in hrefs if "paymentVoucherDetail" in h]
    PROGRESS.update(vouchers_done=0, vouchers_total=len(todo))
    def one(t):
        d = voucher_detail(t[1]); PROGRESS["vouchers_done"] += 1; return d
    with ThreadPoolExecutor(speed()[0]) as ex:
        details = list(ex.map(one, todo))
    codes = tuple(CFG["account_codes"])
    found = [{**d, "month": m, "page": p} for (m, p), d in zip(todo, details) if d and d["account_head"].startswith(codes)]
    return len(todo), found, [BASE + p for (_, p), d in zip(todo, details) if d is None]


def collect(villages, out_rows, summary):
    errors_in_a_row = 0
    for i, v in enumerate(villages, 1):
        if STOP.is_set():
            raise Stopped()
        place = {k: v[k] for k in ("state", "district", "block", "village")}
        say(f"[{i}/{len(villages)}] {place_name(v, sep=' / ')}")
        PROGRESS.update(village=place_name(v, sep=" / "), vouchers_done=0, vouchers_total=0)
        try:
            checked, found, empty = village_vouchers(v["path"])
        except Stopped:
            raise
        except Exception as e:                # one bad village must not stop a long run
            say("  ERROR", e)
            summary.append({**place, "status": f"ERROR (run again later to retry): {e}"})
            errors_in_a_row += 1
            if errors_in_a_row >= 2:
                say("\nSTOPPED: the eGramSwaraj website is not returning voucher data right now")
                say("(it may be down for maintenance, or limiting traffic). Your progress is saved.")
                say("Try again in a few hours with the same places: it continues from here.")
                return
            continue
        errors_in_a_row = 0
        if CFG.get("voucher_dir") and found:
            say(f"  saved {save_vouchers(place, found)} voucher copies")
        out_rows += [{**place, **d} for d in found]
        for url in empty:
            say("  ! empty voucher page, check it by hand:", url)
        status = f"OK, {len(empty)} empty voucher page(s) to check by hand: " + " ".join(empty) if empty else "OK"
        summary.append({**place, "vouchers_checked": checked, "matching_vouchers": len(found), "status": status,
                        "empty": empty})


VOUCHER_PAGE = """<!DOCTYPE html><html><head><meta charset="utf-8"><title>{title}</title>
<style>body{{font-family:Arial,sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}
td,th{{border:1px solid #999;padding:4px 8px;vertical-align:top}} ul{{list-style:none;padding:0}}</style></head><body>{body}</body></html>"""


def save_vouchers(place, found):
    """Save each matching voucher as a page you can open or print (the same section the site exports to PDF).
    Files go in <voucher_dir>/<district - block - village>/<voucher no>.html; uses the saved page, no new fetch."""
    safe = lambda t: re.sub(r'[\\/:*?"<>|]+', "-", t).strip(" .-") or "voucher"
    folder = os.path.join(CFG["voucher_dir"], safe(place_name(place)))
    os.makedirs(folder, exist_ok=True)
    for d in found:
        page = get(d["page"], voucher_detail_ok)
        i = page.find('id="voucherExportToPDF"')
        start = page.rfind("<div", 0, i) if i >= 0 else 0      # layout changed: keep the whole page
        depth, end = 0, len(page)
        for m in re.finditer(r"<div\b|</div>", page[start:]):
            depth += -1 if m.group() == "</div>" else 1
            if depth == 0:
                end = start + m.end(); break
        name = safe(d["voucher_no"] or d["voucher_date"])
        with open(os.path.join(folder, name + ".html"), "w", encoding="utf-8") as f:
            f.write(VOUCHER_PAGE.format(title=html.escape(name), body=page[start:end]))
    return len(found)


FIELDS = ["state", "district", "block", "village", "month", "scheme", "voucher_no", "voucher_date",
          "account_head", "particulars", "amount"]
SUMMARY = ["state", "district", "block", "village", "vouchers_checked", "matching_vouchers", "status"]


def new_file_name(villages):
    """A new, descriptive file name in the results folder, e.g.
    'vouchers 2210-2211 FY2024-2025 - Ahilyanagar - Akole (147 villages).xlsx'."""
    one = lambda k: len({v[k] for v in villages}) == 1
    n = len(villages)
    if n == 1:
        where = place_name(villages[0])
    elif one("block") and villages[0]["block"]:
        where = f"{villages[0]['district']} - {villages[0]['block']} ({n} villages)"
    elif one("district"):
        where = f"{villages[0]['district']} ({n} villages)"
    else:
        where = f"{len({v['district'] for v in villages})} districts ({n} villages)"
    base = f"vouchers {'-'.join(CFG['account_codes'])} FY{CFG['financial_year']} - {where}"
    base = re.sub(r'[\\/:*?"<>|]', "_", base)
    out, k = os.path.join(CFG["work_dir"], base + ".xlsx"), 2
    while os.path.exists(out):
        out, k = os.path.join(CFG["work_dir"], f"{base} ({k}).xlsx"), k + 1
    return out


def write_output(out_rows, summary, villages):
    """Save to the chosen file (adding to it if it exists) or to a new descriptive file.
    In an existing file, a village collected again replaces its old rows; other sheets are left alone."""
    import openpyxl
    def num(x):
        try: return float(x)
        except ValueError: return x
    place = lambda r: tuple(str(r.get(k) or "") for k in ("state", "district", "block", "village"))
    redone = {place(s) for s in summary}
    out = CFG.get("output_path") or new_file_name(villages)
    try:
        if os.path.exists(out):
            wb = openpyxl.load_workbook(out)
        else:
            wb = openpyxl.Workbook(); wb.remove(wb.active)
        for name, cols, new in (("Vouchers", FIELDS, out_rows), ("Villages checked", SUMMARY, summary)):
            old, pos = [], len(wb.sheetnames)
            if name in wb.sheetnames:
                rows = list(wb[name].iter_rows(values_only=True))
                head = [str(h or "").strip() for h in (rows[0] if rows else [])]
                if rows and head[:len(cols)] != cols:
                    raise Problem(f'its "{name}" sheet has different columns')
                old = [dict(zip(cols, r)) for r in rows[1:] if any(r)]
                pos = wb.sheetnames.index(name); wb.remove(wb[name])
            ws = wb.create_sheet(name, pos); ws.append(cols)
            for r in [r for r in old if place(r) not in redone] + new:
                ws.append([num(r[f]) if f == "amount" and r.get(f) else ("" if r.get(f) is None else r.get(f))
                           for f in cols])
        wb.save(out)
    except (PermissionError, Problem) as e:   # file open in Excel, or not one of our files
        why = "it is open in Excel" if isinstance(e, PermissionError) else str(e)
        say(f"NOTE: couldn't add to {os.path.basename(out)} because {why}.")
        CFG["output_path"] = None
        out = write_output(out_rows, summary, villages)
        say("      Saved to a new file instead.")
    return out


def read_targets_excel(path):
    """Rows with State / District / Block / Village from the first sheet that has such a header row.
    Headers like 'Zilla Panchayat' / 'Gram Panchayat' work too; other columns are ignored, and so are
    code/ID columns (e.g. 'State Code', 'LGD Code'), so names are read, not numbers."""
    import openpyxl
    keys = {"state": ("state",), "district": ("zilla", "district"), "block": ("block",),
            "village": ("gram", "village")}
    skip = re.compile(r"\b(code|lgd|id|no)\b")
    for ws in openpyxl.load_workbook(path, data_only=True).worksheets:
        data = list(ws.iter_rows(values_only=True))
        for h, header in enumerate(data):
            cols = {}
            for i, cell in enumerate(header):
                text = str(cell or "").lower()
                if skip.search(text):
                    continue
                for k, words in keys.items():
                    if k not in cols and any(w in text for w in words):
                        cols[k] = i
            if "state" in cols and "district" in cols:
                val = lambda r, k: (str(r[cols[k]]).strip()
                                    if k in cols and cols[k] < len(r) and r[cols[k]] is not None else "")
                targets = [{k: val(r, k) for k in keys} for r in data[h + 1:]]
                return [t for t in targets if any(t.values())]       # skip blank rows
    raise Problem("Couldn't find the header row. The Excel needs columns named "
                  "State, District (or Zilla Panchayat), Block, Village (or Gram Panchayat).")
