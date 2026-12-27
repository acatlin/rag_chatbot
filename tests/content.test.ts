/**
 * Rules that every published page must meet. These run in CI, so a lesson
 * that forgets its primary source, or a quiz whose answer options give the
 * game away by their length, cannot be merged.
 */
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { describe, it } from "node:test";
import { JSDOM } from "jsdom";
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { basename, join } from "node:path";
import { lintQuiz, parseQuiz, type QuizData } from "../src/quiz-core.ts";
import { ROOT, STARTER_KIT_DIR, isModelData, posixRelative, sourcePages, staysOutOfKit, walk } from "../scripts/site-files.ts";

const pages = sourcePages().map((file) => {
  const html = readFileSync(file, "utf8");
  return { file, name: posixRelative(ROOT, file), html, document: new JSDOM(html).window.document };
});

const lessons = pages.filter((page) => page.name.startsWith("lessons/"));

/** Every text file that a visitor to the site or to the repository can read; lock files, font licences and the embedding model's data left out. */
const publicFiles = (() => {
  const files = readdirSync(ROOT, { withFileTypes: true })
    .filter((entry) => entry.isFile() && !/^package-lock\.json$|\.docx$|^\.env/u.test(entry.name))
    .map((entry) => join(ROOT, entry.name));
  for (const dir of ["lessons", "reference", "src", "scripts", "tests", "learning-records", ".github", ".claude", "assets/css"]) {
    if (existsSync(join(ROOT, dir))) {
      files.push(...walk(join(ROOT, dir)));
    }
  }
  if (existsSync(STARTER_KIT_DIR)) {
    files.push(
      ...walk(STARTER_KIT_DIR).filter((file) => {
        const name = posixRelative(STARTER_KIT_DIR, file);
        return !staysOutOfKit(name) && !isModelData(name) && basename(file) !== "uv.lock";
      }),
    );
  }
  return files.map((file) => ({ name: posixRelative(ROOT, file), body: readFileSync(file, "utf8") }));
})();

function quizzesOf(document: Document): QuizData[] {
  return [...document.querySelectorAll('section.quiz script[type="application/json"]')].map((script) =>
    parseQuiz(JSON.parse(script.textContent ?? "")),
  );
}

describe("every page", () => {
  it("there are pages to check", () => {
    assert.ok(pages.length > 0, "no HTML pages found");
  });

  for (const page of pages) {
    describe(page.name, () => {
      it("has the basics: language, title, viewport, one h1, a main landmark, a skip link", () => {
        const { document } = page;
        assert.equal(document.documentElement.getAttribute("lang"), "en");
        assert.ok((document.title ?? "").trim().length > 0, "missing <title>");
        assert.ok(document.querySelector('meta[name="viewport"]'), "missing viewport meta");
        assert.ok(document.querySelector('meta[name="description"]'), "missing meta description");
        assert.equal(document.querySelectorAll("h1").length, 1, "expected exactly one <h1>");
        assert.ok(document.querySelector("main#main"), "missing <main id=\"main\">");
        assert.ok(document.querySelector('a.skip-link[href="#main"]'), "missing skip link");
      });

      it("uses the shared stylesheet and script", () => {
        const { document } = page;
        const prefix = page.name.includes("/") ? "../" : "";
        assert.ok(
          document.querySelector(`link[rel="stylesheet"][href="${prefix}assets/css/course.css"]`),
          "must link the shared stylesheet",
        );
        assert.ok(document.querySelector(`script[src="${prefix}assets/js/course.js"]`), "must load the shared script");
        assert.equal(document.querySelectorAll("style").length, 0, "no inline <style>: put rules in course.css");
      });

      it("opens external links safely and gives images alt text", () => {
        const { document } = page;
        for (const link of document.querySelectorAll('a[target="_blank"]')) {
          assert.match(link.getAttribute("rel") ?? "", /noopener/u, `add rel="noopener" to ${link.getAttribute("href")}`);
        }
        for (const image of document.querySelectorAll("img")) {
          assert.ok(image.hasAttribute("alt"), `image ${image.getAttribute("src")} needs alt text`);
        }
        for (const svg of document.querySelectorAll("figure svg")) {
          assert.ok(
            svg.getAttribute("role") === "img" && (svg.hasAttribute("aria-labelledby") || svg.hasAttribute("aria-label")),
            "figure SVGs need role=\"img\" and an accessible name",
          );
        }
      });

      it("gives every table a caption, and every reveal a case, a label and an id of its own", () => {
        const { document } = page;
        for (const table of document.querySelectorAll("table")) {
          assert.ok((table.caption?.textContent ?? "").trim().length > 0, `a table needs a <caption>: ${table.textContent?.trim().slice(0, 40)}`);
        }
        for (const reveal of document.querySelectorAll<HTMLElement>(".reveal")) {
          assert.ok(reveal.id.length > 0, "a .reveal needs an id");
          assert.equal(document.querySelectorAll(`[id="${reveal.id}"]`).length, 1, `${reveal.id} is used twice`);
          assert.ok(Number(reveal.dataset["minChars"]) >= 40, `${reveal.id} needs data-min-chars of 40 or more`);
          const area = reveal.querySelector("textarea");
          assert.ok(area && reveal.querySelector(`label[for="${area.id}"]`), `${reveal.id} needs a labelled textarea`);
          assert.ok(reveal.querySelector(".reveal-answer") && reveal.querySelector("button[data-reveal][hidden]"), `${reveal.id} is missing a part`);
        }
      });

      it("has fair, well-formed quizzes", () => {
        for (const quiz of quizzesOf(page.document)) {
          const errors = lintQuiz(quiz).filter((issue) => issue.severity === "error");
          assert.deepEqual(errors, [], `quiz ${quiz.id}`);
          const warnings = lintQuiz(quiz).filter((issue) => issue.severity === "warning");
          assert.deepEqual(warnings, [], `quiz ${quiz.id}`);
        }
      });

      it("explains quiz answers without pointing at a position, because options are shuffled", () => {
        const place =
          /\b(?:the )?(?:first|second|third|fourth|last) (?:one|two|three|option|options|answer|choice)\b|\bthe other (?:two|three)\b|\boption [A-D1-4]\b/iu;
        for (const quiz of quizzesOf(page.document)) {
          for (const question of quiz.questions) {
            assert.doesNotMatch(question.why, place, `${question.id}: say what the option says, not where it stands`);
          }
        }
      });
    });
  }

  it("uses each quiz id and question id only once across the site", () => {
    const quizIds = new Map<string, string>();
    const questionIds = new Map<string, string>();
    for (const page of pages) {
      for (const quiz of quizzesOf(page.document)) {
        assert.equal(quizIds.get(quiz.id), undefined, `quiz id "${quiz.id}" is used twice`);
        quizIds.set(quiz.id, page.name);
        for (const question of quiz.questions) {
          assert.equal(questionIds.get(question.id), undefined, `question id "${question.id}" is used twice`);
          questionIds.set(question.id, page.name);
        }
      }
    }
  });
});

describe("every lesson", () => {
  it("there are five lessons, numbered in order", () => {
    assert.equal(lessons.length, 5, `found ${lessons.length} lessons`);
    lessons.forEach((lesson, index) => {
      const expected = String(index + 1).padStart(4, "0");
      assert.ok(basename(lesson.file).startsWith(`${expected}-`), `${lesson.name} should start with ${expected}-`);
    });
  });

  for (const [index, lesson] of lessons.entries()) {
    describe(lesson.name, () => {
      const { document } = lesson;
      const number = index + 1;

      it("states one win, recommends a primary source, and points to the tutor", () => {
        assert.equal(document.querySelectorAll(".callout.win").length, 1, "expected exactly one 'by the end you can' box");
        const source = document.querySelector(".callout.source");
        assert.ok(source, "missing the primary source box");
        assert.ok(source.querySelector('a[href^="http"]'), "the primary source box needs a link");
        const ask = document.querySelector(".callout.ask");
        assert.ok(ask, "missing the reminder to ask the AI tutor");
        assert.ok(ask.querySelector('a[href$="tutor.html"]'), "the reminder should link to the tutor page");
      });

      it("has an in-your-language box and one exercise where the reader writes first", () => {
        assert.ok(document.querySelector(".callout.ds"), "missing the 'in your language' box");
        assert.equal(document.querySelectorAll(".reveal").length, 1, "expected exactly one reveal exercise");
      });

      it("gives every section an id, so that the glossary can link to it", () => {
        for (const heading of document.querySelectorAll("main h2")) {
          assert.ok(heading.id.length > 0, `give "${heading.textContent?.trim()}" an id`);
        }
      });

      it("cites its sources", () => {
        const external = document.querySelectorAll('main a[href^="http"]');
        assert.ok(external.length >= 5, `only ${external.length} external citations`);
      });

      it("ends with six questions, the last two of them from earlier lessons, or in lesson 1 from the first week", () => {
        const quizzes = quizzesOf(document);
        assert.equal(quizzes.length, 1, "expected exactly one quiz");
        const quiz = quizzes[0];
        assert.ok(quiz);
        assert.equal(quiz.id, `lesson-${number}`, "the quiz id drives the badge on the home page");
        assert.equal(quiz.questions.length, 6, "a lesson quiz has six questions");
        for (const question of quiz.questions.slice(-2)) {
          if (number === 1) {
            assert.match(question.prompt, /^From week one\. /u, `${question.id} should start "From week one."`);
            continue;
          }
          const from = /^From lesson (\d)\. /u.exec(question.prompt)?.[1];
          assert.ok(from !== undefined && Number(from) < number, `${question.id} should start "From lesson N." with an earlier lesson`);
        }
      });

      it("links onward: glossary, cheat sheet, and the neighbouring lessons", () => {
        assert.ok(document.querySelector('main a[href^="../reference/glossary.html"]'), "link the glossary in the text");
        const pager = [...document.querySelectorAll(".pager a")].map((link) => link.getAttribute("href"));
        const before = lessons[index - 1];
        const after = lessons[index + 1];
        assert.ok(pager.includes(before ? basename(before.file) : "../index.html"), "the pager should link back");
        assert.ok(pager.includes(after ? basename(after.file) : "../assignments.html"), "the pager should link onward");
      });

      it("keeps to its own invented company", () => {
        assert.doesNotMatch(lesson.html, /Quillon|Velorie/u, "lessons use Saltmere Ferries, so that they give no assignment or demonstration away");
      });
    });
  }
});

describe("the site as a whole", () => {
  it("has no unfinished markers left in any page", () => {
    for (const page of pages) {
      const count = [...page.html.matchAll(/TODO|FIXME|\bTK\b|lorem ipsum/giu)].length;
      assert.equal(count, 0, `${page.name} still has ${count} placeholders`);
    }
  });

  it("shows the same navigation, in the same order, on every page", () => {
    const navOf = (document: Document): string[] =>
      [...document.querySelectorAll(".site-nav a")].map(
        (link) => `${link.textContent?.trim()} -> ${(link.getAttribute("href") ?? "").replace(/^\.\.\//u, "")}`,
      );
    const [first, ...rest] = pages;
    assert.ok(first, "no pages");
    const expected = navOf(first.document);
    assert.equal(expected.length, 7, "the navigation should have seven links");
    for (const page of rest) {
      assert.deepEqual(navOf(page.document), expected, `${page.name} has a different navigation`);
    }
  });

  it("marks at most one navigation link as current on each page", () => {
    for (const page of pages) {
      assert.ok(page.document.querySelectorAll(".site-nav a[aria-current]").length <= 1, page.name);
    }
  });

  it("uses only class names that the shared stylesheet knows", () => {
    // An unknown class breaks nothing and styles nothing, so nobody notices it: the usual result of a mistyped name.
    const css = readFileSync(join(ROOT, "assets/css/course.css"), "utf8").replace(/\/\*[\s\S]*?\*\//gu, "");
    const known = new Set([...css.matchAll(/\.(-?[_a-zA-Z][\w-]*)/gu)].map((match) => match[1]));
    for (const page of pages) {
      const unknown = new Set([...page.document.querySelectorAll("[class]")].flatMap((element) => [...element.classList]).filter((name) => !known.has(name)));
      assert.deepEqual([...unknown], [], `${page.name} uses a class that course.css does not define`);
    }
  });

  it("says, on every page that names an invented company, that it is invented", () => {
    for (const page of pages) {
      if (/Saltmere|Quillon|Velorie/u.test(page.html)) {
        assert.match(page.document.querySelector("main")?.textContent ?? "", /invented/iu, page.name);
      }
    }
  });

  it("uses no long dash in any public file, as a character or as an entity", () => {
    const longDash = /[\u2012-\u2015]|&(?:mdash|ndash|horbar);|&#(?:821[0-3]|x201[2-5]);/iu;
    for (const { name, body } of publicFiles) {
      const line = body.split("\n").findIndex((text) => longDash.test(text));
      assert.equal(line, -1, `${name}:${line + 1} has a long dash: use a comma, a colon or a full stop`);
    }
  });

  it("names no instructor, account, home folder or email address in any public file", () => {
    // Words that must never appear, kept as hashes so that this public file does not publish them. To add one:
    // node -e "console.log(require('crypto').createHash('sha256').update('the word, in lower case').digest('hex').slice(0,16))"
    const privateWords = new Set(["b0da3ad3f0120553", "273ca055ed4a979a", "47e298ee47817e6c", "6177321eac992341"]);
    const isPrivate = (word: string): boolean => privateWords.has(createHash("sha256").update(word).digest("hex").slice(0, 16));
    const allowedEmail = /@(?:users\.noreply\.github\.com|(?:[a-z0-9-]+\.)*example(?:\.(?:invalid|com|org))?)$|^git@github\.com$/iu;
    const seen = new Map<string, boolean>();
    for (const { name, body } of publicFiles) {
      for (const [word] of body.toLowerCase().matchAll(/[a-z][a-z0-9]{2,}/gu)) {
        if (!seen.has(word)) {
          seen.set(word, isPrivate(word));
        }
        assert.ok(seen.get(word) !== true, `${name} names a real person or account`);
      }
      assert.doesNotMatch(body, /[A-Za-z]:\\+Users\\+(?!you\\)[a-z]|\/Users\/(?!you\/)[a-z]|\/c\/Users\//u, `${name} shows a real home folder`);
      for (const [email] of body.matchAll(/[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+/gu)) {
        assert.match(email, allowedEmail, `${name} shows an email address: ${email}`);
      }
      assert.doesNotMatch(body, /\bBright\s?space\b/iu, `${name} names the course system: say "the course page"`);
    }
  });

  it("lists the same sources in resources.html and in RESOURCES.md", () => {
    const page = pages.find((candidate) => candidate.name === "resources.html");
    assert.ok(page, "resources.html is missing");
    const onPage = [...page.document.querySelectorAll('main a[href^="http"]')].map((link) => link.getAttribute("href") ?? "");
    const inNotes = [...readFileSync(join(ROOT, "RESOURCES.md"), "utf8").matchAll(/\]\((https?:\/\/[^)\s]+)\)/gu)].map((match) => match[1] ?? "");
    assert.ok(onPage.length > 0, "resources.html lists no source yet");
    assert.deepEqual([...new Set(onPage)].sort(), [...new Set(inNotes)].sort());
  });

  const KIT_ASSIGNMENTS = [
    { table: "rubric-a1", folder: "a1-specify" },
    { table: "rubric-a2", folder: "a2-direct" },
    { table: "rubric-a3", folder: "a3-check" },
  ] as const;

  for (const { table, folder } of KIT_ASSIGNMENTS) {
    it(`keeps the rubric for ${folder} on the assignments page in step with the kit's RUBRIC.md`, () => {
      const assignments = pages.find((page) => page.name === "assignments.html");
      assert.ok(assignments, "assignments.html is missing");
      const words = (text: string | null | undefined): string => (text ?? "").replace(/\s+/gu, " ").trim();
      const onPage = [...assignments.document.querySelectorAll(`#${table} tbody tr`)].map((row) => ({
        line: words(row.querySelector("th")?.textContent),
        met: words(row.querySelector("td")?.textContent),
      }));
      // One line of the rubric is one table row: | **Name of the line** | Met when ... |
      // Code marks, bold and link addresses are Markdown's own, so they are left out of the comparison.
      const unmarked = (markdown: string | undefined): string => words((markdown ?? "").replace(/\[([^\]]+)\]\([^)]+\)/gu, "$1").replace(/[`*]/gu, ""));
      const rubric = readFileSync(join(ROOT, "starter-kit", "assignments", folder, "RUBRIC.md"), "utf8").replace(/\r\n/gu, "\n");
      const inKit = [...rubric.matchAll(/^\| \*\*(.+?)\*\* \| (\S.*?) \|/gmu)].map((match) => ({ line: unmarked(match[1]), met: unmarked(match[2]) }));
      assert.ok(inKit.length >= 3 && inKit.length <= 5, `RUBRIC.md should have three to five lines, found ${inKit.length}`);
      assert.deepEqual(onPage, inKit);
    });
  }

  it("gives the prompt builder a marker that the prompt contains, and concepts that exist", () => {
    for (const page of pages) {
      for (const builder of page.document.querySelectorAll<HTMLElement>(".prompt-builder")) {
        const pre = page.document.getElementById(builder.dataset["for"] ?? "")?.querySelector("pre");
        assert.ok(pre, `${page.name}: the builder's data-for must name a .prompt block`);
        const marker = builder.dataset["marker"] ?? "";
        assert.ok(marker.length > 0 && (pre.textContent ?? "").includes(marker), `${page.name}: marker not found in the prompt`);
        for (const option of builder.querySelectorAll("option")) {
          if (option.value !== "") {
            assert.ok(page.document.getElementById(option.value), `${page.name}: no element with id ${option.value}`);
          }
        }
      }
    }
  });

  it("gives the tutor its twelve concepts, each with a practice case from no other part of the module", () => {
    const tutor = pages.find((page) => page.name === "tutor.html");
    assert.ok(tutor, "tutor.html is missing");
    const concepts = [...tutor.document.querySelectorAll('details [id^="concept-"]')];
    assert.equal(concepts.length, 12);
    for (const concept of concepts) {
      assert.match(concept.textContent ?? "", /Concept: [\s\S]*Lesson \d\.[\s\S]*Practice case: /u, concept.id);
      assert.doesNotMatch(concept.textContent ?? "", /Quillon|Velorie|Saltmere/u, concept.id);
    }
  });
});

describe("the glossary", () => {
  /** One entry for each term the module teaches. A new term needs an entry here and on the page. */
  const TERMS = [
    "chat-turn", "message", "system-prompt", "prompt", "token", "context-window", "content-block", "stop-reason", "usage",
    "help-centre", "article", "chunk", "passage", "embedding", "embedding-model", "similarity", "index", "index-time",
    "question-time", "retriever", "top-k", "keyword-search", "search-by-meaning", "rag", "search-result-block", "citation",
    "cited-text", "grounded-answer", "hand-over", "threshold", "wrong-twin", "hidden-instruction", "golden-question", "evidence",
    "golden-run", "turn-record", "retrieval-failure", "answer-failure", "missed-hand-over", "wrong-check", "finding", "second-pass", "ticket",
    "acceptance-criteria", "seam", "two-article-question", "graphrag", "homework", "assignment", "video-explainer",
    "teaching-deck",
  ];

  const glossary = pages.find((page) => page.name === "reference/glossary.html");

  it("defines every term of the module once, and no other", () => {
    assert.ok(glossary, "reference/glossary.html is missing");
    const ids = [...glossary.document.querySelectorAll("dl.glossary dt")].map((term) => term.id);
    assert.deepEqual([...ids].sort(), [...TERMS].sort());
  });

  it("keeps each definition to two sentences", () => {
    assert.ok(glossary);
    for (const term of glossary.document.querySelectorAll("dl.glossary dt")) {
      const definition = term.nextElementSibling?.cloneNode(true) as HTMLElement | undefined;
      assert.equal(definition?.tagName, "DD", `${term.id} has no definition`);
      definition?.querySelectorAll(".see, code").forEach((extra) => extra.remove());
      const sentences = (definition?.textContent ?? "").trim().split(/[.?!](?:\s+|$)/u).filter((part) => part.trim() !== "");
      assert.ok(sentences.length >= 1 && sentences.length <= 2, `${term.id} has ${sentences.length} sentences`);
    }
  });

  it("is the target of every glossary link on the site", () => {
    for (const page of pages) {
      for (const link of page.document.querySelectorAll('a[href*="glossary.html#"]')) {
        const id = (link.getAttribute("href") ?? "").split("#")[1] ?? "";
        assert.ok(TERMS.includes(id), `${page.name} links to glossary term "${id}", which does not exist`);
      }
    }
  });
});
