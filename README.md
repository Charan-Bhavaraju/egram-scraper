# eGramSwaraj voucher collector

Collects **payment vouchers** from [eGramSwaraj](https://egramswaraj.gov.in) whose **Account Head** starts with
**2210** (Health & Family Welfare) or **2211** (Women & Child Development), for the villages you choose,
and saves them to **Excel**: Scheme, Voucher No, Date, Account Head, Particulars and Amount.

Before collecting anything it shows you **how many villages and vouchers** there are and **how long it will take**.

> ⚠️ **It only works from a computer in India**, on a **home internet connection**.
> The eGramSwaraj website blocks other countries (so Google Colab won't work), and office networks or VPNs may not work.

---

## Contents

1. [Which option should I use?](#1-which-option-should-i-use)
2. [One-time setup](#2-one-time-setup)
3. [Option A: the website (recommended)](#3-option-a-the-website-recommended)
4. [Option B: the Jupyter notebook](#4-option-b-the-jupyter-notebook)
5. [Your results](#5-your-results)
6. [Good to know](#6-good-to-know)
7. [If something goes wrong](#7-if-something-goes-wrong)
8. [What's in this folder](#8-whats-in-this-folder)

---

## 1. Which option should I use?

Both do exactly the same collecting and produce the same Excel files. Only the way you use them differs.

| | **Option A: Website** | **Option B: Notebook** |
|---|---|---|
| Who it's for | Everyone | People who already use Jupyter |
| How you start it | Double-click a file | Type one command |
| How you choose places | Drop-down lists, or upload an Excel list | Type names, or give an Excel file name |
| Progress | Progress bar + Stop button | Text messages |
| Extra install | None | Jupyter |

**Not sure? Use Option A.**

---

## 2. One-time setup

### 2.1 Download this folder
The collector gets improved from time to time. **Way 1** lets you get each new version with one command;
**Way 2** means downloading the whole folder again every time.

**Way 1 (recommended): with Git**
1. Install Git (once):
   - **Windows:** download it from https://git-scm.com/download/win, open the file, and click **Next** through every
     screen (the default choices are fine).
   - **Mac:** open **Terminal** (press Cmd+Space, type `Terminal`, press Enter), type `git --version` and press
     **Enter**. If it asks to install the "command line developer tools", click **Install** and wait for it to finish.
2. Open a terminal:
   - **Windows:** press the Windows key, type `cmd`, press **Enter**.
   - **Mac:** open **Terminal** as above.
3. Type these two lines, pressing **Enter** after each:
   ```
   cd Documents
   git clone https://github.com/Charan-Bhavaraju/egram-scraper.git
   ```
   You now have a folder **`egram-scraper`** inside your **Documents** folder.

**Way 2: as a ZIP file**
1. Open **https://github.com/Charan-Bhavaraju/egram-scraper**.
2. Click the green **Code** button → **Download ZIP**.
3. Unzip it: **Windows:** right-click → **Extract All** → **Extract**. **Mac:** double-click it.
4. Move the folder (`egram-scraper-main`) somewhere easy, like **Desktop** or **Documents**.

### 2.2 Install Python
**Windows**
1. Go to https://www.python.org/downloads/ and click the yellow **Download Python** button.
2. Open the downloaded file.
3. On the first screen, **tick "Add python.exe to PATH"** at the bottom. ← important
4. Click **Install Now** and wait for "Setup was successful".

**Mac**
1. Go to https://www.python.org/downloads/ and click the yellow **Download Python** button.
2. Open the downloaded file and click **Continue / Agree / Install** through the steps.

That's it. Everything else installs itself the first time you start.

### 2.3 Getting a new version
Close the black window first (or press **Stop** and wait if a collection is running).

**If you used Git (Way 1):** double-click **`update_windows.bat`** (Windows) or **`update_mac.command`** (Mac).
The first time on a Mac, macOS may block it: right-click it → **Open** → **Open**.
- `Already up to date.` means you already have the newest version.
- Otherwise it lists the files that changed and says **Done**. Start the collector as usual.
- Your **`results`** folder (Excel files, voucher copies, saved pages) and your own Excel lists are never touched.
- If you had saved changes in the notebook, it puts them aside so the update can go ahead, and tells you.
  Your Step 1 settings then go back to the examples, so type them in again.

<details><summary>Prefer typing? The same thing in a terminal</summary>

```
cd Documents
cd egram-scraper
git pull
```
If it says **"Your local changes … would be overwritten"**, type `git stash`, then `git pull` again.
</details>

**If you used the ZIP (Way 2):** download the ZIP again (see 2.1, Way 2), then move the **`results`** folder from
your old folder into the new one, so your files and saved pages carry over.

**Switching from the ZIP to Git:** do Way 1 above, then move the **`results`** folder from your old folder into the new
`egram-scraper` folder. You can then delete the old folder.

---

## 3. Option A: the website (recommended)

A simple page that opens in your web browser. It runs **only on your own computer**: nobody else can open it,
and nothing is uploaded anywhere.

### Step 1. Start it
| Windows | Mac |
|---|---|
| Double-click **`start_windows.bat`** | Double-click **`start_mac.command`** |
| If you see "Windows protected your PC": **More info → Run anyway** | The first time, if macOS refuses: **right-click** it → **Open** → **Open** |

A black window opens (the first time it takes a minute to get ready), then your browser opens
**http://localhost:8765**.

> **Keep the black window open** while you work. Closing it stops the collector.

### Step 2. Choose what to collect
- **Pick a place:** choose **State → District**, then optionally **Block → Village**.
  Leave *All blocks* / *All villages* to include all of them.
- **Upload an Excel list:** for many places at once. Click *Download a template* on the page
  (or open `places_template.xlsx`), fill in one place per row, save, and upload it.

  | State | District | Block | Village |
  |---|---|---|---|
  | Maharashtra | Ahilyanagar | Akole | Devthan |
  | Maharashtra | Ahilyanagar | Rahata | *(empty = all villages)* |

  **Your own Excel works too**, it doesn't have to be the template. It just needs columns whose headings contain
  **State**, **District** (or *Zilla*), **Block** and **Village** (or *Gram*), on any sheet.
  Other columns (S.No, amounts, remarks…) are ignored, and so are code columns like *State Code* or *LGD Code*.
  Title rows above the headings and empty rows are fine, and repeated places are only collected once.
  Your file itself is never changed.

  Spell places **the way the website does** (e.g. *Ahilyanagar*, not *Ahmednagar*).
  If a name doesn't match, the preview tells you and suggests the right spelling.

- *Year, account codes and speed* (2024-2025; 2210, 2211; Gentle) are tucked under a small link. Usually leave them.

### Step 3. Preview
Click **Preview**. You see the number of villages and payment vouchers, and about how long it will take.
Nothing is collected yet.

### Step 4. Choose where to save
| Option | Use it when |
|---|---|
| **A new Excel file** | You want a separate file for this run. It's named after what you collect, e.g. `vouchers 2210-2211 FY2024-2025 - Ahilyanagar - Akole (147 villages).xlsx` |
| **Add to an Excel file I already have** | You want **everything in one file** (one block today, another tomorrow). Pick an earlier result, or *Add it to the list* to use your own Excel file |
| **A new Excel file with my own name** | You want to choose the name |

**Want the vouchers themselves too?** Tick **Also save a copy of each matching voucher**. Leave the folder box empty
(they go in `results/vouchers`), or click **Choose folder...** to pick another one. See [Voucher copies](#5-your-results).

### Step 5. Start collecting
Click **Start collecting**. The progress bar shows villages done, the village being checked, and time left.
When it says **Done**, click **Download the Excel file**, or **Open results folder**.

- **Stop:** click **Stop**. Whatever is finished is saved.
- **Closed the tab?** The collection carries on. Open **http://localhost:8765** again.
- **Finished?** Close the browser tab and the black window.

---

## 4. Option B: the Jupyter notebook

The same collector as a notebook (`egram_collector.ipynb`) that you run step by step.

### Start it
1. Open a terminal in this folder:
   - **Mac:** open **Terminal**, type `cd ` (with a space), drag this folder onto the window, press **Enter**.
   - **Windows:** open the folder, click the address bar, type `cmd`, press **Enter**.
2. The first time only, install Jupyter:
   - Mac: `python3 -m pip install notebook pandas openpyxl`
   - Windows: `python -m pip install notebook pandas openpyxl`
3. Start the notebook:
   - Mac: `python3 -m notebook egram_collector.ipynb`
   - Windows: `python -m notebook egram_collector.ipynb`

Your browser opens the notebook. Keep the terminal window open.

### Run the steps
Click inside each grey box and press **Shift + Enter**, from top to bottom.
**[\*]** on the left means it's running; a number means it's done. Read the message under each box.

| Step | What you do |
|---|---|
| **1. What to collect** | Change the settings below, then run it |
| **2. Check** | Run it. Checks the website, your Excel files and the results folder |
| **3. Load** | Run it. Loads the collector; change nothing |
| **4. Preview** | Run it. Villages, vouchers and time. Nothing collected yet |
| **5. Collect** | Run it. Takes a while; keep the computer awake. Stop with the **■** button (what's finished is saved) |
| **6. Results** | Run it. A summary table, and where the Excel file is |

### Settings (Step 1)
Change only the text **inside the "quotes"**:
```python
STATE    = "Maharashtra"
DISTRICT = "Ahilyanagar"
BLOCK    = "Akole"          # "" = every block in the district
VILLAGE  = ""               # "" = every village in the block

EXCEL_FILE  = ""            # or "my villages.xlsx" (in this folder) to use a list instead
OUTPUT_FILE = ""            # "" = new file named after what's collected
                            # "my results.xlsx" = add to that file (created the first time)
VOUCHER_FOLDER = ""         # "" = no voucher copies; "vouchers" = results/vouchers; or a full folder path

FINANCIAL_YEAR = "2024-2025"
ACCOUNT_CODES  = "2210, 2211"
SPEED          = "gentle"   # recommended; "faster" or "fastest" only if needed (see Good to know)
```

---

## 5. Your results

Every result file is saved in the **`results`** folder inside this folder.
(Downloading from the website also puts a copy in your browser's **Downloads** folder.)

Each Excel file has two sheets:

| Sheet | What's in it |
|---|---|
| **Vouchers** | One row per matching voucher: State, District, Block, Village, Month, Scheme, Voucher No, Voucher Date, Account Head, Particulars, Amount |
| **Villages checked** | One row per village: how many payment vouchers were checked, how many matched, and OK / ERROR |

**Adding to a file** (website "Add to an Excel file I already have", or notebook `OUTPUT_FILE`):
- A village collected again **replaces** its old rows, so nothing is counted twice.
- Any other sheets in that file are left alone.

**Voucher copies** (website checkbox, or notebook `VOUCHER_FOLDER`): one page per matching voucher, the same
details the eGramSwaraj voucher page shows. Each village gets its own folder, e.g.
`vouchers/Ahilyanagar - Akole - Devthan/XVFC-2024-25-P-22.html`. Double-click to open it in a browser;
to get a PDF, use the browser's **Print → Save as PDF**. Making the copies doesn't add any load on the website:
they come from pages the collector has already read.

---

## 6. Good to know

- **It is slow on purpose:** one page at a time with a pause, so the government website isn't overloaded.
  Roughly: one village ≈ 1–15 min · one block ≈ 2–8 hours · one whole district ≈ 2 days.
  For big jobs, use an Excel list of only the villages you need, and run it in parts (e.g. one block a day).
- **Speed setting** (website: under *Year, account codes and speed*; notebook: `SPEED` in Step 1).
  **Gentle is recommended**; use the others only when you really need to:

  | Speed | Pages/min | One block | One district |
  |---|---|---|---|
  | **Gentle** (default, recommended) | ~40 | 2–8 hours | ~2 days |
  | Faster | ~80 | 1–4 hours | ~1 day |
  | Fastest | ~150 | 30 min–2 hours | ~13 hours |

  Faster speeds put more load on the government website. If you see "website is slow" or many retry
  messages, stop and go back to Gentle. The preview's time estimate follows the speed you pick.
  **Is Fastest safe? Running on several computers? How long would all of India take?** See [PERFORMANCE.md](PERFORMANCE.md).
- **Only one collection at a time**, for the same reason.
- **Keep the computer awake** during long runs:
  - Mac: the start file does this for you.
  - Windows: **Settings → System → Power → Screen and sleep → "When plugged in, put my device to sleep after" → Never**, and keep it plugged in.
- **Stopped halfway?** (Stop button, power cut, internet drop, window closed.) Start again with **the same places**:
  pages already fetched are saved in `results/cache`, so it catches up quickly. To keep one complete file, save into
  the same file again ("Add to an Excel file I already have").
- **"Villages checked" says ERROR for some villages?** The website failed for those. Collect the same places
  again later; finished villages go fast and the failed ones are retried.

---

## 7. If something goes wrong

| You see | What to do |
|---|---|
| "Python is not installed" | Install Python ([2.2](#22-install-python)). On Windows, re-install and **tick "Add python.exe to PATH"** |
| Black window closes immediately (Windows) | Same: Python wasn't added to PATH |
| "Can't reach the eGramSwaraj website" | Check the internet. Use a home connection in India, not office Wi-Fi or a VPN. Then reload the page |
| "No answer from the collector" (website) | The black window was closed. Start it again |
| "… is not on the website. Did you mean …?" | Use the suggested spelling |
| "STOPPED: the eGramSwaraj website is not returning voucher data right now" | The site is down or busy (it happens, often late at night). Nothing is lost: try again in a few hours with the same places |
| "empty voucher page, check it by hand: …" | Some vouchers really are empty on eGramSwaraj, so the collector doesn't retry them. It carries on and lists them on the results screen (and in the "Villages checked" sheet). Open each link to check it |
| Many "waiting 30s and retrying" lines | The site is slow. Let it continue; if it goes on for long, stop and try later |
| "couldn't add to … because it is open in Excel" | Results were saved to a new file instead. Close Excel and collect the same places again to add them to your file (quick, pages are saved) |
| "couldn't add to … because its "Vouchers" sheet has different columns" | That file has its own "Vouchers" sheet. Results went to a new file; rename that sheet or pick another file |
| "Please choose an .xlsx Excel file" | Use `.xlsx` (not `.xls` / `.csv`): in Excel, File → Save As → Excel Workbook |
| "run Steps 1, 2 and 3 first" (notebook) | Run the steps in order from the top |

---

## 8. What's in this folder

| File | What it is |
|---|---|
| `start_windows.bat` / `start_mac.command` | **Double-click to start the website** (Option A) |
| `update_windows.bat` / `update_mac.command` | **Double-click to get the newest version** (Git download only, see 2.3) |
| `egram_collector.ipynb` | The notebook (Option B) |
| `places_template.xlsx` | Example Excel list of places |
| `app.py`, `app.html` | The website |
| `engine.py` | The collector itself, used by both options |
| `PERFORMANCE.md` | Speed settings, load the website has seen, safe use of Fastest, all-India time estimates |
| `CLAUDE.md` | Notes for developers (and Claude Code) working on this code |
| `results/` | Created on first run: your Excel files, plus `cache/` (saved pages that let a run resume) |
