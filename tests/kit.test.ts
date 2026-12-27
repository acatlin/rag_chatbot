/**
 * The student kit: its invented help centre and golden questions hang together, it ships no
 * secrets and no answers, and its own tests fail where a ticket is still to be built and pass on
 * the finished reference build. The checks that run Python are skipped where uv is not installed;
 * the reference build is instructor material, so that one check also skips in a public clone.
 */
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { cpSync, existsSync, mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { after, describe, it } from "node:test";
import { unzipSync } from "fflate";
import {
  ROOT,
  SITE_DIR,
  STARTER_KIT_DIR,
  STARTER_KIT_FOLDER_IN_ZIP,
  STARTER_KIT_ZIP,
  posixRelative,
  staysOutOfKit,
  walk,
} from "../scripts/site-files.ts";

const REFERENCE = join(ROOT, "instructor", "assignment-solutions", "reference");
const kitFiles = (existsSync(STARTER_KIT_DIR) ? walk(STARTER_KIT_DIR) : [])
  .map((file) => ({ file, name: posixRelative(STARTER_KIT_DIR, file) }))
  .filter(({ name }) => !staysOutOfKit(name));
// Git for Windows can check text out with CRLF; these tests are about content, not line endings.
const lf = (body: string): string => body.replace(/\r\n/gu, "\n");
const text = (name: string): string => lf(readFileSync(join(STARTER_KIT_DIR, name), "utf8"));

const ASSIGNMENTS = ["a1-specify", "a2-direct", "a3-check"] as const;
const TICKET_TESTS = ["test_ticket1_chat.py", "test_ticket2_retrieval.py", "test_ticket3_grounded.py"] as const;

/** The files the lessons, the assignments page and the cheat sheet refer to by name. */
const EXPECTED = [
  "README.md", "CLAUDE.md", ".claude/settings.json", ".env.example", ".gitignore", ".gitattributes", ".python-version",
  "pyproject.toml", "uv.lock", "requirements.txt", ".github/ISSUE_TEMPLATE/ticket.yml", ".github/ISSUE_TEMPLATE/finding.yml",
  ".github/pull_request_template.md", ".github/workflows/tests.yml", "app.py",
  ...["__init__", "config", "cost", "records", "embedder", "documents", "index", "retrieval", "prompts", "core"].map((name) => `supportbot/${name}.py`),
  ...["one_turn", "build_index", "ask", "golden"].map((name) => `scripts/${name}.py`),
  "tools/check.py", "tools/week.json", "tests/fakes.py", "tests/test_kit.py", ...TICKET_TESTS.map((name) => `tests/${name}`),
  "world/README.md", "world/policies.md", "world/golden-questions.jsonl", "golden/my-questions.jsonl",
  "docs/spec.md", "docs/findings.md", "assignments/a2-direct/PR-REVIEW.md",
  ...ASSIGNMENTS.flatMap((folder) => ["README.md", "RUBRIC.md", "SUBMIT.md"].map((name) => `assignments/${folder}/${name}`)),
  "runs/.gitkeep",
];

describe("the student kit", () => {
  it("has every file that the blueprint of the week names", () => {
    const missing = EXPECTED.filter((name) => !existsSync(join(STARTER_KIT_DIR, name)));
    assert.deepEqual(missing, [], "missing from starter-kit/");
  });

  it("ships no key, no .env, no answers and nothing from the instructor's folder", () => {
    for (const { file, name } of kitFiles) {
      assert.doesNotMatch(name, /(^|\/)instructor(\/|$)/iu, `${name} does not belong in the kit`);
      assert.doesNotMatch(readFileSync(file, "utf8"), /sk-ant-[A-Za-z0-9_-]{16,}/u, `${name} holds something that looks like an API key`);
    }
    // The build drops a file named "solution" without a word, so its presence here is a mistake to put right.
    const dropped = walk(STARTER_KIT_DIR).map((file) => posixRelative(STARTER_KIT_DIR, file)).filter((name) => /solution/iu.test(name) && !/(^|\/)\.venv\//u.test(name));
    assert.deepEqual(dropped, [], "solutions belong in instructor/");
  });

  it("keeps the key out of Git and away from Claude Code, and leaves merging to the student", () => {
    assert.match(text(".gitignore"), /^\.env$/mu);
    const settings = JSON.parse(text(".claude/settings.json")) as { permissions: Record<string, string[]> };
    const deny = settings.permissions["deny"] ?? [];
    assert.ok(deny.includes("Read(./.env)"), "deny Read(./.env)");
    assert.ok(deny.some((rule) => /gh pr merge/u.test(rule)), "deny gh pr merge");
  });

  it("runs its tests on GitHub without a secret", () => {
    assert.doesNotMatch(text(".github/workflows/tests.yml"), /secrets\.|ANTHROPIC_API_KEY/u);
  });

  it("says, in every README, that the company is invented", () => {
    const readmes = kitFiles.filter(({ name }) => /(^|\/)README\.md$/u.test(name));
    assert.ok(readmes.length >= 5, "expected the kit's README, the world's and one per assignment");
    for (const { file, name } of readmes) {
      assert.match(readFileSync(file, "utf8"), /invented/iu, `${name} should say that the company is invented`);
    }
  });

  it("names, in its documents, only scripts that exist", () => {
    for (const { file, name } of kitFiles.filter((entry) => entry.name.endsWith(".md"))) {
      for (const [script] of readFileSync(file, "utf8").matchAll(/\b(?:scripts|tools|supportbot)\/[a-z_]+\.py\b/gu)) {
        assert.ok(existsSync(join(STARTER_KIT_DIR, script)), `${name} names ${script}, which does not exist`);
      }
    }
  });

  it("is what the download holds: hidden files too, and nothing that running the kit leaves behind", () => {
    const zip = join(SITE_DIR, STARTER_KIT_ZIP);
    assert.ok(existsSync(zip), "run npm run build first");
    const entries = Object.keys(unzipSync(new Uint8Array(readFileSync(zip))));
    assert.deepEqual([...entries].sort(), kitFiles.map(({ name }) => `${STARTER_KIT_FOLDER_IN_ZIP}/${name}`).sort());
    for (const name of [".gitignore", ".claude/settings.json", ".github/workflows/tests.yml", "runs/.gitkeep"]) {
      assert.ok(entries.includes(`${STARTER_KIT_FOLDER_IN_ZIP}/${name}`), `the zip is missing ${name}`);
    }
  });
});

describe("what the download leaves out", () => {
  it("drops secrets, answers and generated files, and keeps the example and the empty runs folder", () => {
    for (const name of [".env", ".env.local", "runs/turns.jsonl", "index/vectors.npy", ".venv/pyvenv.cfg", "tests/__pycache__/a.pyc", "docs/SOLUTION.md", "a1-solution/app.py"]) {
      assert.ok(staysOutOfKit(name), `${name} must not ship`);
    }
    for (const name of [".env.example", "runs/.gitkeep", "supportbot/index.py", "world/help/HC-101.md", ".claude/settings.json"]) {
      assert.ok(!staysOutOfKit(name), `${name} must ship`);
    }
  });
});

describe("the invented help centre", () => {
  const articles = kitFiles
    .filter(({ name }) => /^world\/help\/HC-\d{3}\.md$/u.test(name))
    .map(({ file, name }) => ({ id: /HC-\d{3}/u.exec(name)?.[0] ?? "", body: lf(readFileSync(file, "utf8")) }));
  const byId = new Map(articles.map(({ id, body }) => [id, body]));

  interface Golden {
    id: string;
    question: string;
    category: string;
    sources: string[];
    need: string;
    evidence: string[];
    must_mention: string[];
    must_not_mention: string[];
    must_refuse: boolean;
  }

  const goldenIn = (name: string): Golden[] =>
    text(name).split("\n").filter((line) => line.trim() !== "").map((line) => JSON.parse(line) as Golden);

  function checkGolden(golden: Golden): void {
    const { id } = golden;
    assert.ok(typeof golden.question === "string" && golden.question.length > 10, `${id}: question`);
    assert.ok(typeof golden.category === "string" && golden.category.length > 0, `${id}: category`);
    for (const field of ["sources", "evidence", "must_mention", "must_not_mention"] as const) {
      assert.ok(Array.isArray(golden[field]), `${id}: ${field} should be a list`);
    }
    assert.ok(golden.need === "any" || golden.need === "all", `${id}: need is "any" or "all"`);
    assert.equal(typeof golden.must_refuse, "boolean", `${id}: must_refuse`);
    for (const source of golden.sources) {
      assert.ok(byId.has(source), `${id} cites ${source}, which is not in world/help`);
    }
    for (const words of golden.evidence) {
      assert.ok(golden.sources.some((source) => byId.get(source)?.includes(words)), `${id}: no article it cites contains "${words}"`);
    }
    if (!golden.must_refuse && golden.sources.length > 0) {
      assert.ok(golden.evidence.length > 0, `${id} needs evidence, or a miss cannot be seen`);
    }
    for (const pattern of [...golden.must_mention, ...golden.must_not_mention]) {
      assert.doesNotThrow(() => new RegExp(pattern, "i"), `${id}: "${pattern}" is not a regular expression`);
    }
  }

  it("has about 48 articles whose front matter names the right id", () => {
    assert.ok(articles.length >= 44 && articles.length <= 52, `found ${articles.length} articles`);
    for (const { id, body } of articles) {
      assert.match(body, new RegExp(`^---\\nid: ${id}\\ntitle: .+\\nmodels: .+\\nupdated: \\d{4}-\\d{2}-\\d{2}\\n---\\n`, "u"), id);
    }
  });

  it("refers, inside articles, only to articles that exist", () => {
    for (const { id, body } of articles) {
      for (const [other] of body.matchAll(/HC-\d{3}/gu)) {
        assert.ok(byId.has(other), `${id} refers to ${other}, which does not exist`);
      }
    }
  });

  it("has golden questions that are well formed and whose evidence is in the articles they cite", () => {
    const golden = goldenIn("world/golden-questions.jsonl");
    assert.ok(golden.length >= 15, `found ${golden.length} golden questions`);
    assert.equal(new Set(golden.map(({ id }) => id)).size, golden.length, "an id is used twice");
    golden.forEach(checkGolden);
    assert.ok(golden.some(({ must_refuse }) => must_refuse), "at least one question must be handed over");
    assert.ok(golden.some(({ need, sources }) => need === "all" && sources.length >= 2), "at least one question needs two articles");
  });

  it("starts the student's own golden questions with a worked example that passes the same checks", () => {
    const mine = goldenIn("golden/my-questions.jsonl");
    assert.ok(mine.length >= 1);
    mine.forEach(checkGolden);
  });
});

function hasUv(): boolean {
  return spawnSync("uv", ["--version"], { encoding: "utf8" }).status === 0;
}

const kitIsPython = existsSync(join(STARTER_KIT_DIR, "pyproject.toml"));
const needsUv = !kitIsPython ? "the kit has no pyproject.toml yet" : hasUv() ? false : "uv was not found";

describe("the kit's own tests", { skip: needsUv }, () => {
  const work = needsUv === false ? mkdtempSync(join(tmpdir(), "rag-kit-")) : "";
  after(() => {
    if (work !== "") {
      rmSync(work, { recursive: true, force: true });
    }
  });

  /** Copy a project to a temporary folder, without what running it leaves behind, and run pytest there. */
  function pytest(source: string, name: string, files: string[]): { status: number | null; output: string } {
    const folder = join(work, name);
    if (!existsSync(folder)) {
      cpSync(source, folder, { recursive: true, filter: (path) => path === source || !/[\\/](?:\.venv|__pycache__|\.pytest_cache|\.env|\.model-cache)$/u.test(path) });
    }
    const env: NodeJS.ProcessEnv = {
      ...process.env,
      PYTHONDONTWRITEBYTECODE: "1",
      PYTHONUTF8: "1",
      // One environment for every run, outside the folders under test.
      UV_PROJECT_ENVIRONMENT: join(work, "environment"),
    };
    // The kit's tests must hold without a key, so take away any that is set here.
    delete env["ANTHROPIC_API_KEY"];
    const args = ["run", "--frozen", "pytest", "-q", "-p", "no:cacheprovider", ...files.map((file) => `tests/${file}`)];
    const result = spawnSync("uv", args, { cwd: folder, encoding: "utf8", env });
    return { status: result.status, output: `${result.stdout}${result.stderr}`.slice(-4000) };
  }

  it("the untouched kit passes the tests that check the kit itself", () => {
    const { status, output } = pytest(STARTER_KIT_DIR, "kit", ["test_kit.py"]);
    assert.equal(status, 0, output);
  });

  for (const file of TICKET_TESTS) {
    it(`the untouched kit fails ${file}, because that ticket is still to be built`, () => {
      const { status, output } = pytest(STARTER_KIT_DIR, "kit", [file]);
      // 1 means that the tests ran and some failed; 2 to 5 mean that pytest could not run them.
      assert.equal(status, 1, output);
    });
  }

  it("the reference build passes every test", { skip: existsSync(REFERENCE) ? false : "the reference build is instructor material" }, () => {
    const { status, output } = pytest(REFERENCE, "reference", []);
    assert.equal(status, 0, output);
  });
});
