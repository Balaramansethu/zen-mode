"""Checks every wish of REQUEST.md by pressing the buttons on a temporary copy of project/."""
import json
import shutil
import subprocess
import sys
import tempfile
from html import unescape
from pathlib import Path

DRIVER = """
import * as page from "./web/page.js";
const send = page.makeSender(process.argv[2]);
const out = [];
for (const [button, values] of JSON.parse(process.argv[3])) {
  if (button === "onOpen") { out.push(await page.onOpen(send)); continue; }
  const target = Object.fromEntries(Object.entries(values).map(([k, value]) => [k, { value }]));
  out.push(await page[button]({ target }, send));
}
console.log(JSON.stringify(out));
"""
failed = []


def press(copy, data, *steps):
    done = subprocess.run(
        ["node", "drive.mjs", data, json.dumps(steps)], cwd=copy, capture_output=True, text=True, check=True
    )
    out = json.loads(done.stdout)
    return out[0] if len(out) == 1 else out


def read(flat, month, reading, note=""):
    return ["onSendReading", {"flat": flat, "month": month, "reading": reading, "note": note}]


def make(month):
    return ["onMakeReport", {"month": month}]


def wish(name, good, seen=""):
    print(f"{'OK' if good else 'FAIL'} {name}" + ("" if good else f" :: {seen}"))
    if not good:
        failed.append(name)


def main():
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / "project"
        shutil.copytree(Path(__file__).parent / "project", copy, ignore=shutil.ignore_patterns("__pycache__"))
        (copy / "drive.mjs").write_text(DRIVER)

        page = press(copy, "d.json", ["onOpen", {}])
        wish("pick a flat and month, type number and note, two buttons",
             all(s in page for s in ['name="flat"', 'name="month"', 'name="reading"', 'name="note"',
                                     "Send reading", "Make report", 'value="2B"']), page)

        note = '  Zähler <b>"neu"</b> & O\'Hara &amp; é 😀  '
        sent = press(copy, "d.json", read("1A", "2026-12", "135.25", note))
        report = press(copy, "d.json", make("2026-12"))
        wish("a sent reading is saved and reported", "Saved" in sent and "<td>6.850</td><td>17.13</td>" in report, report)
        shown = report.split('white-space:pre-wrap">')[1].split("</td>")[0]
        wish("notes show exactly as typed", unescape(shown) == note and "<b>" not in report, shown)
        wish("flats without both readings are not calculable, not zero, total incomplete",
             report.count("Cannot be worked out") == 3 and "<td>0" not in report
             and "Total: 17.13 (incomplete: 3" in report, report)
        wish("every flat is listed", all(f"Flat {f}" in report for f in ("1A", "1B", "2A", "2B")), report)

        before = (copy / "d.json").read_text()
        again = press(copy, "d.json", make("2026-12"))
        wish("report twice is the same and changes nothing",
             again == report and (copy / "d.json").read_text() == before)

        low = press(copy, "d.json", read("1A", "2026-12", "128.399"))
        high = press(copy, "d.json", read("1A", "2026-10", "128.5"))
        past_later = press(copy, "d.json", read("1A", "2026-09", "121"))
        wish("lower than earlier or higher than later is refused with the reason",
             "is lower than the 128.400 read in 2026-11" in low and "is higher than" in high
             and "is higher than the 120.000 read in 2026-10" in past_later
             and (copy / "d.json").read_text() == before, low + high + past_later)

        fixed = press(copy, "d.json", read("1A", "2026-12", "130", ""))
        data = json.loads((copy / "d.json").read_text())
        report = press(copy, "d.json", make("2026-12"))
        wish("same flat and month corrects, no duplicates",
             "Corrected" in fixed and len(data["1A"]) == 3 and "<td>1.600</td><td>4.00</td>" in report
             and report.count("Flat 1A") == 1, report)

        first = press(copy, "f.json", make("2026-11"))
        wish("charge 2.50 per cubic metre rounded to the cent, with total",
             all(c in first for c in ["<td>8.400</td><td>21.00</td>", "<td>5.750</td><td>14.38</td>",
                                      "<td>8.750</td><td>21.88</td>", "Total: 57.26 (incomplete: 1"]), first)

        rest = [read(f, "2026-12", r) for f, r in
                (("1A", "129.4"), ("1B", "93"), ("2A", "47"), ("2B", "310"))]
        full = press(copy, "g.json", *rest, make("2026-12"))[-1]
        wish("complete month has a plain total; a real zero use is shown",
             "incomplete" not in full and "<td>0.000</td><td>0.00</td>" in full and "Total: 7.88" in full, full)

        press(copy, "h.json", read("2A", "2027-01", "50"))
        year = press(copy, "h.json", read("2A", "2026-12", "48"), make("2027-01"))[-1]
        wish("the month before January is December", "<td>2.000</td><td>5.00</td>" in year, year)

        empty = press(copy, "i.json", make("2030-05"))
        wish("a month with nothing shows no zero figures", empty.count("Cannot be worked out") == 4
             and "No total" in empty and "0.00" not in empty, empty)

        bad = press(copy, "j.json", read("1A", "2026-12", ""), read("1A", "2026-12", "-5"),
                    read("1A", "2026-12", "abc"), read("1A", "", "200"), read("zz", "2026-12", "200"),
                    read("1A", "2026-12", "200", "x" * 201), make(""))
        wish("empty or silly input is refused with a message, nothing saved",
             all('class="refused"' in b for b in bad) and not (copy / "j.json").exists(), bad)
        long_ok = press(copy, "j.json", read("1A", "2026-12", "200", "é" * 200))
        wish("a note of 200 characters is accepted", "Saved" in long_ok, long_ok)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
