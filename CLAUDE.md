# CLAUDE.md: context for working on this repo

Collects payment vouchers from eGramSwaraj (Indian Panchayat accounting portal, run by NIC) whose Account Head
starts with chosen codes (default 2210 Health, 2211 Women & Child), for chosen villages, into Excel.
Users are **non-technical**: everything user-facing (README, page text, error messages) must be plain-language.

## Files

| File | Role |
|---|---|
| `engine.py` | All scraping/parsing/output logic. Stdlib + `openpyxl` only. Single source of truth |
| `app.py` | Local website: stdlib `ThreadingHTTPServer` on `127.0.0.1:8765` (next free port up to 8784). JSON API + serves `app.html` |
| `app.html` | The whole UI: one file, vanilla JS + CSS, no build step, no CDN |
| `egram_collector.ipynb` | Notebook UI. Step 3 does `import engine; engine.CFG.update(CFG); from engine import *`. Keep engine logic out of the notebook |
| `start_mac.command` / `start_windows.bat` | Launchers: check Python ≥ 3.8, `pip install openpyxl`, run `app.py` (Mac wraps it in `caffeinate -i`). The `.bat` must stay CRLF (`.gitattributes`) |
| `update_windows.bat` / `update_mac.command` | `git pull`, and on failure `git stash` + retry (users edit the notebook). Body is one block / `main()` so the script survives being replaced by its own pull. CRLF / exec bit as above |
| `places_template.xlsx` | Example input list (State, District, Block, Village) |
| `results/` | Git-ignored. Output `.xlsx`, `cache/` (saved pages), `uploads/` |

## How the site is navigated (no login, no captcha on this path)

Base `https://egramswaraj.gov.in/`. FY like `2024-2025`.
1. States: `FileRedirect.jsp?FD=SummaryReport{FY}&name=StateSummaryReport.html` (static pre-generated pages)
2. State → districts → blocks: links in the **first column** of each summary page (`first_col_links`)
   Some states (e.g. **Goa**) have no blocks: the district page is already a village page. `blocks_in_district`
   then returns one nameless block `("", path)`; the UI shows "No blocks in this district" and sends `block=""`
   (`/api/places` parses blank values on purpose). Output rows have an empty Block.
3. Block page: one row per village; last column link goes to `FinancialYear{FY}/…` (the month page) and its text
   holds `(RV-x)/(PV-y)/…`; **PV = payment voucher count**, used for estimates (`villages_in_block`)
4. Village month page ("Month wise Summary"): one row per month; col 3 = payments. Months with 0 are skipped
5. Month link → `voucherWiseReport.do?…` (voucher list, **dynamic, DB-backed**) → `paymentVoucherDetail.do?…voucherID=…`
6. Detail page: label/value cells; read "Scheme Name", "Voucher No", "Voucher Date", "Account Head",
   "Particulars", "Amount (in Rs.)". Keep if account head `startswith(codes)`

Pages that filter by account head directly (Ledger Book, Object Head Wise, Day Book…) are **captcha-protected.
Do not automate or bypass captchas.**

## Hard constraints (learned the hard way)

- **Be gentle.** Speed comes from `SPEEDS` presets in `engine.py`, chosen by `CFG["speed"]`:
  `gentle` (default, recommended: 1 page at a time, 1.0 s pause, ≈ 40 pages/min), `faster` (1, 0.3 s, ≈ 80),
  `fastest` (2, 0.3 s, ≈ 150). Every preset rests 60 s if a page takes > `SLOW` (5 s). One collection at a time in the app.
  Load history and safe-use guidance for users is in `PERFORMANCE.md` (keep it in step with `SPEEDS`).
  Once, after a burst of ~550 pages/min, the site's dynamic pages went blank site-wide for hours (probably
  unrelated maintenance, but we decided to play safe). **Don't add faster presets or change `gentle`** without the owner's explicit OK.
- **Geo-blocked:** only Indian IPs work (Colab / US servers get connection failures). Develop and test offline
  (below); live testing needs a machine in India and should be minimal.
- **The site returns blank templates when its backend is down:** voucher lists say "No Data Found", detail pages
  have labels but empty values. Validators (`month_page_ok`, `voucher_list_ok`, `voucher_detail_ok`) reject these:
  `get()` retries with backoff (30/60/…/150 s), **never caches an invalid page**, and re-validates cached pages.
  Exception: an empty **voucher detail** page is not retried (some really are empty): `get(..., retry_empty=False)`
  raises `EmptyPage`, `voucher_detail` returns None, and the link goes to the summary status ("OK, n empty voucher
  page(s) to check by hand: …") and the result's `empty` list. Village errors are statuses starting "ERROR".
  `collect()` stops the run after 2 consecutive village errors ("STOPPED: … not returning voucher data").
  Never let a blank page turn into a silent "0 vouchers".

## Engine essentials

- `CFG` (module dict): `financial_year`, `account_codes` (list), `work_dir`, `cache_dir`, `output_path`
  (None = new descriptive file), `voucher_dir` (None = no voucher copies). Callers set it before use.
- `get(path, valid)`: disk cache keyed by `md5(path)` → re-runs/resumes are fast and free. Checks `STOP` on every call.
- `resolve(targets)` → `(villages, problems)`. Names matched case/punctuation-insensitively (`norm`), with
  `difflib` "Did you mean" suggestions. Blank block/village = all.
- `collect(villages, out_rows, summary)` appends as it goes (the app reads `len(summary)` for progress).
  Raises `Stopped` when `STOP` is set; the caller still writes what's finished. A village is the unit of saving.
- `write_output(rows, summary, villages)`: new file via `new_file_name()` (never overwrites, adds " (2)"), or merges
  into `CFG["output_path"]`: rows for re-collected villages are replaced, other sheets kept, sheet columns must match
  `FIELDS` / `SUMMARY`. On `PermissionError` (open in Excel) or column mismatch it falls back to a new file.
- `save_vouchers(place, found)`: when `voucher_dir` is set, writes the site's own printable section
  (`div#voucherExportToPDF`, what its PDF button exports) of each match to `<voucher_dir>/<district - block - village>/<voucher no>.html`.
  Reads from the cache only; no extra requests. Match rows carry `page` (the detail path) for this.
- `say` (defaults to `print`; the app swaps in its log) and `PROGRESS` (current village + voucher counts) are hooks
  for UIs. `Problem` = user-facing error message.

## App API (all localhost-only; requests with another `Host` header get 403)

`GET /` page · `GET /api/check` site reachable? · `GET /api/places?state=&district=&block=` next-level names ·
`POST /api/preview` (`mode` place|excel, `excel_b64`) · `POST /api/start` (`output_mode` new|existing|named,
`output_name`, `save_vouchers`, `voucher_folder`) · `POST /api/pick_folder` (native folder dialog: osascript /
PowerShell) · `POST /api/stop` · `GET /api/status` (progress, log, result) · `GET /api/files` ·
`POST /api/upload_output` · `POST /api/open_folder` (`which: "vouchers"` for the copies) · `GET /download?f=` (basename only, `.xlsx` in `results/`
or the template).
Gotcha: `api()` in `app.html` treats any `error` key in a JSON reply as a failure, so use another key (e.g. `reason`)
for "successful call, negative answer".

## Testing without touching the website

There is no test suite. Test offline by running the app with the network blocked so only saved pages are used.
Needs a `results/cache` from an earlier real run. Copy the repo to a scratch folder first, so the real cache and results stay untouched:

```python
# offline_run.py <app folder>
import sys, os, urllib.request, hashlib, time
D = os.path.abspath(sys.argv[1]); sys.path.insert(0, D); os.chdir(D)
urllib.request.urlopen = lambda *a, **k: (_ for _ in ()).throw(OSError("offline"))
import engine, app
engine.SPEEDS = {k: (w, 0, ppm) for k, (w, _, ppm) in engine.SPEEDS.items()}   # no pauses offline
orig = engine.get
def get(path, valid=None):
    f = os.path.join(engine.CFG["cache_dir"], hashlib.md5(path.encode()).hexdigest() + ".html")
    if not os.path.exists(f): raise RuntimeError("page not saved")
    time.sleep(0.05)          # slow enough to test Stop / progress
    return orig(path, valid)
engine.get = get
app.check = lambda: {"ok": True}
app.open_folder = lambda *a: print("open_folder")
sys.argv.append("--no-browser"); app.main()
```

Known-good check: Maharashtra / Ahilyanagar / Akole / **Devthan**, FY 2024-2025 → 2 vouchers, ₹1,13,852 (code 2210).
For the notebook, exec its code cells in order with `urlopen` patched the same way (Step 2's site check will
print a PROBLEM line; that's expected).

## Conventions

- Keep it small: stdlib + openpyxl (pandas only in the notebook's Step 6). No frameworks, no new dependencies.
- Change behaviour in `engine.py`, not in the UIs. Update the README (sections for both options) when
  user-visible behaviour changes.
- Must work on Windows and Mac with Python 3.8+ (no `match`, no `|` types).
- Never commit `results/`, input Excel files or anything with personal data (`.gitignore` covers `*.xlsx` except the template).
