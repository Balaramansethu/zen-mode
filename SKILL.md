---
name: zen-mode
description: Check that a feature does what the person wanted, from the first click to the end result. Follows the real path through every layer and function, sends test data through it, and compares what comes out of each step with what the next step expects and with the goal. The report goes in the chat, in ASD-STE100 style. Use when the user says "zen mode", "go zen mode", "zen check" or /zen-mode <feature>, or asks whether a feature really meets its intent end to end. Not for code style, and not for a general bug hunt.
---

# Zen mode: does the feature reach its goal?

Each function can be correct alone, and the feature can still miss its goal: one step gives a value that the next step
does not expect, or nobody does a thing that was promised. Tests of single functions do not see this. Zen mode does.

Look, do not repair. Change no project code in this mode. Tell the gaps; repair them only when the person asks.

## 1. Write the goal before you read the code

Use the person's own words: this session first, then the ticket or the spec. When they changed their mind, the later
words win. If you read the code first, you will describe what it does and not what it should do.

- **Goal**: one sentence. Who does what, and what do they have at the end?
- **Promises** G1, G2, …: each thing that must be true at the end and that a person can see or measure. Add what must
  *not* happen (files left behind, data changed, a wrong message). Take in each decision that the person made on the way,
  and each place where they got stuck.

If two readings give different results, ask one question. If not, say which reading you use, and go on.

## 2. Find the code

Take the files of the feature from this session. If there are none: the changes that are not committed, then the
branch, then a search. Say which files are in the check. Also read the project's own rules that touch the feature
(CLAUDE.md, docs, decision records). A step that breaks such a rule is a gap, also when it works.

## 3. Draw the path

Start where the person starts: the button, the command, the request. Follow the real calls, not the file names, up to
the end result and back to what the person sees. Each stop is a step. Include:

- each branch up to its own end: yes, no, error, stopped half way. The "no" branch gets the same care as the "yes" branch.
- what happens later: background work, a second run, a reload, a restart
- what the feature remembers: is it still true when the world changes after it?

Then go the other way. A changed function that is on no path is **not reached**. A promise that no step makes true is
**done by nobody**. These two lists find what a walk from the start does not show.

## 4. Fill in a card for each step, before you run it

| Job | Goes in | Must come out | The next step expects |
|---|---|---|---|

"Must come out" comes from the goal and from the next step, never from the code of the step itself. If it comes from
the code, you only prove that the code does what it does.

## 5. Send data through

1. Take one normal case through the whole path. **Give the real output of a step to the next step.** Do not write the
   input of the next step by hand: that hides exactly the fault that you look for.
2. Take one case through each branch.
3. Take the bad cases that can really happen: empty, missing, wrong type, two times, very large, special characters. Also
   take what common tools make by themselves (the default files of a new project).
4. Find each step that can do nothing and still say "success". Give it that case.

Use the project's own test data, or make some. Work in a temporary copy and leave the project as you found it. Never use
production, real customer data, real mail, real payments or a real push. Ask first when a step costs money.

Mark how you know each result:

- **RAN**: you ran it and saw the output.
- **READ**: you only read the code.
- **NOT CHECKED**: say why.

Never write RAN for a thing that you only read. An old test is proof only when you opened it and it checks this very
thing. A green test with a fitting name is not proof.

## 6. Judge each hand-over

Compare what came out with what the next step expects:

- names, types and shape
- meaning and unit (cents or euros, a path from which folder, which time zone)
- empty, missing and error values
- order and time (is it there yet, can it run two times)
- what is dropped, cut or replaced without a word
- words: each sentence that the person sees is an output too. Compare it with what really happened.

Result: **OK**, **WEAK** (works now, but fails for an input that you can name) or **BREAK** (fails now).

Look at each WEAK and BREAK a second time before you report it: is there a guard at another place? Can you make it
happen again? No proof, no gap: then it goes to "Not checked".

## 7. Judge the goal

For each promise: **kept**, **not kept** or **not proven**, and the step that shows it. All steps OK does not mean that
the goal is reached. Read the end result as the person would: do they get what they asked for, and do they understand it?

Verdict, one of four:

- **INTENT MET**: each promise is kept, and the normal case ran from start to end.
- **MET WITH GAPS**: the normal case reaches the goal; at least one hand-over is WEAK, or a side promise is not kept.
- **NOT MET**: the normal case does not reach the goal, or a promise that matters is not kept.
- **NOT PROVEN**: you could not run enough to say it.

## 8. Report

Write the report in the chat. Make a file, a page or another form only when the person asks for it.

1. **Verdict**, with one sentence that says why.
2. **Goal and promises**: `# · promise · result · shown by step`
3. **The path**: `# · step and its job (file:line) · went in · came out · the next step expects · result, RAN or READ`.
   Use the real values from your runs. Put the functions of a big step under it. Give each branch its own lines.
4. **Gaps**, the worst first. For each: what the person notices, the smallest example (this went in, this came out), the
   cause and its place, the smallest repair.
5. **Not reached and not checked**, each with the reason.
6. **Next**: one action.

Write in ASD-STE100 style (Simplified Technical English):

- One idea in each sentence. At most 20 words for an instruction, 25 for a description.
- Active voice. Simple present or simple past.
- One word for one thing, the same word each time. At most three nouns in a row.
- Keep code names, values and messages exactly as they are.
- If the person writes in another language, use that language with the same rules.

Short sentences must not lose content. Before you send, count: each promise, each step, each gap and each thing that you
did not check is in the report. If the report gets long, cut words, not findings.
