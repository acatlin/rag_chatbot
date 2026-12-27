# What the golden runs showed

<!--
Assignment 3. Replace every TODO. The file names are read by tools/check.py, so copy them exactly.
Quillon Espresso is invented.
-->

## The two runs

- First run, before the second pass: TODO (such as `golden-<date>-<time>.jsonl`)
- Second run, after it: TODO

## Every failure of the first run

<!--
One row for each question that failed, whichever of the four checks it was. Ask in this order, and stop at the first yes:

1. Was some of the evidence missing from the passages?                           retrieval
2. Was it there, and the answer did not use it, got it wrong or did not cite it? answer
3. Should it have handed over, and it answered?                                  hand-over
4. Is the answer right, and the check wrong?                                     check

Write one of those four words under Kind. The evidence is what settles it: ids of passages, a cited text, the answer's words.
x01 is an example. Leave it or delete it.
-->

| Question | Failed | Kind | Evidence from the run file | What would mend it |
|---|---|---|---|---|
| x01 | found, said | retrieval | The words "within 14 days" are in HC-000#3. The eight passages came from five other articles, and the answer gave no number of days. | A chunk that carries its article's title |
| TODO | TODO | TODO | TODO | TODO |

## The finding I sent back

- Why this one, and not another: TODO
- The issue: #TODO
- The pull request: #TODO
- What the agent changed, in one sentence: TODO

## What changed between the runs

<!-- One row for each question whose checks differ, also those that got worse. The model words its answers anew each time, so
say whether the change comes from the fix: did the passages change, or only the words? -->

| Question | First run | Second run | Because of the fix? |
|---|---|---|---|
| x01 | found FAIL, said FAIL | found pass, said pass | Yes: HC-000#3 is now the second passage |
| TODO | TODO | TODO | TODO |

## The two-article questions

<!-- One paragraph for each: g14, g15 and your own. Were both articles among the passages? If they were, did the answer join
them, or use only one? Say what you saw. Do not mend them: the next module starts here. -->

TODO
