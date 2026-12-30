# The benchmark

**Question:** does zen mode find more faults between the steps of a feature than a plain request to the same model?

## Set-up

- **Ten small made-up features** in `cases/` (Python, JavaScript, or both; 236 to about 350 lines). Each has a `REQUEST.md`
  in the words of a person who does not write code, the program, seed data and green unit tests.
- **Seven have two hidden faults each**, 14 in all. Each function does what its comment and its test say; the fault is
  between the steps. **Three have none**: invoices, gallery, meters.
- `key.json` holds the answers. `prove.py` or `prove.mjs` shows each fault with the real program, or shows that each wish of a
  clean feature is kept.
- **Both ways get the same request**, the same tools and the same model. Zen mode only adds `/zen-mode` in front. The text is
  `ASK` in `run.py`.
- **Each check starts empty**: a new folder with a copy of the feature, no key, no personal settings, in Claude Code's
  sandbox.
- **Score:** a model that sees the key and the list of reported faults, but not which way it was, matches them (`score.py`).

## Result

| Model | Way | Hidden faults found | Both faults of a feature found | False alarms | Median time | Median cost |
|---|---|---|---|---|---|---|
| Claude Sonnet 5 | plain request | 36 of 42 | 15 of 21 | 0 | 1.3 min | $0.50 |
| Claude Sonnet 5 | zen mode | 38 of 42 | 17 of 21 | 0 | 2.2 min | $0.65 |
| Claude Haiku 4.5 | plain request | 32 of 42 | 11 of 21 | 0 | 2.2 min | $0.25 |
| Claude Haiku 4.5 | zen mode | 36 of 42 | 15 of 21 | 0 | 2.9 min | $0.29 |

- Zen mode found 74 of 84, the plain request 68 of 84. **A difference this small can be chance** (Fisher's exact test,
  p = 0.29).
- It takes longer and costs more: about 70% more time with Sonnet, 30% with Haiku.
- What zen mode adds is the report: each promise with its result, each step with its real values, and what was not checked. All
  30 Sonnet reports and 26 of 30 Haiku reports say what was not checked. None of the 60 plain reports does.

## Result for each fault

How many of three checks found it.

| Fault | Shows in | Sonnet plain | Sonnet zen | Haiku plain | Haiku zen |
|---|---|---|---|---|---|
| booking: the customer's note never arrives | normal use | 3 | 3 | 3 | 3 |
| booking: a cancelled time cannot be booked again | a branch | 3 | 3 | 1 | 2 |
| clinic: the reminder gives the wrong hour (UTC) | normal use | 1 | 2 | 3 | 2 |
| clinic: a failed move deletes the old appointment and says "unchanged" | a branch | 3 | 3 | 3 | 3 |
| coupons: the amount paid is not the amount shown | normal use | 3 | 3 | 3 | 3 |
| coupons: a code works again in other capitals | unusual input | 2 | 2 | 0 | 0 |
| library: the page shows an old number of copies | normal use | 3 | 3 | 3 | 3 |
| library: a "kept" copy can be borrowed by anyone | later | 3 | 3 | 1 | 2 |
| parcels: only one person of a flat gets the text | normal use | 3 | 3 | 1 | 3 |
| parcels: reminders go on after the pickup | later | 3 | 3 | 3 | 3 |
| payroll: overtime is never paid | normal use | 2 | 2 | 3 | 3 |
| payroll: an old payslip changes after a raise | later | 3 | 3 | 3 | 3 |
| tickets: "seats left" counts orders, not seats | normal use | 1 | 2 | 2 | 3 |
| tickets: a refunded code still opens the door | later | 3 | 3 | 3 | 3 |
| **All** | | **36 of 42** | **38 of 42** | **32 of 42** | **36 of 42** |

No check reported a fault that is not there, and each of the 18 clean checks in each way was called clean. The reports are
in `results/`.

## Limits

- **The features are small.** One person can read one in ten minutes, and a good model reads all of it. In a real project
  with many files the result can be different, for better or worse. We did not measure that.
- **Three rounds and 14 faults are few.** The total difference (74 against 68 of 84) can be chance, p = 0.29. The checks of
  one fault are also not independent of each other.
- **AI wrote the features and the faults** (Claude Sonnet), and a second Claude model reviewed them against the requests. One of the
  writers had seen a two-line description of zen mode, not the skill. Before the runs, the review removed one fault that was
  not planned and made two unclear points clear.
- **The plain request is a good one.** It names the request and asks for the comparison. A shorter "is this OK?" can do worse.
  We did not measure that.
- **Early runs were thrown away** before the count started, because the runner blocked some steps. All runs after the repair
  count.
- **Four of the 60 Haiku checks wrote data into the feature's own folder** (two in each way), although they were told not to.
  None of the 60 Sonnet checks did.
- **Haiku follows the report format only loosely**: 28 of 30 reports give one of the four verdicts.
- Time was measured with four to seven checks at once on one laptop. The cost is what Claude Code reports.
- Claude models only.

## Run it again

You need Claude Code, Python 3.12, Node 24 or newer, and a login token from `claude setup-token`. It uses your own quota:
one round of twenty checks cost about $11 with Sonnet and $6 with Haiku at list prices.

```bash
export CLAUDE_CODE_OAUTH_TOKEN=...   # or TOKEN_FILE=<file with the token>
export SKILL_DIR=<folder that holds only SKILL.md>
bash all.sh cases runs/sonnet sonnet 1 2 3
python3 score.py cases runs/sonnet
```

`python3 score.py cases results/sonnet` prints the table above from the stored reports, without a model.
