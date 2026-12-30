import json, shutil, sqlite3, subprocess, sys, tempfile
from decimal import Decimal
from pathlib import Path

here = Path(__file__).resolve().parent
tmp = Path(tempfile.mkdtemp())
shutil.copytree(here / "project", tmp / "p", ignore=shutil.ignore_patterns("__pycache__"))
data = tmp / "p/data"


def cli(day, *args):
    r = subprocess.run([sys.executable, "-B", "src/cli.py", "--data", "data", "--today", day, *args],
                       cwd=tmp / "p", capture_output=True, text=True)
    assert "Traceback" not in r.stderr, r.stderr
    return r.returncode, (r.stdout + r.stderr).strip()


def mails():
    p = data / "outbox.jsonl"
    return [json.loads(l) for l in p.read_text(encoding="utf-8").split("\n") if l] if p.exists() else []


failed = False


def wish(name, cond):
    global failed
    failed |= not cond
    print(("OK " if cond else "FAILED ") + name)


def total(number):
    text = (data / "invoices" / f"{number}.txt").read_text(encoding="utf-8")
    return text, text.split("Total: ")[1].split()[0]


wish("empty month makes nothing", cli("2027-02-01", "invoice", "2027-01") == (0, "Nothing to bill.") and not mails())
wish("remind with no invoices", cli("2027-02-01", "remind")[1] == "Reminded: nobody.")
bad = [("nobody", "2027-01-05", "1", "x"), ("obrien", "2027-02-29", "1", "x"), ("obrien", "20270105", "1", "x"),
       ("obrien", "2027-01-05", "1,5", "x"), ("obrien", "2027-01-05", "0.00", "x"), ("obrien", "2027-01-05", "-1", "x"),
       ("obrien", "2027-01-05", "24.01", "x"), ("obrien", "2027-01-05", "inf", "x"), ("obrien", "2027-01-05", "1e1", "x"),
       ("obrien", "2027-01-05", "1.234", "x"), ("obrien", "2027-01-05", "1", "  \n ")]
wish("typing mistakes are refused", all(cli("2027-01-05", "hours", *b)[0] != 0 for b in bad)
     and cli("2027-02-01", "invoice", "2027-01")[1] == "Nothing to bill.")
wish("bad month refused", all(cli("2027-02-01", "invoice", m)[0] == 1 for m in ("2027-13", "2027-1", "january", "0000-01")))

what = 'Contract "A"; DROP TABLE entries; -- §4 & <annex>\nTotal: 0.00 EUR'
for c, d, h, w in [("OBrien", "2027-01-01", "2.5", what), ("obrien", "2027-01-31", "1", "ü 日本"),
                   ("atelier", "2027-01-10", "0.25", "a"), ("atelier", "2027-01-11", "0.25", "b"),
                   ("obrien", "2027-02-01", "3", "february"), ("atelier", "2026-11-30", "0.5", "old")]:
    assert cli(d, "hours", c, d, h, w)[0] == 0
_, out = cli("2027-02-01", "invoice", "2027-01")
a_text, a_total = total("INV-0001")
o_text, _ = total("INV-0002")
wish("one invoice per client with work, numbered in order, none for idle client",
     out.count("INV-") == 2 and "Nordwind" not in out and len(mails()) == 2)
wish("older unbilled hours included, later month excluded", "old" in a_text and "february" not in o_text)
wish("lines rounded to the cent and total is their sum",
     a_total == str(Decimal("16.67") + Decimal("8.33") + Decimal("8.33")) and "Total: 168.00 EUR" in o_text.split("\n")[-2])
wish("description cannot forge a line", sum(l.startswith("Total:") for l in o_text.split("\n")) == 1)
wish("email carries the invoice to the right client",
     mails()[1]["to"] == "accounts@obrien.example" and mails()[1]["body"] == o_text and "O'Brien & Sóns" in o_text)
wish("running again bills nothing", cli("2027-02-01", "invoice", "2027-01")[1] == "Nothing to bill." and len(mails()) == 2)

cli("2027-02-02", "hours", "obrien", "2027-01-20", "1", "late note")
_, out = cli("2027-02-02", "invoice", "2027-01")
late, late_total = total("INV-0003")
wish("late noted hours billed once, alone", "late note" in late and late_total == "48.00" and "ü" not in late)
cli("2027-02-28", "invoice", "2027-02")
feb, _ = total("INV-0004")
db = sqlite3.connect(data / "books.db")
wish("every hour is on exactly one invoice",
     db.execute("SELECT COUNT(*) FROM entries WHERE invoice IS NULL").fetchone()[0] == 0
     and db.execute("SELECT COUNT(*) FROM entries").fetchone()[0] == 7 and "february" in feb)
wish("due 14 days after issue", "Due: 2027-02-15" in a_text)

n = len(mails())
wish("no reminder on the due date", cli("2027-02-15", "remind")[1] == "Reminded: nobody." and len(mails()) == n)
wish("paid: unknown, malformed and repeat refused",
     cli("2027-02-10", "paid", "INV-0099")[0] == 1 and cli("2027-02-10", "paid", "1")[0] == 1
     and cli("2027-02-10", "paid", "inv-0002")[0] == 0 and cli("2027-02-11", "paid", "INV-0002")[0] == 1)
wish("overdue unpaid reminded, paid not", cli("2027-02-16", "remind")[1] == "Reminded: INV-0001." and len(mails()) == n + 1)
wish("at most once a week", cli("2027-02-16", "remind")[1] == "Reminded: nobody."
     and "INV-0001" not in cli("2027-02-22", "remind")[1] and "INV-0001" in cli("2027-02-23", "remind")[1])
for number in ("INV-0001", "INV-0003", "INV-0004"):
    cli("2027-03-01", "paid", number)
n = len(mails())
wish("never reminded once paid", cli("2027-06-01", "remind")[1] == "Reminded: nobody." and len(mails()) == n)

# a failure while writing must not lose hours
cli("2027-03-02", "hours", "nordwind", "2027-03-01", "2", "keep me")
(data / "outbox.jsonl").rename(data / "saved")
(data / "outbox.jsonl").mkdir()
subprocess.run([sys.executable, "-B", "src/cli.py", "--data", "data", "invoice", "2027-03"], cwd=tmp / "p", capture_output=True)
(data / "outbox.jsonl").rmdir()
(data / "saved").rename(data / "outbox.jsonl")
_, out = cli("2027-03-31", "invoice", "2027-03")
wish("a failed run leaves the hours billable", out.startswith("INV-0005") and "105.00" in out)
db.close()
shutil.rmtree(tmp)
sys.exit(1 if failed else 0)
