<p align="center"><img src="images/logo.png" width="640" alt="An orange cat in a robe meditates in lotus pose. A galaxy glows above its head and screens float around it. One of them says: analyze, perceive, reframe, solve, ship."></p>

<h1 align="center">zen mode</h1>

<p align="center"><b>every function is right. the feature is still wrong.</b><br>a Claude Code skill that starts from your goal and follows your code, function by function, to the end.</p>

## the problem

you ask the model: *wait 5 seconds, then retry.* it writes two functions and two tests. all green.

![You ask: wait 5 seconds, then retry. Function 1, getDelay, gives 5 and its test passes. Function 2, sleep, waits 5 and its test passes. But the retry comes after 0.005 seconds. 2 of 2 tests pass, and the feature is wrong.](images/1-the-problem.gif)

it waits 5 **milli**seconds. nothing told you.

## why you miss it

you check function by function. with edge cases. all fine.

![Function 1 with edge cases is fine. Function 2 with edge cases is fine. The bug is in the gap between them: function 1 gives seconds, function 2 wants milliseconds. Each function has a test, the gap has none.](images/2-the-gap.gif)

the bug is not *in* a function. it is in the gap between two of them. `5` what?

## what zen mode does

![Zen mode starts from the goal: wait 5 seconds, then retry. It follows the value from function to function and asks at each hand-over if it fits. Function 1 gives seconds, function 2 wants milliseconds. At the end it compares: 0.005 seconds is not 5 seconds. It shows the smallest fix, sleep of delay times 1000. After the fix the goal is reached.](images/3-zen-mode.gif)

1. **starts from your goal.** it writes down what you asked for *before* it reads the code.
2. **follows the value.** function by function, and it really runs them.
3. **stops at each gap.** what comes out here? what does the next one expect?
4. **looks at the end.** is this what you asked for?

then you get a short report: what is kept, what is not, the smallest fix, and what it did not check. it does not touch your code until you say "fix it".

## more gaps like this

| function 1 | function 2 | what you get |
|---|---|---|
| `save()` writes `config.json` | `load()` reads `settings.json` | it forgets everything |
| `login()` stores `user_id` | `isLoggedIn()` reads `userId` | nobody is ever logged in |
| `getRows()` returns page 1 | `exportAll()` writes what it gets | "all" means 50 |
| `upload()` returns `false` when it fails | `finish()` never looks | "done!" it is not |

each one passes its own test.

## pick your brain

| brain | what you tell the model |
|---|---|
| small | "tests pass, ship it" |
| big | "check the edge cases" |
| glowing | "does it really do what i asked?" |
| **galaxy** | **"go zen mode"** |

## install

one file. no dependencies. no config. no dashboard.

```bash
mkdir -p ~/.claude/skills/zen-mode && cp SKILL.md ~/.claude/skills/zen-mode/
```

## use

build something. before you ship it, say:

```
go zen mode
```

or point at it: `/zen-mode the password reset`

## licence

MIT. take it. go beyond.
