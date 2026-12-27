# Notes

Working notes for whoever teaches from, or extends, this workspace. See `MISSION.md` for the why.

## Who the learners are

- Graduate students in data science on a course in agentic coding. Claude Code writes all the code;
  they specify, direct and check. They see code to understand it, never to write it.
- They arrive with Claude Code signed in, a GitHub account and the `gh` command line, the habit of
  issue, branch and pull request, and an API key in a `.env` file, from an account with a spend limit.
- They have never called a model from a program, built a chat interface, used embeddings or built
  anything with retrieval.
- The site is written to the student ("you"). Instructor-only material lives in `instructor/`,
  which Git ignores and which is never published.

## Teaching decisions

- **One argument.** You cannot check an answer you cannot trace. Every part of the kit exists to make
  an answer traceable: passages with scores, citations, the turn record, the golden run.
- **Claude Code writes all the code.** The kit fixes the seams, the tests and the scripts. The student
  decides what the chatbot is for, where articles are cut, what a chunk carries and what counts as a
  good answer, and writes those decisions into three tickets.
- **The plain thing first.** Lesson 2 puts every document in the prompt before it retrieves anything,
  and says when that is the right design. Retrieval has to earn its place.
- **Search by meaning, with a small model on the student's own computer.** The index is a small folder
  of three files, two of which you can open and read. Keyword search appears in lesson 3 as the contrast.
  Vector databases, rerankers and hybrid search are named, with sources, and left out.
- **Citations come from the API.** Passages go in as search result blocks and citations come back
  attached to the sentences. The model is never asked to write source ids: those it could make up.
- **"I don't know" is a feature.** The hand-over has its own ticket criteria, its own golden questions
  and its own column in the golden run.
- **String checks, on purpose.** The golden run matches words. It is cheap, quick and sometimes wrong,
  so sorting out a wrong check is part of assignment 3. Judging answers with a model comes later.
- **Failures are reported, never promised.** At eight passages, the golden run on the finished build
  misses four of the kit's own 17 questions that have evidence, each for a different reason (a run in the
  kit also asks the worked example, and prints 14 of 18). It finds both articles for every two-article
  question. Whether an answer then joins the two is for the student to check in assignment 3. The GraphRAG
  module runs the same questions again, behind the same `retrieve(question, k)`.
- **No streaming.** One request, one reply, read whole. The cheat sheet says what streaming changes.
- **Met or not met.** Each assignment is marked on three to five lines and no points.
- **Verified and dated.** Each claim about an API, a library or a price was checked against the
  official page or by running code on 27 December 2026. When something moves, check again before
  editing a lesson.
- **Separate problems.** The lessons use Saltmere Ferries, the assignments Quillon Espresso, the
  demonstrations a third company, and the tutor's practice cases twelve other invented businesses, so
  that seeing one worked never gives away another.
- **One glossary.** Terms follow `reference/glossary.html` everywhere. A new term needs an entry there
  and a line in the list in `tests/content.test.ts`. One pair is easy to blur: a chunk is what the
  index stores, and a passage is what a retriever hands back.
- **Retrieval over re-reading.** Each lesson ends with a quiz whose last two questions come from earlier
  lessons (in lesson 1, from the course's first week), and has one exercise where the learner writes
  before seeing a worked answer.
- **Fair quizzes.** Within a question every option has the same number of words, and lengths stay
  within 12 characters.

## Conventions

- Lessons: `lessons/000N-dash-case.html`, five of them. A lesson is about 1,000 to 1,400 words all told
  (text, tables, boxes and the exercise) and is labelled 10 to 12 minutes: its words at 200 a minute,
  2 minutes for the exercise and half a minute for each quiz question.
- Shared look: `assets/css/course.css`, the same design system as the sibling sites. No inline
  `<style>` and no `style=""` attributes. A class that the stylesheet does not have fails a test.
- Interactive pieces are TypeScript in `src/`, bundled to one script so that pages open from disk.
- What a visitor's browser remembers is stored under the prefix `ragc:`. Each sibling site has its
  own, because sites under one GitHub Pages account share a browser's storage.
- The navigation is the same seven links on every page. Change it everywhere or nowhere.
- British spelling in running text; quotations keep the spelling of the original. No long dashes.
- Invented people have first names only. Every page that uses an invented company says so.
- No page names an instructor, an institution or a course. `tests/content.test.ts` checks for private
  names by their fingerprints, and a comment there shows how to add one.

## The kit

- `starter-kit/` is zipped into `downloads/rag-kit.zip` by the build. What stays out of the zip is one
  list, `staysOutOfKit` in `scripts/site-files.ts`: a real `.env`, runs, the index, environments,
  caches, and anything named a solution. `.env.example` goes in.
- The kit's tests use a fake client and a fake embedder. They never call the API and never download a
  model.
- `tests/kit.test.ts` runs the kit in a temporary folder. The kit as it ships fails the tests of each
  ticket; the finished build in `instructor/assignment-solutions/reference/` passes them all. Without
  `uv` all of them are skipped; without that folder, which is not in the public repository, only the last.
- Each rubric is a Markdown table in the kit, one row a line: `| **Name of the line** | Met when ... |`.
  `assignments.html` shows the same lines in the same order, and a test compares both columns, word for
  word.

## Adding a lesson

Copy a finished lesson. Keep: the progress bar, eyebrow, one `h1`, lede, the win box, sections with
ids, an in-your-language box, one reveal exercise, the source box, the tutor box, a quiz of six
questions, the meta line, the pager. Then:

1. Give the quiz and its questions new ids: `lesson-N`, `lN-q1` and so on.
2. Point both neighbours' pagers at it, and add a step to the progress bar of every lesson.
3. Add it to the path and the cards on `index.html`, with its `data-quiz-id`.
4. Change the number of lessons that `tests/content.test.ts` expects.
5. Run `npm run check`.
