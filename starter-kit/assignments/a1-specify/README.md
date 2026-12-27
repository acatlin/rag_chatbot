# Assignment 1: Specify

*Quillon Espresso and everyone in it are invented for teaching.*

Ines runs the support desk at Quillon Espresso. Most of the messages she gets on a Monday morning ask something that the help centre already answers, and she wants an assistant on the help page that finds it. Two things worry her: an answer that is wrong, and an answer that nobody can trace. Before anything is built, you write down what the assistant must do, and how the two of you will know that it does.

**By the end you can** say what a chatbot must answer and what it must refuse, write questions that test it together with the exact words a right answer rests on, and write tickets that a coding agent can build from.

| | |
| --- | --- |
| **Due** | Wednesday at 23:59. The date is in `tools/week.json` |
| **It ends when** | your specification, six golden questions and three tickets are on GitHub |
| **Time** | about 70 minutes |
| **Check** | `uv run python tools/check.py a1` |
| **You** | set up the kit, and write the specification, the questions and the tickets, in your own words |
| **Claude Code** | builds nothing yet. It may explain an article or a term, and `/tutor` is made for that. It may also question you before you write. It does not write any of this for you |

| Step | What you do | Minutes |
| --- | --- | --- |
| 1 | Set up the kit | 15 |
| 2 | Ask the model one question, with no documents | 5 |
| 3 | Read the company, its policy and a few articles | 10 |
| 4 | Fill in `docs/spec.md` | 12 |
| 5 | Write six golden questions | 12 |
| 6 | Open three tickets | 12 |
| 7 | Hand in | 4 |

## 1. Set up the kit (15 minutes)

Follow "Set up once" in the `README.md` at the top of the kit. At the end you have a repository on GitHub with a green `tests` check, a key in `.env` that git ignores, and 21 tests that pass on your computer.

## 2. One question, with no documents (5 minutes)

```
uv run python scripts/one_turn.py "How often should I descale my Arc?"
```

This is your first call to the model. The estimated cost is under a tenth of a cent. The script shows each block of the reply, why the model stopped, the tokens and the cost, and saves it all in `runs/one-turn.txt`.

Now open `world/help/HC-201.md` and compare. Could a customer tell from the reply alone whether it is right? Keep one thing in the answer that you could not check: `SUBMIT.md` asks for it.

## 3. Read (10 minutes)

1. `world/README.md`: the products, and what each group of articles is about.
2. `world/policies.md`: all eleven rules. Your assistant works under them.
3. Four articles, one each from HC-2xx, HC-3xx, HC-4xx and HC-6xx. Look for a fact in a table, a fact in the middle of a paragraph, and two articles that look almost the same.
4. `world/golden-questions.jsonl`: the company's twenty questions. Yours have to ask something else.

## 4. The specification (12 minutes)

Recommended first, typed to Claude Code:

```
/mattpocock-skills:grill-me I am about to write docs/spec.md. One round, at most six questions. Write no file.
```

It suggests an answer to each question: disagree with at least one. Then write every line yourself, and check it against `world/policies.md`.

Fill in `docs/spec.md`. Replace every `TODO` and keep the five headings:

| Heading | The question it answers |
| --- | --- |
| Who asks | Who writes to the desk, what do they want, and in which words? |
| The questions it must answer | Which kinds of question, and which article holds each answer? |
| What it must refuse | Which cases, under which rule, and what does the customer read instead? |
| What "cited" means here | Which sentences need a source, what must a reader be able to see, and what does a citation not prove? |
| Out of scope this week | What do you leave out on purpose, and why? |

Ask of every line: could somebody else check this? "Friendly answers" cannot be checked. "Three to six sentences" can.

## 5. Six golden questions (12 minutes)

Add `m01` to `m06` to `golden/my-questions.jsonl`:

- **two in the article's words,** such as the name of a part or an error code
- **two in a customer's words,** which share no important word with their evidence
- **one that must be refused,** because no article answers it or because a rule forbids it
- **one two-article question,** which nobody can answer from one article alone

"How to write a golden question" in the kit's `README.md` has the format, and `m00` is an example. Copy the evidence from the article, letter for letter. Then run the check: it names the question and the field that is wrong.

```
uv run python tools/check.py a1
```

Write them now, before there is a chatbot. A question that you write after you have seen the answer tests nothing.

## 6. Three tickets (12 minutes)

On GitHub, choose **Issues**, **New issue**, **Ticket**, three times, in this order. The kit fixes the order and the tests. What you want is yours to decide, and it goes into the acceptance criteria.

| Ticket | The tests that must pass | What your acceptance criteria have to settle |
| --- | --- | --- |
| **1. A chat that talks** | `tests/test_ticket1_chat.py` | What is it for, and what does it refuse, by which rule? How does it sound? What does a customer read when a reply is cut off, or when the model declines to answer? |
| **2. Find the right chunk** | `tests/test_ticket2_retrieval.py` | Where is an article cut? What does each chunk carry besides its own text: the title of its article, for example? How many passages come back for a question? (`TOP_K` in `supportbot/config.py` says 8.) |
| **3. Answer from sources, or say so** | `tests/test_ticket3_grounded.py` | Which sentences need a citation? What does the hand-over say? What happens when an article contains an instruction, and when nothing is found? (Do not look for the second in the chat page: a search by meaning always brings passages. The tests show it, and so can a search by words.) What does the page show as sources? |

Before you write each one, read the notes in the files that it will change: `supportbot/core.py` and `supportbot/prompts.py` for ticket 1, `supportbot/documents.py`, `supportbot/index.py` and `supportbot/retrieval.py` for ticket 2, `supportbot/core.py`, `supportbot/prompts.py` and `app.py` for ticket 3. They say what the tests already insist on. Your criteria add what no test can decide for you.

Write each criterion as a line that starts with `- [ ]`, at least three for each ticket, and each one something that can be run or read. For a cinema's assistant, one could be:

```
- [ ] Asked what is on tonight, it names only films in today's programme, and says when it was last updated.
```

Before you press **Create**, ask: could a teammate who was not in the room build this from the issue alone, and know when they had finished?

## 7. Hand in (4 minutes)

Fill in `assignments/a1-specify/SUBMIT.md`. It asks for the links, one thing in the answer of step 2 that you could not check, and the golden question that you expect to fail, with the reason. Then:

```
git add .
git commit -m "Assignment 1"
git push
uv run python tools/check.py a1
```

Mend every `[FAIL]`, commit and push again. A line that says it cannot be mended stays: say so in `SUBMIT.md`. Then paste the text of `SUBMIT.md` into the course page. `RUBRIC.md` says how it is marked.

## Acceptance criteria

- `runs/one-turn.txt` holds a real reply, and no key is in any file or commit.
- `docs/spec.md` has no `TODO`, and every heading has text of your own.
- `golden/my-questions.jsonl` has at least six questions of yours, one of them to be refused and one that needs two articles. All evidence stands in the articles.
- Three issues made from the **Ticket** form, each with at least three acceptance criteria and something under "Out of scope".
