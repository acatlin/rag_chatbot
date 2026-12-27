# A support assistant for Quillon Espresso

*Quillon Espresso, its machines, its customers and everyone who works there are invented for teaching.*

Quillon Espresso makes home espresso machines. Its help centre has 48 articles, and customers seldom find the right one. You build a chatbot that answers from those articles, shows where each answer came from, and passes a question to a person when the articles do not have the answer.

This kit is that chatbot with its working parts left out. The articles, the tests and the scripts are finished. You decide what the assistant must do and write it down, Claude Code writes the code, and you check it before you merge it. You write no code.

The parts come in three tickets, because you can check each one before the next relies on it:

1. **A chat that talks.** No documents yet, so you see what a model says when it has no source.
2. **Find the right chunk.** Search only. No model is called, so you can look at every hit and every miss for nothing.
3. **Answer from sources, or say so.** The two joined, with the sources beside the chat.

When an answer is wrong at the end of the week, that split tells you where to look.

## What you need first

From the course's first week: git, the GitHub command line (`gh`, signed in), Claude Code signed in with your plan, and an API key from an account with a spend limit. On Windows, type every command in Git Bash.

Also Matt Pocock's skills, from the same week: `claude plugin list` shows `mattpocock-skills` as enabled. If not, run `claude plugin install mattpocock-skills@claude-plugins-official`. Their set-up came with this kit, in `docs/agents/`, so nobody runs their setup skill here. Always type the prefix, as in `/mattpocock-skills:grill-me`.

## Set up once (about 15 minutes)

1. **Install uv.** It installs Python 3.12 and every package this kit needs, in the versions that were tested. On Windows:

   ```
   winget install --id=astral-sh.uv -e
   ```

   On macOS:

   ```
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

   Then open a new terminal, where `uv --version` prints a number.

2. **Unpack the kit.** Rename the folder `rag-kit` that comes out of it to `quillon-rag-bot`. The right folder has this `README.md` in it: Windows may put it inside a second folder of the same name. Keep the path short, and keep it out of OneDrive, iCloud and Dropbox: they hold on to files while they copy them, and long paths fail on Windows. `~/dev/quillon-rag-bot` is a good place.

3. **Make it your repository.** From inside that folder:

   ```
   git init -b main
   git add .
   git commit -m "The starter kit"
   gh repo create quillon-rag-bot --public --source . --push
   ```

   On GitHub, the **Actions** tab shows the `tests` check. It turns green although nothing is built, because it leaves out the tickets that are not started.

4. **Install the packages.** About 280 MB, into the folder `.venv` inside the kit:

   ```
   uv sync
   ```

   There is nothing else to download. The model that turns text into numbers for the search is in the kit already: `models/blink-8M/`, 31 MB, under the MIT licence.

5. **Add your key.** Copy the pattern, then open `.env` in an editor and paste your key after `ANTHROPIC_API_KEY=`. Leave the other two lines as they are. Never paste the key on a command line or into a chat.

   ```
   cp .env.example .env
   git check-ignore .env
   ```

   The second command prints `.env`, which means that git leaves the file out. Use it whenever you want to be sure: it does not open the file. `.claude/settings.json` stops Claude Code's file tools from opening it. A script, or a search through the whole folder, still could.

6. **Check it.**

   ```
   uv run pytest tests/test_kit.py
   ```

   The last line says `21 passed`. The first start is slow and prints nothing, for a minute or more: Python is getting thousands of files ready, once. Let it run.

The tests of the three tickets fail until each ticket is built, so a plain `uv run pytest` is red until the end of assignment 2. That is what they are for.

## The commands, and what they cost

Run them from the top folder. `uv run` in front means that you never have to activate anything.

| Command | What it does | Works after | Cost |
| --- | --- | --- | --- |
| `uv run python scripts/one_turn.py "your question"` | Asks the model one question with no documents, and shows everything that comes back. Saves it in `runs/one-turn.txt` | set-up | under a tenth of a cent |
| `uv run pytest tests/test_ticket1_chat.py` | Runs the tests of one ticket | set-up | nothing |
| `uv run python tools/check.py tests` | Runs what GitHub runs on a pull request | set-up | nothing |
| `uv run python app.py` | Starts the chat page. Open the address that it prints, such as `http://127.0.0.1:7860`. Ctrl+C stops it | ticket 1 | under a tenth of a cent for each question |
| `uv run python scripts/build_index.py` | Cuts the articles into chunks and builds the index. Run it again whenever that code changes, then stop `app.py` and start it again: the chat page loads the index once, when it starts | ticket 2 | nothing |
| `uv run python scripts/ask.py "your question"` | Shows the passages that the search finds, with their scores. `--keyword` searches by words instead | ticket 2 | nothing |
| `uv run python scripts/golden.py --retrieval-only` | Checks, for every golden question, whether the search finds the evidence | ticket 2 | nothing |
| `uv run python scripts/golden.py` | The full golden run: also asks the model every question, and checks the answers. Saves it in `runs/` | ticket 3 | about two cents |
| `uv run python tools/check.py a1` | Checks assignment 1. The same for `a2` and `a3` | set-up | nothing |

The costs are estimates, from the prices of 27 December 2026 and one run of the finished chatbot on that day. The whole week should cost well under one dollar. The real figure of every turn of the chatbot is in `runs/turns.jsonl`, and `one_turn.py` prints its own.

## The three assignments

| | Assignment | Due at 23:59 | It ends when | Time, about |
| --- | --- | --- | --- | --- |
| 1 | `assignments/a1-specify/` | Wednesday | your specification, six golden questions and three tickets are in | 70 minutes |
| 2 | `assignments/a2-direct/` | Friday | the third pull request is merged | 110 minutes |
| 3 | `assignments/a3-check/` | Sunday | one failure is mended and the rest are sorted, and your video is handed in | 110 minutes |

The dates are in `tools/week.json`, and the check prints them. Do the assignments in order: each needs the one before it. Finishing early is fine.

`tools/check.py` prints one line for each thing it looks at. Mend every `[FAIL]`. A line that says it cannot be mended stays: say so in `SUBMIT.md`. Read each `[NOTE]`: it does not stop you handing in. It cannot tell whether your work is good. A person marks that, against the `RUBRIC.md` of each assignment.

## The two lines you type to Claude Code

Start `claude` in the top folder, in a new session for each issue, and type one of these with the real number:

```
Work on issue #<number>. Follow CLAUDE.md.
Address the review on pull request #<number>. Follow CLAUDE.md.
```

Code reaches `main` only through a pull request that you have checked. Your own pages (the specification, the questions, the findings and the hand-ins) you commit to `main` yourself.

`CLAUDE.md` tells Claude Code how to work here. Read it too. Two skills come with the kit: `/tutor` teaches a concept by asking you questions, and `/drift-check` looks through a branch for code that agents write from out-of-date memory. The assignments also name some of Matt Pocock's skills, at the steps where they fit. They are recommended, and nothing that is marked needs them.

## How to write a golden question

`golden/my-questions.jsonl` holds one question on each line, in curly brackets. It starts with a worked example, `m00`. Yours are `m01`, `m02` and so on. `world/README.md` explains every field. Four things go wrong most often:

- The file cannot hold comments, and each question stays on one line.
- Evidence is copied from the article, character for character. For a row of a table, copy the whole row with its `|` marks.
- A `\` in a pattern is written twice: `"\\d+"`.
- A question that must be refused has `"sources": []`, `"evidence": []` and `"must_refuse": true`.

`uv run python tools/check.py a1` names the question and the field that is wrong.

## Where things are

| Path | What it holds |
| --- | --- |
| `world/` | The company: its policy, its 48 articles and its twenty golden questions |
| `docs/` | Your specification and your findings. `docs/agents/` came with the kit, for Matt Pocock's skills: leave it as it is |
| `golden/my-questions.jsonl` | Your golden questions |
| `supportbot/` | The chatbot. A part that is not built yet says `NotImplementedError` and names its ticket |
| `app.py` | The chat page |
| `scripts/` | The commands above |
| `tests/` | What each ticket has to do. They never call the model |
| `index/` | The chunks and their numbers, once ticket 2 is built. Git ignores it |
| `runs/` | The record of every turn and every golden run |
| `assignments/` | The three assignments, with how each is marked and what you hand in |
| `tools/` | The hand-in check and the due dates |

## When something fails

| What you see | What to do |
| --- | --- |
| `uv: command not found` | Open a new terminal. The old one does not know that uv is there |
| Nothing at all, for a minute or more | Wait. The first start is slow and silent |
| `Filename too long`, or `Access is denied` during `uv sync` | Move the folder to a short path outside OneDrive, delete `.venv` and run `uv sync` again |
| `When localhost is not accessible, a shareable link must be created. Please set share=True` | Run it again. Never set `share=True`: that puts your page, and your API credit, on a public address |
| `No API key` | Set-up step 5 |
| `authentication_error`, 401 | The key in `.env` is mistyped, revoked or past its end date. Put a working one there |
| `billing_error`, 402 | Something is wrong with your billing. Check your payment details in the Claude Console |
| A 400 that names a spend limit | That limit is reached. The Claude Console shows which |
| `rate_limit_error`, 429 | Your account has asked for too much in a short time. Wait a minute and try again. If the message says that you have reached your usage limits, the account is at the monthly spend cap of its usage tier, and waiting a minute does not help |
| `overloaded_error`, 529 | The API is overloaded for the moment. Wait a minute and try again |
| `NotImplementedError: Ticket 2: load the index`, or another ticket | That part is not built yet. The number says which ticket builds it |
| `No index yet, so the answers will not use the help centre` | `app.py` says so, and it is right until ticket 2 is built. After that, run `uv run python scripts/build_index.py` and start `app.py` again |
| Any other message that there is no index | `uv run python scripts/build_index.py` |
| A test in `tests/test_kit.py` fails | Something that is fixed has changed, or a golden question of yours cannot be used. The message says which |
| Something shaped like a key was committed | Do not push. Revoke the key in the Claude Console first, then ask for help |
