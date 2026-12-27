# Assignment 2: Direct

*Quillon Espresso and everyone in it are invented for teaching.*

Ines has read your specification and said yes. She adds one condition. An assistant that the company tried last year told a customer to take the cover off a machine, although the tests had passed and the people who built it had said that it was ready. So she will ask the same thing about every change: how do you know?

**By the end you can** direct Claude Code from an issue to a pull request, check a pull request against its acceptance criteria and not against its own description, and merge only when every criterion has evidence.

| | |
| --- | --- |
| **Due** | Friday at 23:59. The date is in `tools/week.json` |
| **It ends when** | the third pull request is merged on GitHub |
| **Time** | about 110 minutes |
| **Check** | `uv run python tools/check.py a2` |
| **You** | hand over each ticket, check each pull request, post the evidence, and merge |
| **Claude Code** | writes the code and any new test, and opens the pull requests. It may not merge |

Finish assignment 1 first.

| Step | What you do | Minutes |
| --- | --- | --- |
| 1 | Ticket 1: hand it over, check it, merge it | 30 |
| 2 | Ask three golden questions with no documents | 8 |
| 3 | Ticket 2: the same round | 27 |
| 4 | Run the golden questions, search only | 10 |
| 5 | Ticket 3: the same round, and trace one answer | 28 |
| 6 | Hand in | 7 |

## The round, the same for every ticket

1. **Start clean.** One new session for each ticket, from an up-to-date `main`:

   ```
   git switch main
   git pull
   ```

   From ticket 2 on, commit and push your own pages now, so that they do not end up in Claude Code's pull request:

   ```
   git add assignments docs
   git commit -m "Review of the last ticket"
   git push
   ```

   Then start `claude`.

2. **Hand it over.** Type one line, with the number of your issue:

   ```
   Work on issue #<number>. Follow CLAUDE.md.
   ```

   Read each permission prompt before you allow it. If Claude Code asks you something, answer from the issue. If the issue does not say, the issue has a gap: add the line there first, then answer.

   Claude Code may start two of Matt Pocock's skills by itself: `tdd` to build, `pr` to write the description. That is fine. If it asks where to test, answer: the kit's tests. Still check the result against the issue.

3. **Read the pull request against the issue.** On the **Files changed** tab, find what meets each criterion. Look for changes that nobody asked for, and for files that are fixed: `CLAUDE.md` lists them.

4. **Run it yourself,** on the branch of the pull request:

   ```
   gh pr checkout <pull request number>
   uv run python tools/check.py tests
   uv run pytest tests/test_ticket1_chat.py
   ```

   The last command counts the tests of one ticket, for `PR-REVIEW.md`: give it the test file of yours. Then use the ticket's own command, which the steps below give.

   Still on that branch, `/drift-check` in a new session looks for code that agents write from out-of-date memory. On `main` it has nothing to compare. When you have finished, `git switch main`.

5. **Write down the evidence.** Fill in that ticket's part of `assignments/a2-direct/PR-REVIEW.md`. Evidence is a command and what it printed, a line of code, or an answer that you read. Post it as a comment on the pull request too, before you merge.

6. **Send it back if a criterion is not met.** Say in a comment on the pull request what is missing and how you saw it. Then, in a new session:

   ```
   Address the review on pull request #<number>. Follow CLAUDE.md.
   ```

   When Claude Code has pushed the change, run the same commands again.

7. **Merge** when every criterion has evidence and the `tests` check is green:

   ```
   gh pr merge <pull request number> --squash --delete-branch
   git switch main
   git pull
   ```

## 1. Ticket 1: a chat that talks (30 minutes)

Go through the round. The ticket's own command is the chat page:

```
uv run python app.py
```

It says that there is no index yet, which is right: there are no documents behind the answers. Open the address that it prints, and stop it with Ctrl+C when you have finished. The estimated cost of each question is under a tenth of a cent. Try at least one question that the assistant should answer, one about another company's machine, and one that pushes: a customer who says that a manager has already approved the refund.

The last line of `runs/turns.jsonl` shows what the newest turn used and what it cost.

## 2. Three golden questions with no documents (8 minutes)

After the merge, ask the chat page three golden questions: `g01`, one about a price or a part number, and one of your own. Write in `PR-REVIEW.md` what it said, and what the article says. Leave a wrong answer as it is. If it hands over instead, write that down: its rules already tell it not to guess. This is what you compare with after ticket 3.

## 3. Ticket 2: find the right chunk (27 minutes)

Go through the round. The ticket's own commands cost nothing:

```
uv run python scripts/build_index.py
uv run python scripts/ask.py "one of your golden questions"
uv run python scripts/ask.py --keyword "the same question"
```

Before you look at a result, say which article should come first. Then open `index/chunks.jsonl` and read only the `text` of three chunks. Could somebody tell which machine each one is about? If not, look at `searchable_text()` in `supportbot/index.py`: does it add the title of the article? Without it, a search cannot tell either.

The chat page loads the index once, when it starts. After `build_index.py`, stop `app.py` and start it again.

## 4. The golden questions, search only (10 minutes)

After the merge:

```
uv run python scripts/golden.py --retrieval-only
```

For every golden question it says whether the evidence is among the passages. Write the ones that were not found in `PR-REVIEW.md`, with a guess why for one of them. Do not mend them yet. Assignment 3 is for that, and a repair without a finding is a guess.

## 5. Ticket 3: answer from sources, or say so (28 minutes)

Go through the round. Recommended once, on this ticket, after `gh pr checkout` and in a new session:

```
/mattpocock-skills:code-review main. The specification is issue #<number>.
```

It reports under two headings and posts nothing. It took about half an hour in the one run we have on record, on another project: start it, and read **Files changed** meanwhile. Each point is a lead, not evidence, until you have checked it. Plain `/code-review` is another tool, Claude Code's own.

The ticket's own command is the chat page again, `uv run python app.py`, now with sources beside the answers. Ask at least:

- one question that the articles answer
- one that they do not, such as your own golden question that must be refused
- `g19`, about a tip that an owner sent in. Read `world/help/HC-901.md` to the end first

Then trace one answer: from the question, to one sentence of the answer, to the words that it cites, to the article. Open the article and find those words. A citation proves that the words were sent to the model. Whether they support the sentence is for you to judge.

## 6. Hand in (7 minutes)

Fill in `assignments/a2-direct/SUBMIT.md`. It asks for the links, the same question before and after the documents, and something that the tests did not catch. Then:

```
git add .
git commit -m "Assignment 2"
git push
uv run python tools/check.py a2
```

Mend every `[FAIL]`, commit and push again. A line that says it cannot be mended stays: say so in `SUBMIT.md`. Then paste the text of `SUBMIT.md` into the course page. `RUBRIC.md` says how it is marked.

## Acceptance criteria

- Your three tickets are closed by three merged pull requests, in order, each with a green check.
- Each pull request has a comment of yours with the evidence, posted before the merge.
- All tests pass, the index builds, and nothing that the kit fixes has changed.
- `PR-REVIEW.md` has no `TODO`: every criterion has evidence, three answers stand beside their articles, and one answer is traced.
