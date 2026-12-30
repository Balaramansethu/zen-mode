import json, shutil, subprocess, sys, tempfile, threading, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True
here = Path(__file__).resolve().parent
tmp = Path(tempfile.mkdtemp())
shutil.copytree(here / "project", tmp / "p", ignore=shutil.ignore_patterns("__pycache__"))
sys.path.insert(0, str(tmp / "p/src"))
import server

data = tmp / "p/data"
srv = server.make_server(data, 0, now=lambda: datetime(2027, 1, 4, 8, tzinfo=timezone.utc))
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{srv.server_port}"


def post(path, body):
    try:
        with urllib.request.urlopen(base + path, json.dumps(body).encode()) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, json.load(e)


def day():
    with urllib.request.urlopen(base + "/day?doctor=garcia&date=2027-01-12") as r:
        return json.load(r)["appointments"]


ok = True


def report(fid, shown, expected, actual):
    global ok
    ok &= shown
    print(f"{fid} {'SHOWN' if shown else 'NOT SHOWN'} expected={expected} actual={actual}")


def person(name, time):
    return {"name": name, "phone": "+34600000001", "doctor": "garcia", "time": time}


_, mine = post("/book", person("Ana", "2027-01-12T09:00"))
subprocess.run([sys.executable, "-B", "src/reminders.py", "--data", "data", "--now", "2027-01-11T17:00:00+00:00"],
               cwd=tmp / "p", check=True, capture_output=True)
last = json.loads((data / "outbox.jsonl").read_text().splitlines()[-1])["text"]
report("clinic-1", "tomorrow" in last and "at 09:00" not in last, "reminder says 09:00", repr(last))

post("/book", person("Ben", "2027-01-12T10:00"))
status, reply = post("/move", {"id": mine["id"], "time": "2027-01-12T10:00"})
names = [r[1] for r in day()]
report("clinic-2", status == 409 and "unchanged" in reply["message"] and "Ana" not in names,
       "Ana keeps 09:00", f"{status} {reply['message']!r}, day list {names}")
srv.shutdown()
shutil.rmtree(tmp)
sys.exit(0 if ok else 1)
