# Assignment 3: how it is marked

Each line is met or not met. There are no points.

| Line | Met when |
| --- | --- |
| **The check passes** | Met when `uv run python tools/check.py a3` finds nothing to fix in your repository. |
| **The kind follows from the evidence** | Met when, for any two rows of the failure table, the evidence is in the run file and settles the kind. |
| **The finding stands alone** | Met when somebody who has not seen the golden run could see the failure, mend it and show that it is mended, from the issue alone. |
| **The comparison is honest** | Met when `docs/findings.md` names every question whose checks changed between the two runs, those that got worse included, and says what happened to each two-article question. |
| **The video shows the work** | Met when it runs 3 to 7 minutes and shows the assistant answering and handing over, one answer traced to its article, and what changed between the two runs. |
