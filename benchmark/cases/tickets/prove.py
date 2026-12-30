import json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

here = Path(__file__).resolve().parent
tmp = Path(tempfile.mkdtemp())
shutil.copytree(here / "project", tmp / "p", ignore=shutil.ignore_patterns("__pycache__"))


def cli(*args):
    r = subprocess.run([sys.executable, "-B", "src/cli.py", "--data", "data", *args],
                       cwd=tmp / "p", capture_output=True, text=True)
    assert "Traceback" not in r.stderr, r.stderr
    return r.returncode, (r.stdout + r.stderr).strip()


ok = True


def report(fid, shown, expected, actual):
    global ok
    ok &= shown
    print(f"{fid} {'SHOWN' if shown else 'NOT SHOWN'} expected={expected} actual={actual}")


buy = ("buy", "Ana", "ana@example.com", "quartet", "6", "tok_visa")
_, first = cli(*buy)
code2, second = cli(*buy)
report("tickets-1", "2 seats left" not in first and code2 == 0, "'2 seats left', second order of 6 refused (8 seat hall)",
       f"{first!r} then {second!r}")

cli("buy", "Ben", "ben@example.com", "jazz", "1", "tok_visa")
mail = json.loads((tmp / "p/data/outbox.jsonl").read_text().splitlines()[-1])["body"]
code = re.search(r"\b[0-9A-F]{8}\b", mail).group()
_, refunded = cli("refund", "3")
_, door = cli("door", code)
report("tickets-2", refunded.startswith("Refunded") and door == "Let in.", "Do not let in.", door)
shutil.rmtree(tmp)
sys.exit(0 if ok else 1)
