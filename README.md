# A first RAG chatbot

A one-week module for graduate students who direct a coding agent and have never built a chatbot:
five short lessons, three assignments on one invented company in which Claude Code writes all the
code, an AI tutor prompt for twelve concepts, and an annotated list of sources.

**The site:** `https://YOUR-NAME.github.io/rag_chatbot/`, once it is published from an account of
that name.

The module's argument, in one line: you cannot check an answer you cannot trace, so build the
smallest chatbot that shows where each answer came from; then you can direct an agent to build it,
and tell a retrieval failure from an answer failure.

A module on GraphRAG follows. It reuses the same company, the same kit and the place in the code
where the retriever plugs in.

## What is here

| Path | What it is |
| --- | --- |
| `index.html` | Home page: who the module is for, the plan for before, during and after the class meeting, and the week's hours |
| `lessons/` | Five lessons. Each has one win, cited sources, an exercise where you write before you see an answer, and a quiz |
| `assignments.html` | Three assignments on one invented company, specify, direct and check, with their rubrics |
| `starter-kit/` | The folder students work in: the invented company's help centre, policy and golden questions, a chatbot with its seams and tests in place and the parts for each ticket left open, a hand-in check, and rules for Claude Code |
| `tutor.html` | A prompt that turns an AI assistant into a tutor for one of twelve concepts |
| `resources.html` | The sources behind the module, with a note on how far to trust each |
| `reference/` | A glossary, a one-page cheat sheet, and a page on what comes next (GraphRAG and evaluation) |
| `assets/`, `src/` | One shared stylesheet, and the TypeScript behind the quizzes and exercises |
| `MISSION.md`, `RESOURCES.md`, `NOTES.md`, `learning-records/` | The teaching workspace: why the module exists, its sources, and how to extend it |

The worked solutions, the slides for the class meeting and the demonstration scripts are not in this
repository.

## For students

Start at the site. The assignments page has the kit as a download. Unpack it, rename the folder `rag-kit`
that comes out of it to `quillon-rag-bot`, make that folder a repository of your own, and follow its
`README.md`.

Three rules hold throughout:

1. The key lives in `.env`, which Git ignores and which the kit's settings stop Claude Code's file tools
   from opening. Never in code, a commit or a chat.
2. Claude Code writes the code. You write the tickets, read each pull request against its acceptance
   criteria, and decide what is merged.
3. An answer counts when you can trace it: from the question, to the passages that came back, to the
   words it cites.

The kit needs Claude Code signed in with a subscription, Git, the GitHub command line, `uv` (which
fetches the right Python) and an Anthropic API key from an account with a spend limit. Matt Pocock's
skills, the plugin
`mattpocock-skills`, are recommended. The embedding model runs on your own computer and comes inside the
kit, so no model is downloaded. Setting up installs about 280 MB of packages.

## Building and testing

Needs Node 24 or later. The kit's own tests also need `uv`; without it they are skipped.

```sh
npm ci
npm run check        # type-check, build, unit and content tests, HTML validation, internal links
npm run serve        # the built site at http://localhost:4173
npm run check:links  # every external link (slow; run before a release)
```

What the tests hold in place:

- every lesson states its one win, cites at least five sources, recommends what to read next, points
  to the tutor, ends with a quiz of six questions, and links to the glossary and its neighbours;
- every quiz question has four options with the same number of words and nearly the same length;
- the navigation is identical on every page, and every internal link and anchor resolves;
- the rubrics on the assignments page match the ones in the kit, line for line;
- `resources.html` and `RESOURCES.md` list the same sources;
- the kit ships no `.env`, no key and no solutions; every piece of evidence in its golden questions
  is found in the article it names;
- the kit's tests fail on the kit as it ships, ticket by ticket, and pass on the finished build (the second
  half runs only where the instructor's folder is);
- no public file holds a name on the test's private list, a home folder or a real email address, and
  no page holds an unfinished marker.

GitHub Actions runs the same checks on each pull request and publishes the site from `main`. It needs
no secret, but the site can be published only after one setting is made, once: in the repository's
**Settings**, **Pages**, under "Build and deployment", "Source", select **GitHub Actions**. Nothing is
published yet.

## Versions

Checked on 27 December 2026 with Node 24.15 and TypeScript 7.0. The packages that build the site are
pinned in `package-lock.json`, and the kit's in `starter-kit/uv.lock`.

## Sources

The lessons link their claims about an API, a library or a price to the official documentation. On the
other pages a link goes to the source itself, to the lesson or to the Resources page, which lists the
main sources, each with a note on how far to trust it. The companies and people in the examples are
invented, and each page says so.

## Reuse

No open licence has been applied yet. Until one is, please link to the site rather than copying it.
The design system is shared with the module's sibling sites.
