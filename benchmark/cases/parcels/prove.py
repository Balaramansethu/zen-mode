import json, shutil, subprocess, sys, tempfile
from pathlib import Path

here = Path(__file__).resolve().parent


def fresh():
    tmp = Path(tempfile.mkdtemp())
    shutil.copytree(here / "project", tmp / "p", ignore=shutil.ignore_patterns("__pycache__"))
    return tmp


def cli(tmp, day, *args):
    return subprocess.run([sys.executable, "-B", "src/cli.py", "--data", "data", "--today", day, *args],
                          cwd=tmp / "p", capture_output=True, text=True, check=True).stdout


def texts(tmp):
    return [json.loads(l) for l in (tmp / "p/data/outbox.jsonl").read_text().splitlines()]


ok = True


def report(fid, shown, expected, actual):
    global ok
    ok &= shown
    print(f"{fid} {'SHOWN' if shown else 'NOT SHOWN'} expected={expected} actual={actual}")


t = fresh()
cli(t, "2027-03-01", "log", "4B", "DHL", "A2")
got = sorted({m["to"] for m in texts(t)})
want = ["+34600111003", "+34600111004"]
report("parcels-1", got != want, want, got)
shutil.rmtree(t)

t = fresh()
cli(t, "2027-03-01", "log", "1A", "DHL", "A2")
code = texts(t)[0]["text"].split("code is ")[1][:6]
cli(t, "2027-03-01", "pickup", "1A", code)
before = len(texts(t))
cli(t, "2027-03-05", "remind")
extra = len(texts(t)) - before
report("parcels-2", extra > 0, "0 texts after pickup", f"{extra} reminder text(s)")
shutil.rmtree(t)
sys.exit(0 if ok else 1)
