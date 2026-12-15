# Speed, load and time estimates

How fast the collector can safely go, what load the eGramSwaraj website has seen from it, and how long
collecting all of India would take. Figures are for **FY 2024-2025**, measured in December 2026.

## Contents
1. [Speed settings](#1-speed-settings)
2. [What load the website has seen](#2-what-load-the-website-has-seen)
3. [Is Fastest safe?](#3-is-fastest-safe)
4. [Running on several computers](#4-running-on-several-computers)
5. [How long would all of India take?](#5-how-long-would-all-of-india-take)

---

## 1. Speed settings

| Setting | Pages at once | Pause between pages | ≈ Pages per minute |
|---|--:|--:|--:|
| **Gentle (1x)**, default, recommended | 1 | 1.0 s | 40 |
| **Faster (2x)** | 1 | 0.3 s | 80 |
| **Fastest (4x)** | 2 | 0.3 s | 150 (really ~3.75x) |

At every speed the collector also:
- **rests 60 seconds** whenever a page takes longer than 5 seconds (the site is struggling),
- **retries** a failed page up to 5 times, waiting longer each time (30 s, 60 s … 150 s),
- **stops the run** after 2 villages in a row fail, so it never keeps hammering a site that is down.

## 2. What load the website has seen

eGramSwaraj publishes **no rate limit**, and it never refused or slowed us down at any speed we tried.

| When | Load | What happened |
|---|--:|---|
| Early stress test (short burst, up to 8 pages at once) | ~1,100 pages/min | No errors, no slowdown |
| Full district run (4 at once, no pause) | ~395 pages/min sustained | Fine during the run |
| Peak burst in that period | ~550 pages/min | **About 42 min later the site's voucher pages went blank site-wide for hours** ("No Data Found", empty voucher details) |
| Live tests at Gentle | ~41 pages/min | No slow pages, no retries |

We never proved that our traffic caused the outage: it hit the whole site, not just us, and may have been
maintenance. But the timing was close, so the speed settings were lowered to stay well below it:
Fastest (150/min) is ~3.7x lower than that burst, Gentle (40/min) ~14x lower.
**Don't change the code to go back up to 400–550 pages/min.** An outage affects officials and everyone else using the site.

## 3. Is Fastest safe?

**On one computer, as far as we can tell: yes.** It's well below the load that came before the outage, and the
site showed no strain at 2.5x that speed. Not yet tested: runs lasting days or weeks at any speed.

When using Fastest:
1. **Only one computer at a time on Fastest.**
2. **Watch the first hour.** If **Show details** keeps saying *"website is slow - resting 60s"* or shows retries, press **Stop** and switch to Gentle.
3. **Prefer nights and weekends** for long runs, when officials use the site least.
4. **If voucher pages come back blank everywhere** ("No Data Found"), stop all collecting for a day. That was the warning sign last time.

## 4. Running on several computers

The website sees **all computers added together**, and the safety rests above only work per computer.
Keep the **combined** load at about **150–200 pages/min or less**:

| Computers | Setting on each | Combined pages/min | OK? |
|--:|---|--:|---|
| 1 | Fastest | 150 | ✅ |
| 2 | Faster | 160 | ✅ |
| 4 | Gentle | 160 | ✅ |
| 2 | Fastest | 300 | ⚠️ getting close to the risky range |
| 4 | Fastest | 600 | ❌ above the ~550/min burst |

So more computers **don't** make all of India much faster: the total time depends on the combined load.
They do let different people cover different states at the same time.

## 5. How long would all of India take?

Running **nonstop, 24 hours a day** (d = days, h = hours). Real runs take longer: rests when the site is slow,
retries, and time the computer is off. Pages already collected are skipped on re-runs.

| State | Districts | Blocks | Villages | With vouchers | Est. vouchers | 1x | 2x | 4x |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| Uttar Pradesh | 75 | 826 | 57,691 | 57,690 | 3,317,175 | 70.6 d | 35.3 d | 18.8 d |
| Maharashtra | 34 | 351 | 27,955 | 27,872 | 1,978,912 | 40.6 d | 20.3 d | 10.8 d |
| Chhattisgarh | 33 | 146 | 11,709 | 11,640 | 1,009,188 | 20.1 d | 10.1 d | 5.4 d |
| West Bengal | 22 | 345 | 3,339 | 3,339 | 876,821 | 16.0 d | 8.0 d | 4.3 d |
| Madhya Pradesh | 52 | 313 | 23,011 | 23,007 | 593,581 | 15.5 d | 7.7 d | 4.1 d |
| Karnataka | 31 | 238 | 5,951 | 5,950 | 424,830 | 8.7 d | 4.4 d | 2.3 d |
| Himachal Pradesh | 12 | 81 | 3,615 | 3,615 | 394,758 | 7.7 d | 3.8 d | 2.0 d |
| Telangana | 32 | 572 | 12,994 | 12,755 | 256,376 | 7.3 d | 3.7 d | 2.0 d |
| Rajasthan | 33 | 361 | 11,229 | 11,203 | 263,270 | 7.1 d | 3.5 d | 1.9 d |
| Tamil Nadu | 36 | 388 | 12,525 | 12,524 | 241,713 | 7.0 d | 3.5 d | 1.9 d |
| Odisha | 30 | 314 | 6,794 | 6,794 | 306,409 | 6.9 d | 3.4 d | 1.8 d |
| Gujarat | 32 | 226 | 13,611 | 13,438 | 217,696 | 6.8 d | 3.4 d | 1.8 d |
| Andhra Pradesh | 13 | 660 | 13,328 | 13,255 | 197,500 | 6.4 d | 3.2 d | 1.7 d |
| Bihar | 38 | 534 | 8,054 | 8,050 | 200,445 | 5.3 d | 2.6 d | 1.4 d |
| Punjab | 23 | 154 | 13,238 | 13,182 | 116,002 | 5.0 d | 2.5 d | 1.3 d |
| Uttarakhand | 13 | 95 | 7,820 | 7,787 | 182,994 | 4.9 d | 2.5 d | 1.3 d |
| Haryana | 22 | 143 | 6,227 | 6,214 | 101,288 | 3.2 d | 1.6 d | 20 h |
| Jharkhand | 24 | 264 | 4,345 | 4,345 | 109,060 | 2.9 d | 1.4 d | 18 h |
| Assam | 30 | 196 | 2,770 | 2,195 | 122,481 | 2.6 d | 1.3 d | 17 h |
| Kerala | 14 | 152 | 941 | 941 | 78,009 | 1.6 d | 19 h | 10 h |
| Tripura | 9 | 75 | 1,194 | 1,194 | 74,386 | 1.6 d | 19 h | 10 h |
| Mizoram | 0 | 0 | 844 | 833 | 35,069 | 19 h | 10 h | 5 h |
| Sikkim | 6 | 0 | 199 | 198 | 15,385 | 7 h | 4 h | 2 h |
| Arunachal Pradesh | 27 | 0 | 2,108 | 989 | 692 | 6 h | 3 h | 2 h |
| Manipur | 12 | 0 | 3,175 | 160 | 1,360 | 1 h | 1 h | 0 h |
| Goa | 2 | 0 | 191 | 183 | 677 | 1 h | 1 h | 0 h |
| Jammu And Kashmir | 20 | 285 | 4,291 | 2 | 84 | 0 h | 0 h | 0 h |
| Andaman And Nicobar Islands | 2 | 14 | 264 | 0 | 0 | – | – | – |
| Chandigarh | 0 | 0 | 0 | 0 | 0 | – | – | – |
| Ladakh | 2 | 31 | 193 | 0 | 0 | – | – | – |
| Lakshadweep | 1 | 0 | 10 | 0 | 0 | – | – | – |
| Meghalaya | 3 | 0 | 0 | 0 | 0 | – | – | – |
| Nagaland | 0 | 0 | 1,311 | 0 | 0 | – | – | – |
| Puducherry | 0 | 10 | 108 | 0 | 0 | – | – | – |
| The Dadra And Nagar Haveli And Daman And Diu | 3 | 0 | 42 | 0 | 0 | – | – | – |
| **All India** | **686** | **6,774** | **261,077** | **249,355** | **11,116,161** | **249.3 d** | **124.6 d** | **66.5 d** |

"–" = no vouchers entered on eGramSwaraj for that state, so nothing to collect.

**How these were worked out**
- **Exact, from the site's State Wise Summary Report:** districts, blocks, villages, villages with vouchers.
  The totals match the site's own Total row.
- **Estimated:** payment vouchers per village. They're only listed on the ~6,800 block pages, so instead of reading
  all of them we sampled the first, middle and last district of each state, and the middle block of each:
  2,986 villages. States with no usable sample (Mizoram, Jammu & Kashmir) use the national average of 42 per village.
- **Time** = pages ÷ pages per minute, where pages per village = payment vouchers + about 13 summary pages.
  This is the same rule the collector's Preview uses.
- **Accuracy:** each state's figure could be off by around ±30%, because block sizes vary. The All India total is more reliable.
- **For one block or district**, the collector's **Preview** gives an exact estimate before you start.
