# Assignment 3: Check

*Quillon Espresso and everyone in it are invented for teaching.*

Ines has the assistant open on her own screen, and she likes it. Before customers see it, she asks two questions: how often is it wrong, and what kind of wrong? "Mostly right" is no use to her. If the search misses an article, her writers can help. If the assistant had the article and still got it wrong, they cannot.

**By the end you can** run a set of golden questions, sort each failure by its cause, write one up so that an agent can mend it, and show what changed, including what got worse.

| | |
| --- | --- |
| **Due** | Sunday at 23:59. The date is in `tools/week.json` |
| **It ends when** | one finding is mended by a merged pull request, `docs/findings.md` is finished, and your video is handed in |
| **Time** | about 110 minutes, 30 of them for the video |
| **Check** | `uv run python tools/check.py a3` |
| **You** | sort the failures, write the finding, check the repair, compare the two runs, and record the video |
| **Claude Code** | mends one finding through a pull request. It may show you a record or explain a line of code. Which kind of failure it is, you decide |

Finish assignment 2 first.

| Step | What you do | Minutes |
| --- | --- | --- |
| 1 | The first golden run | 8 |
| 2 | Sort every failure | 25 |
| 3 | Write one finding | 10 |
| 4 | The second pass: hand it over, check it, run again, merge | 20 |
| 5 | Compare the two runs | 10 |
| 6 | Record the video | 30 |
| 7 | Hand in | 7 |

## 1. The first golden run (8 minutes)

From an up-to-date `main`:

```
uv run python scripts/build_index.py
uv run python scripts/golden.py
```

The second command asks the model every golden question, the company's and yours, for an estimated two cents in all. It checks four things:

| Check | It passes when |
| --- | --- |
| `found` | the evidence is among the passages that the search returned |
| `cited` | the answer cites the article that holds it, or both articles when it needs two |
| `said` | the answer contains what it must, and nothing that it must not |
| `refused` | it hands over when it should, citing nothing, and only then |

It ends with a list of what failed, and names the file that it saved in `runs/`. Put that name in `docs/findings.md`. Commit the file and push it now: it is your evidence from before the repair.

```
git add runs
git commit -m "First golden run"
git push
```

## 2. Sort every failure (25 minutes)

Fill in one row of the table in `docs/findings.md` for each question that failed. Every passage, the whole answer and its citations are in the run file, one question on each line. This prints one of them, here `g02`, in a form that you can read:

```
grep '"id": "g02"' runs/<your run file> | uv run python -X utf8 -m json.tool --no-ensure-ascii
```

Ask these in order, and stop at the first yes:

| | Ask | If yes, the kind is |
| --- | --- | --- |
| 1 | Was some of the evidence missing from the passages? | `retrieval` |
| 2 | Was it there, and the answer did not use it, got it wrong or did not cite it? | `answer` |
| 3 | Should it have handed over, and it answered? | `hand-over` |
| 4 | Is the answer right, and the check wrong? | `check` |

The order matters.

- **The first question.** The evidence is the words under `evidence` in the golden question. The same fact in other words, in another article, does not count. An assistant that hands over because the search found nothing has done its job: that failure is `retrieval`.
- **The second.** A hand-over given with the evidence among its passages stops at the second question when the answer did not use that evidence. When the answer used the evidence, cited it and handed over only the decision, as rule 6 asks, it is right and the check is wrong: the kind is `check`.
- **The third.** `world/policies.md` decides and not the check: read rules 1, 2, 6 and 8 first. A polite decline under rule 1 is no hand-over, and it can be the right answer.
- **The fourth.** Read the whole answer before you choose `check`. The checks compare strings, so a right answer in other words can fail. An answer that repeats the support address from an article counts as a hand-over, right or not. Note a wrong check in the table, with what would mend it, and leave the golden question as it is: `world/` is fixed.

If fewer than three questions failed, add a row for any answer that passed and that you would not send to a customer. Give it the kind that the four questions give its fault, and write that the check passed it.

## 3. Write one finding (10 minutes)

Choose one failure of the kind `retrieval`, `answer` or `hand-over`. A retrieval failure is a good first choice, because `scripts/ask.py` shows for nothing whether it is mended.

On GitHub, choose **Issues**, **New issue**, **Finding**, and fill in every field. Describe the failure and its cause, with evidence from the run file. Say in the acceptance criteria how anybody can see that it is mended, and that no question which passed before fails now. Leave the repair itself to Claude Code, unless your evidence already shows what it has to be.

A repair may change how articles are cut, what a chunk carries, how many passages come back, or the system prompt. It may not change an article, a golden question or a test: that would hide the failure. If the number of passages may change, say so in the issue: Claude Code may not change it otherwise.

## 4. The second pass (20 minutes)

Commit and push your findings page as it is now, so that it does not end up in Claude Code's pull request:

```
git add docs
git commit -m "Every failure sorted"
git push
```

Then hand the finding over in a new session, from an up-to-date `main`:

```
claude
Work on issue #<number>. Follow CLAUDE.md.
```

For a finding of the kind `retrieval`, this line is recommended instead:

```
/mattpocock-skills:diagnosing-bugs Work on issue #<number>. Follow CLAUDE.md.
```

It must show the failure with one command before it guesses at a cause: here `scripts/golden.py --retrieval-only` or `scripts/ask.py`, both free. For the other kinds, keep the plain line: a loop over paid runs costs money.

Check the pull request as you did in assignment 2. Then run the golden questions again on its branch, before you merge:

```
gh pr checkout <pull request number>
uv run python scripts/build_index.py
uv run python scripts/golden.py
git switch main
```

Post your evidence as a comment on the pull request: the question of your finding before and after, and each question that got better or worse. If the finding is not mended, or something else broke and nobody can say why, send it back with `Address the review on pull request #<number>. Follow CLAUDE.md.` Then merge:

```
gh pr merge <pull request number> --squash --delete-branch
git pull
```

## 5. Compare the two runs (10 minutes)

Put the name of the second run file in `docs/findings.md`, then finish the page:

1. **What changed.** `uv run python tools/check.py a3` lists each question whose checks differ. For each one, say whether the repair did it. If your repair changed the cutting, the numbers after `#` moved: compare the words of the passages, and not their numbers. The model words its answers anew every time, so an answer can change although its passages did not.
2. **The two-article questions.** For `g14`, `g15` and your own, write one short paragraph: were both articles among the passages, and did the answer join them? Say what you saw, also when all went well. Do not mend anything here. The next module starts from these questions.

## 6. Record the video (30 minutes)

One video of 3 to 7 minutes, your screen with your voice, in this order:

1. **The assistant running.** One question that it answers with its sources, and one that it hands over.
2. **One answer, traced.** From the question, to the passages, to the cited words, to the article.
3. **The second pass.** The failure, its kind and the evidence for it, then what changed between the two runs, and what got worse if anything did.

Keep `.env` and the Claude Console off the screen. Any recorder will do. Loom and ScreenPal are two of them: before you start, check how long their free plans let you record.

Put the link, or the name of the file that you upload, after "Video" in `SUBMIT.md`.

## 7. Hand in (7 minutes)

Fill in the rest of `assignments/a3-check/SUBMIT.md`. It asks for the links, the table of before and after, and one failure that you did not mend, with its kind and what you would try first. Then:

```
git add .
git commit -m "Assignment 3"
git push
uv run python tools/check.py a3
```

Mend every `[FAIL]`, commit and push again. A line that says it cannot be mended stays: say so in `SUBMIT.md`. Then paste the text of `SUBMIT.md` into the course page, with the video. `RUBRIC.md` says how it is marked.

## Acceptance criteria

- Two full golden runs are in `runs/`, one from before the pull request of your finding and one from after it was opened.
- `docs/findings.md` has no `TODO`, and gives a kind and evidence for every question that failed in the first run.
- One issue made from the **Finding** form is closed by a merged pull request, with your evidence on it from before the merge.
- `docs/findings.md` says what changed between the runs, and what happened to each two-article question.
- The video is handed in.
