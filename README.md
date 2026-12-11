# eGramSwaraj health-voucher collector

Reads the villages listed in your Excel sheet, opens every payment voucher for those villages on
eGramSwaraj, keeps the ones with the account codes you choose (e.g. 2210, 2211), and gives you an
Excel file with the results plus a check against what your sheet already has.

## One-time setup

1. Install **Python 3** from https://www.python.org/downloads/
   - **Windows:** on the first install screen, tick **"Add python.exe to PATH"**.
2. Put your input Excel file in this folder.

## Run it

- **Windows:** double-click `run_windows.bat`
- **Mac:** double-click `run_mac.command`. The first time, macOS may refuse: right-click it → **Open** → **Open**.

A window shows progress, e.g. `[12/547] Nashik / Igatpuri / Adsare`. When it says **Done**, the results are in
`health_vouchers_<state>_<year>.xlsx` in this folder.

**How long:** about 2–2.5 hours for ~550 villages. Keep the computer awake and online
(the Mac launcher keeps it awake by itself). Use a **home internet connection**, not an office network or VPN.

**Stopped half-way?** (closed the window, lost internet, computer slept) Just run it again: it continues where it
left off, because every page already fetched is saved in the `cache` folder. Pressing Ctrl+C saves what's done so far.

## The results file

- **Vouchers** sheet: one row per matching voucher (State, District, Block, Village, rand_no, Month, Scheme,
  Voucher No, Voucher Date, Account Head, Particulars, Amount). Villages with none get one empty row.
- **Tally vs Excel** sheet: one row per village.
  - `MATCH`: same vouchers and amounts as your sheet.
  - `DIFF`: the columns `only_in_excel` / `only_on_site` list exactly which vouchers differ.
  - `NOT FOUND`: the name in your sheet isn't on the site (usually a renamed district/block; see below).
  - `ERROR`: the site failed for that village; run again later to retry it.

## Changing what it collects: edit `config.json`

Open `config.json` with Notepad (Windows) or TextEdit (Mac). Only change the text **inside the quotes**;
keep every comma and bracket. If you break it, the program tells you which line has the typo.

| Setting | What to put | Example |
|---|---|---|
| `financial_year` | Year as the site writes it | `"2024-2025"` |
| `state` | State name as on the site | `"West Bengal"` |
| `account_codes` | Codes to keep | `["2210", "2211"]`, or add `"4210"` |
| `districts` | Only these districts; `[]` means all in the sheet | `["Nashik", "Pune"]` |
| `excel` → `path` | Input file name (in this folder) | `"my villages.xlsx"` |
| `excel` → `sheet` | Sheet (tab) name in that file | `"West Bengal"` |
| `excel` → `header_row` | Row number of the column titles | `1` |
| `excel` → `columns` | Column **letter** of each field in your sheet | `"village": "D"` |
| `district_renames` | Old name in your sheet → name on the site | `"Ahmednagar": "Ahilyanagar"` |
| `block_renames` | Same, for blocks | `"Old Block": "New Block"` |
| `workers` | Pages fetched at once. 4 is tested; use 1 if the site gives errors | `4` |
| `delay_seconds` | Pause before each page (slower = gentler) | `0` |

Example: to run West Bengal, set `"state": "West Bengal"` and `"sheet": "West Bengal"`.

## If something goes wrong

| Message | Fix |
|---|---|
| `Python is not installed` | Install it (setup step 1). On Windows, re-install with "Add to PATH" ticked. |
| `config.json has a typo on line N` | Look at that line and the one above for a missing comma or quote. |
| `Can't find the input Excel file` | Check the file is in this folder and its name in `config.json` matches exactly. |
| `State "..." not found` | Copy the spelling from the list it prints. |
| Many `waiting 30s and retrying` lines | The site is slow or blocking. Stop, wait a few hours, set `workers` to `1`, run again. |
| The results file was open in Excel | Nothing lost: results were saved under a new name with the date and time. |
