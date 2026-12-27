# Starting point: students who direct an agent and have never built a chatbot

Written on 27 December 2026, before anyone has taken the module.

The learners are graduate students in data science on a course where Claude Code writes all the code.
They can already hand it an issue, read the pull request that comes back and decide what to merge.
They have an API key and have never used it from a program. They have not built a chat interface, and
have met embeddings, if at all, as features for a model of their own.

## Implications
- Start from one turn: what is sent and what comes back. Most will expect the model to remember the
  conversation. Lesson 1 shows that the app sends all of it every time, and the rest of the week rests
  on that.
- Expect two reflexes. The first is to reach for retrieval because the module is about retrieval, so
  lesson 2 tries the whole help centre in the prompt first. The second is to trust an answer because
  it reads well or carries a citation, so lesson 4 separates what a citation proves from what it does
  not.
- Lean on what they know: an embedding is a feature vector, a golden set is a held-out test set,
  sorting failures is error analysis. Say where each analogy breaks.
- They will not write code, so the thinking has to sit somewhere else: in the specification, the
  acceptance criteria, the golden questions and the table of findings. Those are what is marked.
- No evidence of learning yet. The next records should come from the assignments: which acceptance
  criteria Claude Code could not build from, how students cut the articles and why, whether they place
  a failure as retrieval, answer, hand-over or check before they suggest a fix, and what they say about the
  two-article questions, which is where the GraphRAG module begins.
