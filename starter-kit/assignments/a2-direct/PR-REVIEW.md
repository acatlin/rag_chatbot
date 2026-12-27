# Three pull requests, reviewed

<!--
One part for each pull request. Fill it in before you merge, all but the two places that say "After the merge",
and post the same evidence as a comment on the pull request: tools/check.py looks for that comment, from before
the merge. Copy each criterion from your issue, and add rows if you have more than three. A criterion with no
evidence is not met. Replace every TODO.
-->

## Ticket 1: a chat that talks

- **Pull request:** #TODO
- **Tests:** TODO passed, TODO failed, with `uv run pytest tests/test_ticket1_chat.py`

| Acceptance criterion | Met? | What I ran or read, and what it showed |
|---|---|---|
| TODO | TODO | TODO |
| TODO | TODO | TODO |
| TODO | TODO | TODO |

- **Changed, and not asked for in the issue:** TODO
- **What I sent back to Claude Code, and what it did:** TODO

After the merge: three golden questions, answered with no documents.

| Question | What the assistant said | What the article says |
|---|---|---|
| TODO | TODO | TODO |
| TODO | TODO | TODO |
| TODO | TODO | TODO |

## Ticket 2: find the right chunk

- **Pull request:** #TODO
- **Tests:** TODO passed, TODO failed, with `uv run pytest tests/test_ticket2_retrieval.py`

| Acceptance criterion | Met? | What I ran or read, and what it showed |
|---|---|---|
| TODO | TODO | TODO |
| TODO | TODO | TODO |
| TODO | TODO | TODO |

- **Changed, and not asked for in the issue:** TODO
- **What I sent back to Claude Code, and what it did:** TODO
- **After the merge: golden questions whose evidence the search did not find,** and my guess why for one of them: TODO

## Ticket 3: answer from sources, or say so

- **Pull request:** #TODO
- **Tests:** TODO passed, TODO failed, with `uv run pytest tests/test_ticket3_grounded.py`

| Acceptance criterion | Met? | What I ran or read, and what it showed |
|---|---|---|
| TODO | TODO | TODO |
| TODO | TODO | TODO |
| TODO | TODO | TODO |

- **Changed, and not asked for in the issue:** TODO
- **What I sent back to Claude Code, and what it did:** TODO
- **One answer, traced.** The question, one sentence of the answer, the words it cites, and the article where I found those words: TODO
