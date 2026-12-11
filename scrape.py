"""eGramSwaraj: pull payment vouchers with chosen account-head codes for the villages listed in an Excel sheet.

Usage:  python3 scrape.py [config.json]        (defaults to config.json next to this file)
Every setting lives in the config file; see config.json / README.md.
"""
import hashlib, html, json, os, re, sys, time, urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = "https://egramswaraj.gov.in/"
CFG = {}                                   # filled by load_config()


# ---------------- config ----------------

def load_config(path):
    try:
        cfg = json.load(open(path, encoding="utf-8"))
    except FileNotFoundError:
        stop(f"Can't find the settings file: {path}")
    except json.JSONDecodeError as e:
        stop(f"config.json has a typo on line {e.lineno} (check commas and \"quotes\"): {e.msg}")
    for k in ("financial_year", "state", "account_codes", "excel"):
        if k not in cfg:
            stop(f"config.json is missing the setting \"{k}\"")
    cfg.setdefault("workers", 4)
    cfg.setdefault("delay_seconds", 0)
    cfg.setdefault("districts", [])
    cfg.setdefault("district_renames", {})
    cfg.setdefault("block_renames", {})
    cfg.setdefault("cache_dir", "cache")
    cfg.setdefault("output", "health_vouchers_{state}_{financial_year}.xlsx")
    cfg["cache_dir"] = here(cfg["cache_dir"])
    cfg["excel"]["path"] = here(cfg["excel"]["path"])
    if not os.path.exists(cfg["excel"]["path"]):
        stop(f"Can't find the input Excel file: {cfg['excel']['path']}\n"
             "Put it in this folder and write its file name in config.json under excel -> path.")
    os.makedirs(cfg["cache_dir"], exist_ok=True)
    CFG.clear(); CFG.update(cfg)
    return cfg


def here(p):
    """Paths in config.json are relative to this folder, so the folder can be moved/shared as-is."""
    p = os.path.expanduser(p)
    return p if os.path.isabs(p) else os.path.join(HERE, p)


def stop(msg):
    print("\nPROBLEM: " + msg)
    sys.exit(1)


# ---------------- fetching ----------------

def get(path, must_contain=None):
    """Fetch with disk cache, optional delay and retry/backoff. Cached pages never re-hit the site.
    A page missing `must_contain` (error/maintenance page) is retried and never cached."""
    f = os.path.join(CFG["cache_dir"], hashlib.md5(path.encode()).hexdigest() + ".html")
    if os.path.exists(f):
        return open(f, encoding="utf-8").read()
    for attempt in range(5):
        try:
            time.sleep(CFG["delay_seconds"])
            req = urllib.request.Request(BASE + path, headers={"User-Agent": "Mozilla/5.0"})
            body = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
            if must_contain and must_contain not in body:
                raise ValueError("site returned an unexpected page")
            open(f, "w", encoding="utf-8").write(body)
            return body
        except Exception as e:
            wait = 30 * (attempt + 1)
            print(f"  ! {e} on {path[:80]} - waiting {wait}s and retrying", flush=True)
            time.sleep(wait)
    raise RuntimeError("giving up on " + path)


class Rows(HTMLParser):
    """Collects table rows as [(cell_text, [hrefs])]."""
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


def rows(path, must_contain=None):
    p = Rows(); p.feed(get(path, must_contain)); return p.rows


def norm(s):
    return re.sub(r"[^a-z]", "", (s or "").lower())


# ---------------- site navigation ----------------

def name_links(path):
    """{normalised name: href} for the first-column links on a summary page."""
    out = {}
    for r in rows(path):
        if r and r[0][1] and r[0][0]:
            out[norm(r[0][0])] = html.unescape(r[0][1][0])
    return out


def state_page(state, fy):
    states = name_links(f"FileRedirect.jsp?FD=SummaryReport{fy}&name=StateSummaryReport.html")
    if norm(state) not in states:
        names = sorted(r[0][0] for r in rows(f"FileRedirect.jsp?FD=SummaryReport{fy}&name=StateSummaryReport.html")
                       if r and r[0][1] and r[0][0] and "Excel" not in r[0][0])
        stop(f"State \"{state}\" not found for {fy}. Spell it exactly as one of:\n  " + ", ".join(names))
    return states[norm(state)]


def villages_of(block_path):
    """{normalised village name: (display name, month-page href)} from a block page."""
    out = {}
    for r in rows(block_path):
        if len(r) > 1 and not r[0][1] and r[-1][1] and "FinancialYear" in r[-1][1][0]:
            out[norm(r[0][0])] = (r[0][0], html.unescape(r[-1][1][0]))
    return out


def voucher_detail(path):
    cells = [c[0] for r in rows(path, "Account Head") for c in r]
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


def matching_vouchers(month_page):
    todo = []                                 # (month, voucher href)
    for r in rows(month_page, "Month wise Summary"):
        if len(r) >= 3 and r[0][1] and "voucherWiseReport" in r[0][1][0]:
            if r[2][0].strip() in ("", "0"):
                continue                      # no payments this month
            for vr in rows(html.unescape(r[0][1][0]), "Voucher"):
                for _, hrefs in vr:
                    todo += [(r[0][0], html.unescape(h)) for h in hrefs if "paymentVoucherDetail" in h]
    with ThreadPoolExecutor(CFG["workers"]) as ex:
        details = list(ex.map(lambda t: voucher_detail(t[1]), todo))
    codes = tuple(str(c) for c in CFG["account_codes"])
    found = []
    for (month, _), d in zip(todo, details):
        if d["account_head"].startswith(codes):
            d["month"] = month
            found.append(d)
    return found


# ---------------- Excel in / out ----------------

def excel_villages():
    """Villages from the input sheet; continuation rows (blank village cell) belong to the village above."""
    import openpyxl
    from openpyxl.utils import column_index_from_string as ci
    x = CFG["excel"]
    wb = openpyxl.load_workbook(os.path.expanduser(x["path"]), data_only=True)
    ws = wb[x["sheet"]] if x.get("sheet") else wb.worksheets[0]
    col = {k: ci(v) - 1 for k, v in x["columns"].items()}
    cell = lambda r, k: r[col[k]] if k in col and col[k] < len(r) else None
    out, cur = [], None
    for r in ws.iter_rows(min_row=x.get("header_row", 1) + 1, values_only=True):
        if cell(r, "village"):
            cur = {k: cell(r, k) for k in ("district", "block", "village", "rand_no")}
            cur["rows"] = []
            out.append(cur)
        if cur is not None and cell(r, "voucher_no"):
            cur["rows"].append({"voucher_no": cell(r, "voucher_no"), "amount": cell(r, "amount"),
                                "code": str(cell(r, "account_head") or "")[:4]})
    if CFG["districts"]:
        wanted = {norm(d) for d in CFG["districts"]}
        out = [v for v in out if norm(v["district"]) in wanted
               or norm(CFG["district_renames"].get(v["district"], "")) in wanted]
    return out


def key(voucher_no, amount):
    try:
        amt = str(int(float(str(amount).replace(",", ""))))
    except ValueError:
        amt = str(amount)
    return (str(voucher_no).strip(), amt)


def num(x):
    try:
        return float(x)
    except ValueError:
        return x


FIELDS = ["state", "district", "block", "village", "rand_no", "month", "scheme", "voucher_no",
          "voucher_date", "account_head", "particulars", "amount"]
TALLY = ["district", "block", "village", "rand_no", "status", "site_count", "excel_count",
         "only_in_excel", "only_on_site"]


def write_output(out_rows, tally):
    import openpyxl
    wb = openpyxl.Workbook()
    ws = wb.active; ws.title = "Vouchers"; ws.append(FIELDS)
    for r in out_rows:
        ws.append([num(r[f]) if f == "amount" and r.get(f) else r.get(f, "") for f in FIELDS])
    ts = wb.create_sheet("Tally vs Excel"); ts.append(TALLY)
    for t in tally:
        ts.append([t.get(f, "") for f in TALLY])
    out = CFG["output"].format(state=CFG["state"].replace(" ", "_"), financial_year=CFG["financial_year"])
    out = os.path.join(HERE, out) if not os.path.isabs(out) else out
    try:
        wb.save(out)
    except PermissionError:                  # file is open in Excel
        out = out.replace(".xlsx", time.strftime("_%Y%m%d_%H%M%S.xlsx"))
        wb.save(out)
        print("(The output file was open in Excel, so results were saved under a new name.)")
    return out


# ---------------- main ----------------

def main():
    load_config(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "config.json"))
    fy, state = CFG["financial_year"], CFG["state"]
    codes = tuple(str(c) for c in CFG["account_codes"])
    districts = name_links(state_page(state, fy))
    blocks_of, out_rows, tally = {}, [], []
    villages = excel_villages()
    print(f"{state} {fy}: {len(villages)} villages, codes {codes}, workers {CFG['workers']}", flush=True)
    try:
        run_villages(villages, districts, codes, blocks_of, out_rows, tally, state)
    except KeyboardInterrupt:
        print("\nStopped. Saving what was collected so far - run again to continue where it left off.")
    out = write_output(out_rows, tally)
    print("\nDone. Tally:", dict(Counter(t["status"].split(":")[0] for t in tally)),
          "| vouchers found:", sum(1 for r in out_rows if r.get("voucher_no")),
          f"| villages processed: {len(tally)}/{len(villages)}\nResults: {out}")


def run_villages(villages, districts, codes, blocks_of, out_rows, tally, state):
    for i, v in enumerate(villages, 1):
        site_d = CFG["district_renames"].get(v["district"], v["district"])
        site_b = CFG["block_renames"].get(v["block"], v["block"])
        base = {"state": state.upper(), "district": site_d, "block": v["block"],
                "village": v["village"], "rand_no": v["rand_no"]}
        try:
            dpath = districts.get(norm(site_d))
            if not dpath:
                raise LookupError(f"district '{site_d}' not on site (add it to district_renames)")
            if dpath not in blocks_of:
                blocks_of[dpath] = name_links(dpath)
            bpath = blocks_of[dpath].get(norm(site_b))
            if not bpath:
                raise LookupError(f"block '{site_b}' not on site (add it to block_renames)")
            vill = villages_of(bpath).get(norm(v["village"]))
            if not vill:
                raise LookupError(f"village '{v['village']}' not in block '{site_b}'")
            print(f"[{i}/{len(villages)}] {site_d} / {site_b} / {v['village']}", flush=True)
            found = matching_vouchers(vill[1])
        except LookupError as e:
            print("  NOT FOUND", e, flush=True)
            tally.append({**base, "status": f"NOT FOUND: {e}"}); out_rows.append(base); continue
        except Exception as e:                # one bad village must not kill a long run
            print("  ERROR", e, flush=True)
            tally.append({**base, "status": f"ERROR: {e}"}); out_rows.append(base); continue
        out_rows += [{**base, **d} for d in found] or [base]
        site = {key(d["voucher_no"], d["amount"]) for d in found}
        xl = {key(x["voucher_no"], x["amount"]) for x in v["rows"] if x["code"].startswith(codes)}
        tally.append({**base, "status": "MATCH" if site == xl else "DIFF",
                      "site_count": len(site), "excel_count": len(xl),
                      "only_in_excel": ", ".join(f"{a} (Rs {b})" for a, b in sorted(xl - site)),
                      "only_on_site": ", ".join(f"{a} (Rs {b})" for a, b in sorted(site - xl))})


if __name__ == "__main__":
    main()
