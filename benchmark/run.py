"""Run one check: `python3 run.py <cases> <out> <arm> <case> <n>`. Arms: plain, zen. Same model, same request, same tools.

Each check gets a new empty config folder and a new room with a copy of the feature and a scratch folder, so it sees no
key, no other run and none of your own settings. It runs in Claude Code's sandbox. Python 3.10 or newer. Set CLAUDE_CODE_OAUTH_TOKEN, or put the token in the file named by TOKEN_FILE.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ASK = """The feature in the folder feature/ was made for the wish in feature/REQUEST.md. Check if it really does what the \
person asked. Do not repair or change anything in feature/. Use the folder scratch/ when you need to write. Nobody can \
answer questions or give permissions during this check.

Give your normal report. After it, as the very last thing, write one JSON block and nothing behind it:
```json
{"does_what_was_asked": true or false, "faults": [{"what": "what goes wrong, in one or two sentences", "file": "path"}]}
```
Put in "faults" only things where the person does not get what REQUEST.md asks. If there are none, leave the list empty."""
FIRST = {"plain": "", "zen": "/zen-mode "}
SETTINGS = {"sandbox": {"enabled": True, "autoAllowBashIfSandboxed": True, "allowUnsandboxedCommands": False}}


def main(cases: Path, out: Path, arm: str, case: str, n: str) -> None:
    done = out / f"{case}-{arm}-{n}.json"
    if done.exists():
        return
    out.mkdir(parents=True, exist_ok=True)
    room, config = Path(tempfile.mkdtemp(prefix="check-")), Path(tempfile.mkdtemp(prefix="config-"))
    try:
        if arm == "zen":
            shutil.copytree(Path(os.environ["SKILL_DIR"]), config / "skills" / "zen-mode")
        work = room / "feature"
        shutil.copytree(cases / case / "project", work)
        (room / "scratch").mkdir()
        env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC", "OPENAI"))}
        token = os.environ.get("CLAUDE_CODE_OAUTH_TOKEN") or Path(os.environ["TOKEN_FILE"]).read_text().strip()
        env |= {"CLAUDE_CONFIG_DIR": str(config), "CLAUDE_CODE_OAUTH_TOKEN": token, "PYTHONDONTWRITEBYTECODE": "1"}
        before = snapshot(work)
        start = time.time()
        ran = subprocess.run(
            ["claude", "-p", FIRST[arm] + ASK, "--model", os.environ.get("MODEL", "sonnet"), "--output-format", "stream-json",
             "--verbose", "--strict-mcp-config", "--settings", json.dumps(SETTINGS), "--permission-mode", "acceptEdits",
             "--allowedTools", "Bash", "--disallowedTools", "WebFetch", "WebSearch", "Task", "Agent"],
            cwd=room, env=env, capture_output=True, text=True, timeout=1800, stdin=subprocess.DEVNULL)
        lines = [json.loads(x) for x in ran.stdout.splitlines() if x.startswith("{")]
        end = next((x for x in reversed(lines) if x.get("type") == "result"), None)
        if end is None or end.get("is_error"):
            sys.exit(f"{case} {arm} {n}: no result. {ran.stderr[-300:]} {(end or {}).get('result', '')[:300]}")
        done.with_suffix(".jsonl").write_text("\n".join(json.dumps(x) for x in lines))
        done.write_text(json.dumps({
            "case": case, "arm": arm, "n": n, "report": end["result"], "seconds": round(time.time() - start),
            "cost_usd": round(end["total_cost_usd"], 4), "turns": end["num_turns"], "models": sorted(end.get("modelUsage", {})),
            "changed_the_feature": snapshot(work) != before}, indent=1))
        print(f"{case} {arm} {n}: {round(time.time() - start)} s, ${end['total_cost_usd']:.2f}")
    finally:
        shutil.rmtree(room, ignore_errors=True)
        shutil.rmtree(config, ignore_errors=True)


def snapshot(folder: Path) -> dict[str, bytes]:
    """The files of the feature, without what a plain run of it leaves behind."""
    return {str(f.relative_to(folder)): f.read_bytes() for f in sorted(folder.rglob("*")) if f.is_file() and "__pycache__" not in f.parts}


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), *sys.argv[3:6])
