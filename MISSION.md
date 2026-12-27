# Mission: a first RAG chatbot, in one week

## Why

Students in a course on agentic coding direct Claude Code to build things for customers. A chatbot
that answers from a company's own documents is the first such thing most customers ask for, and the
one whose failures are easiest to miss: an answer can read well and rest on nothing. These students
have never built a chatbot. They can only specify one, direct an agent to build it and check the
result if they know what a chat turn is made of, what retrieval does and where it goes wrong, and
how to tell an answer that rests on a source from one that does not. This module gives them that in
one week: five short lessons, four demonstrations, one class meeting and three assignments in which
Claude Code writes all the code. A module on GraphRAG follows it and builds on the same chatbot.

## The argument, in one line

You cannot check an answer you cannot trace. So build the smallest chatbot that shows where each
answer came from; then you can direct an agent to build it, and tell a retrieval failure from an
answer failure.

## Success looks like

- A student can say exactly what an app sends to the model on any chat turn and what comes back:
  the system prompt, the messages, the content blocks, the stop reason, the usage and the cost.
- A student can decide whether a job needs retrieval at all, and say what to try first.
- A student can explain how a retriever picks chunks, predict what it returns for a question, and
  explain a miss.
- A student can tell a grounded answer from an ungrounded one by reading its citations, and say
  what a citation does and does not prove.
- A student writes tickets with acceptance criteria that Claude Code can build a RAG chatbot from,
  and golden questions that name the evidence a right answer rests on.
- A student runs a golden set, sorts each failure into retrieval, answer, hand-over or check, sends one
  finding back to the agent, and shows what changed.
- The instructor can teach the class meeting from the deck and run sheet, record four
  demonstrations with fallbacks, and hand out three assignments that each have a worked solution.

## Constraints

- One week of the course: about eight and three quarter hours of a student's time, of which the
  homework is under five.
- Students have Claude Code, GitHub, and an Anthropic API key in a `.env` file, from an account
  with a spend limit.
  The default model is Claude Haiku 5.5, read from an environment variable. The week should cost a
  student well under one dollar of API credit.
- No second account and no second key: the embedding model runs on the student's own machine.
- The site is made for GitHub Pages, where it will be public. The deck, the demonstration scripts, the
  reference build and the worked solutions stay in `instructor/`, which Git ignores.
- Every claim about an API, a library or a price is checked against official documentation or by
  running the code, and dated.
- No instructor, institution or course names on the public site. Examples use invented companies.

## Out of scope

- GraphRAG and knowledge graphs: the page on what comes next says what they are for, and the module
  that follows teaches them. Nothing here is set up to fail so that the next module can fix it.
- Evaluation with traces and model-graded checks: the golden run here uses string checks, on purpose.
- Vector databases, rerankers and hybrid search: named, with sources, and left out. Query rewriting: left
  out, and named in the technical reading and in one discussion prompt.
- Streaming replies, deployment to a public host, and accounts for end users.
