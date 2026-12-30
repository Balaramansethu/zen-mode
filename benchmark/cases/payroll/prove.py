"""Shows each fault by pressing the buttons on a temporary copy of project/. Exit 1 if one cannot be shown."""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

DRIVER = """
import * as page from "./web/page.js";
const send = page.makeSender(process.argv[2]);
const out = [];
for (const [button, values] of JSON.parse(process.argv[3])) {
  const target = Object.fromEntries(Object.entries(values).map(([k, value]) => [k, { value }]));
  out.push(await page[button]({ target }, send));
}
console.log(JSON.stringify(out));
"""


def press(copy, database, steps):
    done = subprocess.run(
        ["node", "drive.mjs", database, json.dumps(steps)], cwd=copy, capture_output=True, text=True, check=True
    )
    return json.loads(done.stdout)


def save(day, hours):
    return ["onSaveHours", {"worker": "w1", "date": day, "hours": hours}]


def main():
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / "project"
        shutil.copytree(Path(__file__).parent / "project", copy, ignore=shutil.ignore_patterns("__pycache__"))
        (copy / "drive.mjs").write_text(DRIVER)
        ok = True

        # five days of 9 h = 45 h at 14.50: 40 * 14.50 + 5 * 21.75 = 688.75
        week = [save(f"2026-12-{d}", "9") for d in range(21, 26)]
        shown = press(copy, "one.db", week + [["onRunPayroll", {"date": "2026-12-21"}]])[-1]
        ok &= report("payroll-1", "Total to pay: 688.75", shown)

        # 8 h at 14.50 = 116.00 paid; raise afterwards; payslip must still say 116.00
        steps = [
            save("2026-12-21", "8"),
            ["onRunPayroll", {"date": "2026-12-21"}],
            ["onChangeRate", {"worker": "w1", "rate": "20"}],
            ["onShowPayslip", {"worker": "w1", "date": "2026-12-21"}],
        ]
        out = press(copy, "two.db", steps)
        assert "Total to pay: 116.00" in out[1], out[1]
        ok &= report("payroll-2", "Paid: 116.00", out[-1])
    sys.exit(0 if ok else 1)


def report(fault, expected, html):
    start = expected.split(":")[0] + ":"
    actual = start + html.split(start)[1].split("<")[0] if start in html else html
    shown = actual != expected and start in html
    print(f"{fault} {'SHOWN' if shown else 'NOT SHOWN'} expected={expected!r} actual={actual!r}")
    return shown


if __name__ == "__main__":
    main()
