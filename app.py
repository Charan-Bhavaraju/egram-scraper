"""eGramSwaraj voucher collector - local website.
Run:  python3 app.py   then open http://localhost:8765 (it opens by itself).
Only this computer can open it. Uses engine.py for all the real work."""
import base64, json, os, subprocess, sys, threading, time, traceback, urllib.request, webbrowser
from urllib.parse import quote
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import engine

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "results")
os.makedirs(os.path.join(WORK, "cache"), exist_ok=True)
os.makedirs(os.path.join(WORK, "uploads"), exist_ok=True)
engine.CFG.update(work_dir=WORK, cache_dir=os.path.join(WORK, "cache"))
PORT = 8765

LOG = []                     # progress lines shown in the browser
JOB = {"running": False}     # the one collection allowed at a time (one at a time = gentle on the website)
PLAN = {}                    # last preview: villages + settings
LOCK = threading.Lock()


def log(*a):
    LOG.append(" ".join(str(x) for x in a))
    del LOG[:-500]
engine.say = log


def settings(d):
    fy = (d.get("financial_year") or "2024-2025").strip()
    codes = [c.strip() for c in (d.get("account_codes") or "2210, 2211").split(",") if c.strip()]
    if not codes:
        raise engine.Problem("Type at least one account code, e.g. 2210")
    engine.CFG.update(financial_year=fy, account_codes=codes, speed=d.get("speed") or "gentle")
    engine.speed()   # rejects unknown names


def state_page():
    return f"FileRedirect.jsp?FD=SummaryReport{engine.CFG['financial_year']}&name=StateSummaryReport.html"


def places(q):
    """Names one level down: no state -> states; state -> districts; + district -> blocks; + block -> villages."""
    c = engine.cached
    opts = c(engine.first_col_links, state_page())
    for level, fn in (("state", engine.first_col_links), ("district", engine.blocks_in_district),
                      ("block", engine.villages_in_block)):
        # a blank block is only "chosen" when the district has none (the page then sends block="")
        if not q.get(level) and not (level in q and [o[0] for o in opts] == [""]):
            break
        name, path = engine.pick(q[level], opts, level.title(), "")[:2]
        opts = c(fn, path)
    return [o[0] for o in opts]


def save_upload(name, b64, folder):
    name = os.path.basename(name or "upload.xlsx")
    if not name.lower().endswith(".xlsx"):
        raise engine.Problem("Please choose an .xlsx Excel file (not .xls or .csv).")
    base, out, k = name[:-5], os.path.join(folder, name), 2
    while os.path.exists(out):
        out, k = os.path.join(folder, f"{base} ({k}).xlsx"), k + 1
    open(out, "wb").write(base64.b64decode(b64.split(",")[-1]))
    return out


def preview(d):
    settings(d)
    if d.get("mode") == "excel":
        if not d.get("excel_b64"):
            raise engine.Problem("Choose your Excel list first.")
        targets = engine.read_targets_excel(save_upload(d.get("excel_name"), d["excel_b64"],
                                                        os.path.join(WORK, "uploads")))
    else:
        targets = [{k: (d.get(k) or "").strip() for k in ("state", "district", "block", "village")}]
    villages, problems = engine.resolve(targets)
    groups = {}
    for v in villages:
        groups.setdefault((v["state"], v["district"], v["block"]), []).append(v)
    PLAN.clear(); PLAN.update(villages=villages)
    return {"problems": problems, "asked": len(targets),
            "rows": [{"state": s, "district": di, "block": b, "villages": len(vs),
                      "vouchers": sum(v["payment_vouchers"] for v in vs),
                      "time": engine.fmt(engine.estimate_minutes(vs))}
                     for (s, di, b), vs in sorted(groups.items())],
            "villages": len(villages), "vouchers": sum(v["payment_vouchers"] for v in villages),
            "time": engine.fmt(engine.estimate_minutes(villages)),
            "suggested_name": os.path.basename(engine.new_file_name(villages)) if villages else ""}


def output_path(d):
    mode, name = d.get("output_mode"), os.path.basename((d.get("output_name") or "").strip())
    if mode == "new":
        return None
    if not name:
        raise engine.Problem("Choose or type the file to save into.")
    if not name.lower().endswith(".xlsx"):
        name += ".xlsx"
    out = os.path.join(WORK, name)
    if mode == "existing" and not os.path.exists(out):
        raise engine.Problem(f"{name} is not in the results folder any more.")
    if mode == "named" and os.path.exists(out):
        raise engine.Problem(f"{name} already exists. Pick \"Add to an existing file\" to add to it, "
                             "or type another name.")
    return out


def voucher_dir(d):
    """Folder for voucher copies, or None if the box isn't ticked. Made now so a bad path fails before the run."""
    if not d.get("save_vouchers"):
        return None
    folder = os.path.abspath(os.path.expanduser((d.get("voucher_folder") or "").strip() or os.path.join(WORK, "vouchers")))
    try:
        os.makedirs(folder, exist_ok=True)
    except OSError as e:
        raise engine.Problem(f"Can't use the voucher folder {folder}: {e.strerror}")
    return folder


def pick_folder():
    """The computer's own 'choose a folder' window. Returns "" if cancelled."""
    if sys.platform == "darwin":
        cmd = ["osascript", "-e", 'POSIX path of (choose folder with prompt "Where should the voucher copies go?")']
    elif sys.platform == "win32":
        cmd = ["powershell", "-NoProfile", "-Command",
               "Add-Type -AssemblyName System.Windows.Forms; $d = New-Object System.Windows.Forms.FolderBrowserDialog; "
               "$d.Description = 'Where should the voucher copies go?'; if ($d.ShowDialog() -eq 'OK') { $d.SelectedPath }"]
    else:
        raise engine.Problem("Type the folder path in the box instead.")
    return subprocess.run(cmd, capture_output=True, text=True).stdout.strip()


def run_job(villages):
    rows, summary = [], []
    JOB.update(running=True, started=time.time(), total=len(villages), summary=summary,
               villages=villages, result=None, stopped=False, error=None)
    try:
        log(f"Collecting {len(villages)} village(s), about {engine.fmt(engine.estimate_minutes(villages))}...")
        engine.collect(villages, rows, summary)
    except engine.Stopped:
        JOB["stopped"] = True
        log("\nStopped. Saving what was collected so far.")
    except Exception as e:
        JOB["error"] = str(e); log("PROBLEM:", e); traceback.print_exc()
    try:
        if summary:
            out = engine.write_output(rows, summary, villages)
            key = lambda v: tuple(v[k] for k in ("state", "district", "block", "village"))
            paths = {key(v): v["path"] for v in villages}
            failed = [{"name": engine.place_name(s, sep=" / "), "url": engine.BASE + paths.get(key(s), ""),
                       "reason": s["status"].split("): ", 1)[-1]} for s in summary if s["status"].startswith("ERROR")]
            errors = len(failed)
            empty = [{"name": engine.place_name(s, sep=" / "), "url": u} for s in summary for u in s.get("empty", [])]
            JOB["result"] = {"file": os.path.basename(out), "checked": len(summary), "found": len(rows),
                             "errors": errors, "amount": sum(float(r["amount"] or 0) for r in rows),
                             "voucher_dir": engine.CFG.get("voucher_dir"), "failed": failed, "empty": empty}
            log(f"\nDone. {len(summary)}/{len(villages)} villages checked, {len(rows)} matching vouchers"
                + (f", {errors} villages had website errors (run the same places again to retry them)" if errors else "")
                + (f", {len(empty)} empty voucher pages to check by hand (links above)" if empty else "")
                + f".\nSaved: {os.path.basename(out)}")
    except Exception as e:
        JOB["error"] = f"Could not save the results: {e}"; log("PROBLEM:", JOB["error"])
    JOB["running"] = False


def start(d):
    with LOCK:
        if JOB["running"]:
            raise engine.Problem("A collection is already running. Wait for it, or press Stop.")
        if not PLAN.get("villages"):
            raise engine.Problem("Press Preview first.")
        engine.CFG["output_path"] = output_path(d)
        engine.CFG["voucher_dir"] = voucher_dir(d)
        engine.STOP.clear(); LOG.clear()
        JOB["running"] = True
    threading.Thread(target=run_job, args=(PLAN["villages"],), daemon=True).start()
    return {"ok": True}


def status():
    j = {k: JOB.get(k) for k in ("running", "total", "result", "stopped", "error")}
    done = len(JOB.get("summary") or [])
    j["done"] = done
    pr = engine.PROGRESS
    j["fraction"] = done + (pr["vouchers_done"] / pr["vouchers_total"] if pr["vouchers_total"] and JOB.get("running") else 0)
    j["current"] = pr["village"] if JOB.get("running") else ""
    j["current_detail"] = f"{pr['vouchers_done']:,} of {pr['vouchers_total']:,} vouchers" if pr["vouchers_total"] else "reading monthly summary"
    if JOB.get("running") and JOB.get("villages"):
        j["left"] = engine.fmt(engine.estimate_minutes(JOB["villages"][done:]))
    j["log"] = LOG[-200:]
    return j


def files():
    out = [(os.path.getmtime(os.path.join(WORK, f)), f) for f in os.listdir(WORK)
           if f.lower().endswith(".xlsx") and not f.startswith("~$")]
    return [{"name": f, "modified": time.strftime("%d %b %Y %H:%M", time.localtime(t))}
            for t, f in sorted(out, reverse=True)]


def open_folder(which=None):
    folder = engine.CFG.get("voucher_dir") if which == "vouchers" else None
    folder = folder or WORK
    if sys.platform == "win32":
        # A new explorer.exe, not os.startfile: startfile from this server thread can silently do nothing
        # or open behind the browser. explorer needs backslashes, or it opens Documents instead.
        subprocess.Popen(["explorer", os.path.normpath(folder)])
    else:
        subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", folder])


def check():
    try:
        urllib.request.urlopen(urllib.request.Request("https://egramswaraj.gov.in/" + state_page(),
                                                      headers={"User-Agent": "Mozilla/5.0"}), timeout=30)
        return {"ok": True}
    except Exception as e:
        return {"ok": False, "reason": str(e)}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype="application/json", extra=None):
        if not isinstance(body, bytes):
            body = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def local(self):   # refuse anything not addressed to this computer
        host = (self.headers.get("Host") or "").split(":")[0]
        if host not in ("localhost", "127.0.0.1"):
            self.send(403, {"error": "Only this computer can use this page."}); return False
        return True

    def do_GET(self):
        if not self.local():
            return
        u = urlparse(self.path); q = {k: v[0] for k, v in parse_qs(u.query, keep_blank_values=True).items()}
        try:
            if u.path == "/":
                return self.send(200, open(os.path.join(HERE, "app.html"), "rb").read(), "text/html; charset=utf-8")
            if u.path == "/download":
                folder = HERE if q.get("f") == "places_template.xlsx" else WORK
                f = os.path.join(folder, os.path.basename(q.get("f", "")))
                if not f.lower().endswith(".xlsx") or not os.path.isfile(f):
                    return self.send(404, {"error": "File not found"})
                return self.send(200, open(f, "rb").read(),
                                 "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                 {"Content-Disposition": "attachment; filename*=UTF-8''" + quote(os.path.basename(f))})
            if u.path == "/api/check":
                settings(q); return self.send(200, check())
            if u.path == "/api/places":
                settings(q); return self.send(200, {"options": places(q)})
            if u.path == "/api/status":
                return self.send(200, status())
            if u.path == "/api/files":
                return self.send(200, {"files": files(), "folder": WORK})
            self.send(404, {"error": "Not found"})
        except engine.Problem as e:
            self.send(400, {"error": str(e)})
        except Exception as e:
            traceback.print_exc(); self.send(500, {"error": f"Something went wrong: {e}"})

    def do_POST(self):
        if not self.local():
            return
        try:
            d = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
            if self.path == "/api/preview":
                if JOB["running"]:
                    raise engine.Problem("Wait for the running collection to finish (or Stop it) first.")
                return self.send(200, preview(d))
            if self.path == "/api/start":
                return self.send(200, start(d))
            if self.path == "/api/stop":
                engine.STOP.set(); log("Stopping after the current page..."); return self.send(200, {"ok": True})
            if self.path == "/api/open_folder":
                open_folder(d.get("which")); return self.send(200, {"ok": True})
            if self.path == "/api/pick_folder":
                return self.send(200, {"folder": pick_folder()})
            if self.path == "/api/upload_output":
                f = save_upload(d.get("name"), d.get("b64", ""), WORK)
                return self.send(200, {"name": os.path.basename(f)})
            self.send(404, {"error": "Not found"})
        except engine.Problem as e:
            self.send(400, {"error": str(e)})
        except Exception as e:
            traceback.print_exc(); self.send(500, {"error": f"Something went wrong: {e}"})


def main():
    port = PORT
    for port in range(PORT, PORT + 20):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
            break
        except OSError:
            continue
    else:
        sys.exit("Couldn't start: ports 8765-8784 are all busy.")
    url = f"http://localhost:{port}"
    print(f"\n  eGramSwaraj collector is running at {url}")
    print("  Keep this window open while you use it. Close it (or press Ctrl+C) to quit.\n")
    if "--no-browser" not in sys.argv:
        threading.Timer(1, webbrowser.open, (url,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        engine.STOP.set()
        print("Bye.")


if __name__ == "__main__":
    main()
