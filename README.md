# eGramSwaraj health-voucher collector

For the places you choose (a state + district, optionally a block and village), this goes through every
**payment voucher** on [eGramSwaraj](https://egramswaraj.gov.in) for the financial year and collects the ones
whose **Account Head** starts with **2210** (Health & Family Welfare) or **2211** (Women & Child Development).
You get an Excel file with the Scheme, Voucher No, Date, Account Head, Particulars and Amount of each one.

It's a simple page in your web browser. Before collecting, it shows you **how many villages and vouchers** there are and **how long it will take**.

> **It must run on a computer in India.** The eGramSwaraj website refuses connections from other countries,
> which is why Google Colab does not work. Use a **home internet connection**; office networks or VPNs may not work.

## What's in this folder

| File | What it is |
|---|---|
| `start_windows.bat` | **Double-click this on Windows** to start |
| `start_mac.command` | **Double-click this on a Mac** to start |
| `places_template.xlsx` | Example Excel for giving a list of places (optional) |
| `app.py`, `app.html`, `engine.py` | The program itself (don't change) |
| `egram_collector.ipynb` | The same thing as a Jupyter notebook, for advanced users (optional) |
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

That's all the setup. The start file installs the one extra library it needs by itself the first time.

---

## Part 2: Every time you want to collect data

### 1. Start it
- **Windows:** double-click **`start_windows.bat`**
  - If Windows shows "Windows protected your PC", click **More info → Run anyway**.
- **Mac:** double-click **`start_mac.command`**
  - The first time, macOS may say it can't be opened. Instead: **right-click** the file → **Open** → **Open**.

A black window opens. The **first time** it spends a minute getting ready.
Then your web browser opens the collector page at **http://localhost:8765**.

> **Keep the black window open** the whole time. Closing it stops everything.
> The page runs only on your own computer: nobody else can open it, and nothing is uploaded anywhere.

### 2. Choose what to collect
**One place:** pick the **State**, **District**, then optionally a **Block** and **Village**
from the drop-down lists. Leave Block as *All blocks* or Village as *All villages* to include all of them.

**A list of places:** choose **Upload an Excel list of places**. Make the list by opening
**`places_template.xlsx`** (there's also a *Download a template* link on the page), replacing the example rows
with yours, and saving it. One place per row; Block / Village can be empty (= all of them):

| State | District | Block | Village |
|---|---|---|---|
| Maharashtra | Ahilyanagar | Akole | Devthan |
| Maharashtra | Ahilyanagar | Rahata | |

Spell places **the way the website does** (e.g. *Ahilyanagar*, not *Ahmednagar*). If a name doesn't match,
the preview tells you and suggests the right spelling.

The **year and account codes** (2024-2025; 2210, 2211) are under *Year and account codes*. Usually leave them.

### 3. Preview
Click **Preview**. It shows **how many villages and vouchers** there are, and **about how long** it will take.
Nothing is collected yet.

### 4. Choose where to save
- **A new Excel file**: named after what you collect, e.g.
  `vouchers 2210-2211 FY2024-2025 - Ahilyanagar - Akole (147 villages).xlsx`.
- **Add to an Excel file I already have**: pick one of your earlier result files, or click
  *Add it to the list* to use your own Excel file. Use this to keep **everything in one file**: one block today,
  another tomorrow, same file. Nothing to combine by hand.
  - A village collected again replaces its old rows, so nothing is counted twice.
  - Your other sheets in that file are left alone; results go in "Vouchers" and "Villages checked" sheets.
- **A new Excel file with my own name**: type a name.

### 5. Start collecting
Click **Start collecting**. A progress bar shows how many villages are done and how long is left.
Keep the computer **on, awake and online** until it says **Done**, then click **Download**.

All result files are in the **results** folder inside this folder, and listed at the bottom of the page.
Each has two sheets:
- **Vouchers**: every matching voucher (Scheme, Voucher No, Date, Account Head, Particulars, Amount…)
- **Villages checked**: every village checked, and how many vouchers matched

### 6. When you're finished
Close the browser tab and the black window.

---

## Good to know

- **How long:** the preview tells you. It is **slow on purpose**: one page at a time with a pause, so we never
  overload the government website. Roughly: one village ≈ 1–15 min, one block ≈ 2–8 hours, one whole district ≈ 2 days.
  For big jobs, upload a list of only the villages you need, and run it in parts, e.g. one block per day.
- **Only one collection runs at a time**, also to be gentle on the website.
- **Stop computer sleeping during long runs.**
  - Mac: the start file does this for you.
  - Windows: **Settings → System → Power → Screen and sleep → "When plugged in, put my device to sleep after" → Never**.
    Keep the laptop plugged in.
- **To stop early:** click **Stop**. What's collected so far is saved.
- **Closed the browser tab?** No problem, the collection continues. Open **http://localhost:8765** again to see it.
- **If it stops** (power cut, internet drop, black window closed): start again, choose the same places and
  start again. Pages it already fetched are saved, so it quickly catches up to where it was.

## If something goes wrong

| You see | What to do |
|---|---|
| "Python is not installed" | Install Python (Part 1). On Windows, re-install and **tick "Add python.exe to PATH"** |
| Black window closes immediately (Windows) | Python wasn't added to PATH; re-install it with that box ticked |
| "Can't reach the eGramSwaraj website" | Check the internet. Use a home connection in India, not office Wi-Fi or a VPN. Reload the page to try again |
| "No answer from the collector" | The black window was closed. Start it again |
| "… is not on the website. Did you mean …?" | Use the suggested spelling in your Excel list |
| "couldn't add to … because it is open in Excel" | The results were saved to a new file instead. To add them to your file: close Excel and collect the same places again (saved pages make it quick), then delete the extra new file |
| "couldn't add to … because its "Vouchers" sheet has different columns" | That file already has a sheet called "Vouchers" that isn't ours. The results were saved to a new file; rename that sheet or pick another file |
| "Please choose an .xlsx Excel file" | Lists and result files must be `.xlsx` (not `.xls` or `.csv`). In Excel: File → Save As → Excel Workbook |
| "STOPPED: the eGramSwaraj website is not returning voucher data right now" | The site is down for maintenance or limiting traffic (this happens, often late at night). Nothing is lost: try again in a few hours with the same places; it continues where it stopped |
| Many lines saying "waiting 30s and retrying" | The website is slow or busy. Let it continue; if it goes on for long, stop and try again later |

## For advanced users: the notebook

`egram_collector.ipynb` does the same thing in Jupyter, step by step. Install Jupyter once with
`python3 -m pip install notebook pandas openpyxl`, then run `python3 -m notebook egram_collector.ipynb` in this folder
(Windows: `python` instead of `python3`). Settings, including `OUTPUT_FILE`, are in Step 1.
