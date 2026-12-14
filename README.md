# eGramSwaraj health-voucher collector

For the places you choose (a state + district, optionally a block and village), this goes through every
**payment voucher** on [eGramSwaraj](https://egramswaraj.gov.in) for the financial year and collects the ones
whose **Account Head** starts with **2210** (Health & Family Welfare) or **2211** (Women & Child Development).
You get an Excel file with the Scheme, Voucher No, Date, Account Head, Particulars and Amount of each one.

Before collecting, it shows you **how many villages and vouchers** there are and **how long it will take**.

> **It must run on a computer in India.** The eGramSwaraj website refuses connections from other countries,
> which is why Google Colab does not work. Use a **home internet connection**; office networks or VPNs may not work.

## What's in this folder

| File | What it is |
|---|---|
| `start_windows.bat` | **Double-click this on Windows** to start |
| `start_mac.command` | **Double-click this on a Mac** to start |
| `egram_collector.ipynb` | The notebook with the 6 steps (opens in your browser) |
| `places_template.xlsx` | Example Excel for giving a list of places (optional) |
| `README.md` | These instructions |

After the first run, a `results` folder appears with your Excel results (and a `cache` folder of saved pages,
which lets a stopped run continue where it left off).

---

## Part 0: Download it from GitHub

1. Open the GitHub page you were given, e.g. **https://github.com/Charan-Bhavaraju/egram-scraper**
   (you need to be invited, since it's private: accept the email invite first).
2. Click the green **Code** button → **Download ZIP**.
3. Find the ZIP in your Downloads and unzip it:
   - **Windows:** right-click → **Extract All** → **Extract**.
   - **Mac:** double-click it.
4. Move the unzipped folder (`egram-scraper-main`) somewhere easy, like **Desktop** or **Documents**.

---

## Part 1: One-time setup (about 10 minutes)

### 1. Install Python

**Windows**
1. Go to https://www.python.org/downloads/ and click the yellow **Download Python** button.
2. Open the downloaded file.
3. On the first screen, **tick "Add python.exe to PATH"** at the bottom. This is important.
4. Click **Install Now** and wait until it says "Setup was successful". Close it.

**Mac**
1. Go to https://www.python.org/downloads/ and click the yellow **Download Python** button.
2. Open the downloaded file and click **Continue / Agree / Install** through the steps.

That's all the setup. The start file installs everything else (Jupyter, plus the libraries the notebook needs) by itself the first time.

---

## Part 2: Every time you want to collect data

### 1. Start it
- **Windows:** double-click **`start_windows.bat`**
  - If Windows shows "Windows protected your PC", click **More info → Run anyway**.
- **Mac:** double-click **`start_mac.command`**
  - The first time, macOS may say it can't be opened. Instead: **right-click** the file → **Open** → **Open**.

A black window opens. The **first time** it spends a few minutes downloading what it needs.
Then your web browser opens with the notebook.

> **Keep the black window open** the whole time. Closing it stops everything.

### 2. Run the steps
The notebook is a page with grey boxes (Steps 1 to 6). For each step:
**click inside the grey box, then press Shift + Enter** (or the **▶ Run** button at the top).

- While a step runs, it shows **[\*]** on its left. When done, a number like **[4]**.
- Messages appear under each box. Read them: they tell you what to do next.

| Step | What you do |
|---|---|
| **1** | Change the settings (below), then run it |
| **2** | Run it. It checks the internet, the website and your Excel file |
| **3** | Run it. Loads the program; don't change anything |
| **4** | Run it. Shows **how many villages and vouchers**, and **how long it will take**. Nothing is collected yet |
| **5** | Run it to start collecting. Keep the computer **on, awake and online** until it says **Done** |
| **6** | Run it to see a summary. The full results are in an Excel file |

### 3. Settings in Step 1
Change only the text **inside the "quotes"**.

**One place:** type the State and District. Block and Village are optional:
```
STATE    = "Maharashtra"
DISTRICT = "Ahilyanagar"
BLOCK    = "Akole"        <- leave as "" for every block in the district
VILLAGE  = ""             <- leave as "" for every village in the block
```

**A list of places:** open **`places_template.xlsx`**, replace the example rows with yours, and save it
(you can rename it). Columns, one place per row; Block / Village can be empty:

| State | District | Block | Village |
|---|---|---|---|
| Maharashtra | Ahilyanagar | Akole | Devthan |
| Maharashtra | Ahilyanagar | Rahata | |

Put it **in the same folder as the notebook** and write its name in Step 1:
```
EXCEL_FILE = "my villages.xlsx"
```

Spell places **the way the website does** (e.g. *Ahilyanagar*, not *Ahmednagar*).
If a name doesn't match, Step 4 tells you and suggests the right spelling.

**Where to save the results** (also in Step 1):
```
OUTPUT_FILE = ""                       <- a NEW file, named after what was collected
OUTPUT_FILE = "Ahilyanagar all.xlsx"   <- ADD to this file (it is created the first time)
```
- Leave it `""` and each run makes its own file in the **results** folder, with a name that says what's in it,
  e.g. `vouchers 2210-2211 FY2024-2025 - Ahilyanagar - Akole (147 villages).xlsx`.
- Type a file name to keep **everything in one file**: run one block today, another tomorrow, same name,
  and both end up together. Nothing to combine by hand.
  - If you collect a village again, its old rows are replaced, so nothing is counted twice.
  - It can be one of your own Excel files: your other sheets are left alone; the results go in
    "Vouchers" and "Villages checked" sheets.
  - A name alone means the **results** folder (or the notebook's folder, if the file is there).
    A full path like `C:\Users\me\Desktop\x.xlsx` also works.

### 4. Your results
The Excel file chosen by `OUTPUT_FILE` (Step 5 prints where it is). It has two sheets:
- **Vouchers** sheet: every matching voucher (Scheme, Voucher No, Date, Account Head, Particulars, Amount…)
- **Villages checked** sheet: every village checked, and how many vouchers matched

### 5. When you're finished
Close the browser tab and the black window.

---

## Good to know

- **How long:** Step 4 tells you. It is **slow on purpose**: one page at a time with a pause, so we never overload the government website.
  Roughly: one village ≈ 1–15 min, one block ≈ 2–8 hours, one whole district ≈ 2 days.
  For big jobs, give it a list of only the villages you need (the Excel option), and run it in parts, e.g. one block per day.
- **Stop computer sleeping during long runs.**
  - Mac: the start file does this for you.
  - Windows: **Settings → System → Power → Screen and sleep → "When plugged in, put my device to sleep after" → Never**.
    Keep the laptop plugged in.
- **To stop early:** click the **■ Stop** button at the top of the notebook. What's collected so far is saved.
- **If it stops** (power cut, internet drop, window closed): start again and run Steps 1–5.
  Pages it already fetched are saved, so it quickly catches up to where it was.

## If something goes wrong

| You see | What to do |
|---|---|
| "Python is not installed" | Install Python (Part 1). On Windows, re-install and **tick "Add python.exe to PATH"** |
| Black window closes immediately (Windows) | Python wasn't added to PATH; re-install it with that box ticked |
| "the eGramSwaraj website can't be reached" | Check the internet. Use a home connection, not office Wi-Fi or a VPN |
| "couldn't add to … because it is open in Excel" | The results were saved to a new file instead. To add them to your file: close Excel and run Steps 1-5 again (saved pages make it quick), then delete the extra new file |
| "couldn't add to … because its "Vouchers" sheet has different columns" | That file already has a sheet called "Vouchers" that isn't ours. The results were saved to a new file; rename that sheet or pick another file |
| "can't open … It must be a normal .xlsx Excel file" | `OUTPUT_FILE` must be a `.xlsx` file (not `.xls` or `.csv`) |
| "can't find the Excel file" | The Excel must be in the same folder as the notebook, and the name in Step 1 must match exactly (including `.xlsx`) |
| "… is not on the website. Did you mean …?" | Use the suggested spelling in Step 1 or your Excel |
| "run Steps 1, 2 and 3 first" | Run the steps in order from the top |
| "STOPPED: the eGramSwaraj website is not returning voucher data right now" | The site is down for maintenance or limiting traffic (this happens, often late at night). Nothing is lost: try again in a few hours and run Steps 1-5; it continues where it stopped |
| Many lines saying "waiting 30s and retrying" | The website is slow or busy. Let it continue; if it goes on for long, stop and try again later |
| The browser tab was closed by accident | The black window shows a link starting with `http://localhost:8888`; open it in the browser |
