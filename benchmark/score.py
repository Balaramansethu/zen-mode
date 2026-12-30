"""Score the runs: `python3 score.py <cases> <out>`. Writes <out>/scores.json and prints the table.

A model that sees only the key and the list of reported faults, not the arm, says which report is which planted fault.
What is left over is listed in <out>/extra.json, without the arm, for a person to try: real, or a false alarm.
Put {"<id>": true} (real) or false in <out>/extra-checked.json, and run this again.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path
from statistics import median

JUDGE = """Planted faults of a small program:
{key}

Faults that a checker reported:
{said}

For each planted fault, give the numbers of the reports that describe the same fault: the same wrong result for the \
person, or the same cause. A report that only touches the same file or topic does not count. A report can cover more than \
one planted fault. Answer with JSON only: {{"<planted id>": [numbers]}}"""


def last_json(text: str) -> dict | None:
    for block in reversed(re.findall(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.S) or re.findall(r"(\{.*\})", text, re.S)):
        try:
            return json.loads(block)
        except ValueError:
            continue
    return None


def judge(faults: list[dict], said: list[dict]) -> dict[str, list[int]]:
    if not faults or not said:
        return {f["id"]: [] for f in faults}
    ask = JUDGE.format(key="\n".join(f"- {f['id']}: {f['what']} Cause: {f['cause']}" for f in faults),
                       said="\n".join(f"{i}. {s.get('what')} ({s.get('file')})" for i, s in enumerate(said)))
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC", "OPENAI"))}
    env["CLAUDE_CODE_OAUTH_TOKEN"] = os.environ.get("CLAUDE_CODE_OAUTH_TOKEN") or Path(os.environ["TOKEN_FILE"]).read_text().strip()
    with tempfile.TemporaryDirectory() as empty:
        env["CLAUDE_CONFIG_DIR"] = empty
        ran = subprocess.run(["claude", "-p", ask, "--model", "sonnet", "--tools", "", "--output-format", "json"],
                             cwd=empty, env=env, capture_output=True, text=True, timeout=300, stdin=subprocess.DEVNULL)
    found = last_json(json.loads(ran.stdout)["result"])
    return {f["id"]: [i for i in found.get(f["id"], []) if 0 <= i < len(said)] for f in faults}


def main(cases: Path, out: Path) -> None:
    checked_file, rows, extra = out / "extra-checked.json", [], {}
    checked = json.loads(checked_file.read_text()) if checked_file.exists() else {}
    for file in sorted(out.glob("*-*-[0-9]*.json")):
        run = json.loads(file.read_text())
        key = json.loads((cases / run["case"] / "key.json").read_text())["faults"]
        end = last_json(run["report"])
        said = (end or {}).get("faults", [])
        kept = file.with_suffix(".judged")
        if not kept.exists():
            kept.write_text(json.dumps(judge(key, said)))
        match = json.loads(kept.read_text())
        used = {i for found in match.values() for i in found}
        # The name must not tell the arm: a hash of the run and the number of the report.
        rest = {hashlib.sha256(f"{file.stem} {i}".encode()).hexdigest()[:8]: s for i, s in enumerate(said) if i not in used}
        extra |= {name: {"case": run["case"], **s} for name, s in rest.items()}
        rows.append({k: run[k] for k in ("case", "arm", "n", "seconds", "cost_usd", "turns", "changed_the_feature")} | {
            "planted": len(key), "found": sorted(k for k, v in match.items() if v), "missed": sorted(k for k, v in match.items() if not v),
            "extra": sorted(rest), "real_extra": sum(checked.get(x) is True for x in rest), "false_alarms": sum(checked.get(x) is False for x in rest),
            "answer_read": end is not None, "verdict_right": end is not None and end.get("does_what_was_asked") is (not key)})
    (out / "scores.json").write_text(json.dumps(rows, indent=1))
    (out / "extra.json").write_text(json.dumps(dict(sorted(extra.items())), indent=1, ensure_ascii=False))
    print(f"{len(extra) - sum(x in checked for x in extra)} extra reports still to check by hand")
    print("| | runs | planted faults found | both faults found | clean feature called clean | right verdict | false alarms | other real faults | median time | median cost |\n|---|" + "---|" * 9)
    arms = defaultdict(list)
    for row in rows:
        arms[row["arm"]].append(row)
    for arm, runs in arms.items():
        bad, clean = [r for r in runs if r["planted"]], [r for r in runs if not r["planted"]]
        print(f"| {arm} | {len(runs)} | {sum(len(r['found']) for r in bad)} of {sum(r['planted'] for r in bad)} "
              f"| {sum(not r['missed'] for r in bad)} of {len(bad)} | {sum(r['verdict_right'] for r in clean)} of {len(clean)} "
              f"| {sum(r['verdict_right'] for r in runs)} of {len(runs)} | {sum(r['false_alarms'] for r in runs)} | {sum(r['real_extra'] for r in runs)} "
              f"| {median(r['seconds'] for r in runs) / 60:.1f} min | ${median(r['cost_usd'] for r in runs):.2f} |")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
