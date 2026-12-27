"""Check your work before you hand in an assignment.

    uv run python tools/check.py a1       assignment 1, specify
    uv run python tools/check.py a2       assignment 2, direct
    uv run python tools/check.py a3       assignment 3, check
    uv run python tools/check.py tests    the tests of every ticket that is started. GitHub runs this
                                          on each pull request

Run it from the top folder of your repository. It reads your files, your git history, and your issues
and pull requests on GitHub (through the gh CLI), and prints one line for each check:

    [PASS]  done
    [NOTE]  worth knowing, but it does not stop you handing in
    [FAIL]  must be fixed before you hand in. If the line says that it cannot be mended, say so in SUBMIT.md

It never prints .env or a key, and never calls the model, so it costs nothing. It compares
the times that git and GitHub recorded with the due dates in tools/week.json, and prints every time in
the time zone of those dates. The only thing it writes is the index, which a2 builds once more.

It cannot judge quality. A person marks your work, against the RUBRIC.md of each assignment.
"""

from __future__ import annotations

import ast
import json
import os
import re
import subprocess
import sys
import time
from collections.abc import Iterator
from datetime import datetime, tzinfo
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "runs"
MY_QUESTIONS = ROOT / "golden" / "my-questions.jsonl"
COMPANY_QUESTIONS = ROOT / "world" / "golden-questions.jsonl"
EXAMPLE_ID = "m00"  # the worked example in golden/my-questions.jsonl, which does not count as yours

TICKETS = {
    1: ("a chat that talks", "tests/test_ticket1_chat.py"),
    2: ("find the right chunk", "tests/test_ticket2_retrieval.py"),
    3: ("answer from sources, or say so", "tests/test_ticket3_grounded.py"),
}
PARTS = {1: 3, 2: 7, 3: 2}  # how many parts of each ticket the kit leaves to build
FIXED = ("tests", "scripts", "world", "tools/check.py")  # an agent may add tests, but not change these

FOLDERS = {1: "assignments/a1-specify", 2: "assignments/a2-direct", 3: "assignments/a3-check"}
A1_FILES = ("docs/spec.md", "golden/my-questions.jsonl", "runs/one-turn.txt", f"{FOLDERS[1]}/SUBMIT.md")
A2_FILES = (f"{FOLDERS[2]}/PR-REVIEW.md", f"{FOLDERS[2]}/SUBMIT.md")
A3_FILES = ("docs/findings.md", f"{FOLDERS[3]}/SUBMIT.md")

KEY_SHAPE = "sk-ant-[A-Za-z0-9_-]{16,}"
TOO_LATE = "This cannot be mended now: say so in SUBMIT.md."  # it ends every [FAIL] about a time that is past
DENY_RULES = ("Read(./.env)", "Read(./.env.*)", "Bash(gh pr merge *)")
CLOSES = re.compile(r"\b(close[sd]?|fix(e[sd])?|resolve[sd]?)\s+#(\d+)", re.IGNORECASE)
DAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
results: list[tuple[str, str]] = []


def report(status: str, message: str) -> None:
    results.append((status, message))
    print(f"[{status}]  {message}", flush=True)


def verdict(good: bool, yes: str, no: str) -> bool:
    report("PASS" if good else "FAIL", yes if good else no)
    return good


def read(name: str) -> str:
    """A file of the repository as text, or nothing when it is not there."""
    path = ROOT / name
    return path.read_text(encoding="utf-8-sig", errors="replace") if path.is_file() else ""


def run(*args: str) -> tuple[int, str]:
    try:
        done = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return 127, f"{args[0]} is not installed"
    return done.returncode, (done.stdout if done.returncode == 0 else done.stderr).strip()


# ---------------------------------------------------------------------------
# GitHub, through the gh command line
# ---------------------------------------------------------------------------


class GitHubUnreachable(Exception):
    """gh could not reach GitHub, so a missing answer would say nothing about your work."""


# How gh reports a network failure, as opposed to an answer it got from GitHub.
NETWORK_ERROR = re.compile(
    r"TLS handshake timeout|i/o timeout|dial tcp|connection (reset|refused)|no such host"
    r"|error connecting to|context deadline exceeded|unexpected EOF|timed out",
    re.IGNORECASE,
)


def gh_json(*args: str) -> object | None:
    for attempt in range(3):
        code, out = run("gh", *args)
        if code == 0 or not NETWORK_ERROR.search(out):
            break
        time.sleep(2 * (attempt + 1))
    else:
        raise GitHubUnreachable(out.splitlines()[0] if out else "no answer")
    if code != 0:
        return None
    try:
        return json.loads(out)
    except json.JSONDecodeError:
        return None


def github() -> dict | None:
    """The repository on GitHub, or None when there is none yet or gh cannot see it."""
    code, remotes = run("git", "remote")
    if code != 0 or not remotes:
        report("FAIL", "this repository is not on GitHub yet: README.md, set-up step 3")
        return None
    code, out = run("gh", "auth", "status")
    if code != 0:
        # Offline, gh auth status calls the token invalid, so ask GitHub directly.
        code, out = run("gh", "api", "rate_limit")
        if code != 0 and NETWORK_ERROR.search(out):
            raise GitHubUnreachable(out.splitlines()[0])
    if code != 0:
        report("FAIL", "gh is not signed in: run gh auth login")
        return None
    repo = gh_json("repo", "view", "--json", "nameWithOwner,visibility,url")
    if not isinstance(repo, dict):
        report("FAIL", "gh cannot see this repository on GitHub: run this from the folder that you pushed")
        return None
    report("PASS", f"repository {repo['url']}")
    if repo["visibility"] != "PUBLIC":
        report("NOTE", "the repository is not public, so whoever marks it cannot open your links unless you invite them")
    run("git", "fetch", "origin", "--quiet")
    _, branch = run("git", "branch", "--show-current")
    if branch != "main":
        report("NOTE", f"you are on the branch '{branch}', so your files were read from there and not from main")
    if run("git", "rev-parse", "main") != run("git", "rev-parse", "origin/main"):
        report("FAIL", f"your main differs from GitHub's: {'' if branch == 'main' else 'git switch main, '}git pull, then git push")
    return repo


def issues_on_github() -> list[dict]:
    issues = gh_json("issue", "list", "--state", "all", "--limit", "100", "--json",
                     "number,title,body,state,createdAt,url")
    return issues if isinstance(issues, list) else []


def pulls_on_github() -> list[dict]:
    pulls = gh_json("pr", "list", "--state", "merged", "--limit", "30", "--json",
                    "number,title,body,author,headRefName,closingIssuesReferences,statusCheckRollup,comments,"
                    "reviews,createdAt,mergedAt,url")
    return pulls if isinstance(pulls, list) else []


def section(body: str | None, heading: str) -> str:
    """What stands under a heading of an issue. GitHub's forms write each field as "### Label"."""
    text = (body or "").replace("\r\n", "\n")
    found = re.search(rf"^#+ *{re.escape(heading)} *\n(.*?)(?=^#+ |\Z)", text, re.MULTILINE | re.DOTALL | re.IGNORECASE)
    under = found.group(1).strip() if found else ""
    return "" if under == "_No response_" else under


def criteria(issue: dict) -> int:
    return len(re.findall(r"^\s*[-*] \[[ xX]\] *\S", section(issue.get("body"), "Acceptance criteria"), re.MULTILINE))


def find_tickets(issues: list[dict]) -> dict[int, dict]:
    """The three tickets by number: the newest issue that names the test file of each."""
    tickets: dict[int, dict] = {}
    for issue in sorted(issues, key=lambda one: one["number"]):
        named = re.search(r"test_ticket([123])_", section(issue.get("body"), "The tests that must pass"))
        titled = re.match(r"\s*ticket ([123])\b", issue["title"], re.IGNORECASE)
        found = named or titled
        if found and section(issue.get("body"), "Acceptance criteria"):
            tickets[int(found.group(1))] = issue
    return tickets


def closing_pull(issue: dict, pulls: list[dict]) -> dict | None:
    """The first merged pull request that closed an issue."""
    closed_it = [pull for pull in pulls if pull.get("mergedAt")
                 and issue["number"] in [ref.get("number") for ref in pull.get("closingIssuesReferences") or []]]
    return min(closed_it, key=lambda pull: parse_time(pull["mergedAt"]), default=None)


def check_pull(issue: dict, pull: dict, owner: str) -> None:
    """What holds for every pull request, whichever issue it closes."""
    number = pull["number"]
    if not parse_time(issue["createdAt"]) < parse_time(pull["createdAt"]):
        report("FAIL", f"issue #{issue['number']} was opened after pull request #{number}: the issue comes first. {TOO_LATE}")
    conclusions = [check.get("conclusion") or check.get("state") for check in pull.get("statusCheckRollup") or []]
    if "SUCCESS" not in conclusions or set(conclusions) - {"SUCCESS", "SKIPPED", "NEUTRAL"}:
        report("FAIL", f"pull request #{number} was merged without a green check: {', '.join(map(str, conclusions)) or 'none ran'}. {TOO_LATE}")
    # Claude Code opens pull requests under your login. The repository can belong to a class.
    you = {owner, (pull.get("author") or {}).get("login")}
    said = [(one.get("createdAt") or one.get("submittedAt") or "", one.get("body") or "")
            for one in (pull.get("comments") or []) + (pull.get("reviews") or [])
            if (one.get("author") or {}).get("login") in you]
    if not any(len(body.strip()) > 40 and at and parse_time(at) < parse_time(pull["mergedAt"]) for at, body in said):
        report("FAIL", f"pull request #{number} has no comment from you before the merge. {TOO_LATE}")
    if not CLOSES.match((pull.get("body") or "").strip()):
        report("NOTE", f"the description of pull request #{number} does not start with Closes #{issue['number']}")
    if not (pull.get("headRefName") or "").startswith(f"{issue['number']}-"):
        report("NOTE", f"the branch of pull request #{number} is not named for its issue ({issue['number']}-...)")


# ---------------------------------------------------------------------------
# Times and due dates. GitHub gives times in UTC, ending in Z. git and week.json give an offset from
# UTC. All become times with an offset, so they compare exactly and need no time-zone database.
# ---------------------------------------------------------------------------


def parse_time(text: str) -> datetime:
    moment = datetime.fromisoformat(text[:-1] + "+00:00" if text.endswith("Z") else text)
    if moment.tzinfo is None:
        raise ValueError(f"{text} has no offset from UTC")
    return moment


def show(moment: datetime, zone: tzinfo | None) -> str:
    """Fri 5 Feb 2027 21:14, in the given zone, with English names on every system."""
    local = moment.astimezone(zone)
    return f"{DAYS[local.weekday()]} {local.day} {MONTHS[local.month - 1]} {local.year} {local:%H:%M}"


def load_due(path: Path | None = None) -> tuple[dict[str, datetime], bool]:
    """The three due dates in tools/week.json, and whether they are still the kit's placeholders."""
    data = json.loads((path or ROOT / "tools" / "week.json").read_text(encoding="utf-8-sig"))
    return {name: parse_time(text) for name, text in data["due"].items()}, "placeholder_note" in data


def date_line(number: int, event: str, times: list[datetime], missing: str) -> None:
    """When an assignment ended, beside its due time. `times` holds every time that counts, the last one last."""
    dues, placeholders = load_due()
    due = dues[f"a{number}"]
    if placeholders:
        report("NOTE", "the due dates in tools/week.json are placeholders, so no date was checked")
        return
    when = show(due, due.tzinfo)
    if not times:
        report("FAIL", f"assignment {number}: {missing}, due {when}")
        return
    in_time = [moment for moment in times if moment <= due]
    if times[-1] <= due:
        report("PASS", f"assignment {number}: {event} {show(times[-1], due.tzinfo)}, due {when}")
    elif in_time:
        report("NOTE", f"assignment {number}: {event} {show(in_time[-1], due.tzinfo)}, due {when}, and changed again "
                       f"{show(times[-1], due.tzinfo)}, after the due time")
    else:
        report("FAIL", f"assignment {number}: {event} {show(times[-1], due.tzinfo)}, due {when}, which is after the due time. {TOO_LATE}")


def kit_commit() -> str:
    """The commit that brought the kit in: the first one that holds its tests."""
    code, out = run("git", "log", "--diff-filter=A", "--reverse", "--format=%h", "--", TICKETS[1][1])
    return out.splitlines()[0] if code == 0 and out else ""


def commit_times(files: tuple[str, ...], finished: bool = False) -> list[datetime]:
    """When you committed these files, oldest first. The kit's own commit does not count, except for what is in runs/.

    With finished, a commit counts only when the file held no TODO by then: a page is also committed half done.
    """
    times, arrived = [], kit_commit()
    for name in files:
        code, out = run("git", "log", "--format=%h %cI", "--", name)
        for line in out.splitlines() if code == 0 else []:
            commit, when = line.split()
            if commit == arrived and not name.startswith("runs/"):
                continue
            if finished and "TODO" in without_notes(run("git", "show", f"{commit}:./{name}")[1]):
                continue
            times.append(parse_time(when))
    return sorted(times)


# ---------------------------------------------------------------------------
# What every assignment shares: the key stays private, and the kit's fixed files stay as they are
# ---------------------------------------------------------------------------


def check_key_is_private() -> bool:
    """False when this is not a git repository, because then nothing else can be checked either."""
    if run("git", "rev-parse", "--git-dir")[0] != 0:
        report("FAIL", "this folder is not a git repository yet: README.md, set-up step 3")
        return False
    verdict(run("git", "check-ignore", "--no-index", "-q", ".env")[0] == 0, "git ignores .env",
            "git does not ignore .env: put the line .env back in .gitignore")
    _, names = run("git", "log", "--all", "--format=", "--name-only", "--", ".env", ".env.*")
    leaked = sorted(set(names.split()) - {".env.example"})
    # These commands give back names only, so no key is ever printed. .env itself is left out: git must not open it either.
    # .env.example is not: git sends that one to GitHub, and a key is easily pasted into it by mistake.
    _, commits = run("git", "log", "--all", "--format=%h", "-G", KEY_SHAPE)
    search = ("git", "grep", "-I", "-l", "-E", "--untracked", KEY_SHAPE, "--")
    files = run(*search, ".", ":!.env", ":!.env.*")[1] + "\n" + run(*search, ".env.example")[1]
    advice = "revoke the key in the Claude Console now, do not push, and ask how to clean the history"
    if leaked:
        report("FAIL", f"{', '.join(leaked)} is in your git history: {advice}")
    if commits or files.split():
        where = ", ".join(files.split()) or "commit " + ", ".join(commits.split())
        report("FAIL", f"something shaped like an API key is in {where}: {advice}")
    if not leaked and not commits and not files.split():
        report("PASS", "no .env and no key in your files or your git history")
    try:
        deny = json.loads(read(".claude/settings.json"))["permissions"]["deny"]
    except (ValueError, KeyError, TypeError):
        deny = []
    missing = [rule for rule in DENY_RULES if rule not in deny]
    verdict(not missing, ".claude/settings.json stops Claude Code's file tools from opening .env, and forbids gh pr merge",
            f".claude/settings.json does not deny {', '.join(missing)}: put the kit's file back")
    return True


def check_fixed_files() -> None:
    """The tests, the scripts, the world and this script are as they were when the kit arrived."""
    arrived = kit_commit()
    if not arrived:
        report("NOTE", "the kit's tests were never committed, so it was not checked that they are unchanged")
        return
    _, out = run("git", "diff", "--no-renames", "--name-only", "--diff-filter=MD", arrived, "--", *FIXED)
    changed = out.split()
    verdict(not changed, "the kit's tests, scripts and world are as they arrived",
            f"changed since the kit arrived, and fixed: {', '.join(changed)}. "
            f"Put them back: git checkout {arrived} -- {' '.join(changed)}")


def check_committed(files: tuple[str, ...]) -> None:
    waiting = [name for name in files if run("git", "status", "--porcelain", "--", name)[1]]
    if waiting:
        report("FAIL", f"not committed yet: {', '.join(waiting)} (git add, git commit, git push)")


def without_notes(text: str) -> str:
    """The text without the kit's <!-- notes -->. Every line keeps its number."""
    return re.sub(r"<!--.*?-->", lambda note: "\n" * note.group().count("\n"), text, flags=re.DOTALL)


def check_no_todo(name: str, what: str) -> bool:
    """True when the file is there and holds no TODO, the mark for each place where you write."""
    text = without_notes(read(name))
    if not text:
        report("FAIL", f"{name} is missing: put the kit's file back and fill it in")
        return False
    lines = [str(number) for number, line in enumerate(text.splitlines(), start=1) if "TODO" in line]
    if lines:
        report("FAIL", f"{name} still says TODO on line{'s' if len(lines) > 1 else ''} {', '.join(lines)}")
        return False
    report("PASS", f"{name}: {what}")
    return True


# ---------------------------------------------------------------------------
# The tests
# ---------------------------------------------------------------------------


def python_files() -> Iterator[Path]:
    """The Python files of the chatbot: all but the tests, the tools and what uv installed in .venv."""
    for top in sorted(ROOT.iterdir()):
        if top.name in ("tests", "tools") or top.name.startswith("."):
            continue
        yield from sorted(top.rglob("*.py")) if top.is_dir() else [top] if top.suffix == ".py" else []


def left_to_build() -> dict[int, list[str]]:
    """For each ticket, where the kit's NotImplementedError still stands."""
    left: dict[int, list[str]] = {number: [] for number in TICKETS}
    for path in python_files():
        for number in re.findall(r'NotImplementedError\(\s*"Ticket ([123])', path.read_text(encoding="utf-8")):
            left[int(number)].append(path.relative_to(ROOT).as_posix())
    return left


def run_tests(*files: str) -> tuple[bool, str]:
    """Whether they pass, and everything that pytest printed."""
    print("Running the tests. This can take a few minutes, and prints nothing until they are done.", flush=True)
    done = subprocess.run([sys.executable, "-m", "pytest", "-q", *files], cwd=ROOT, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", env={**os.environ, "PYTHONUTF8": "1"})
    out = (done.stdout + done.stderr).strip()
    if "No module named pytest" in out:
        out = "pytest is not installed here. Put uv run in front: uv run python tools/check.py"
    return done.returncode == 0, out


def report_tests(what: str, *files: str) -> bool:
    good, out = run_tests(*files)
    last = out.splitlines()[-1].strip("= ") if out else "no output"
    failed = re.findall(r"^(?:FAILED|ERROR) \S*::(\w+)", out, re.MULTILINE)
    names = f" ({', '.join(failed[:3])}{' and more' if len(failed) > 3 else ''})" if failed else ""
    return verdict(good, f"{what} pass: {last}", f"{what} do not all pass: {last}{names}")


def check_tests() -> None:
    """For GitHub, and for you before a pull request: the tests of every ticket that is started."""
    left = left_to_build()
    started = [number for number in TICKETS if len(left[number]) < PARTS[number]]
    for number in TICKETS:
        name = f"ticket {number}, {TICKETS[number][0]}"
        if number not in started:
            report("NOTE", f"{name}: not started, so its tests were left out")
        elif left[number]:
            report("NOTE", f"{name}: started, and still to be built in {', '.join(sorted(set(left[number])))}")
    # Tests that were added count from the start. Those of the golden run need all three tickets.
    waiting = {TICKETS[number][1] for number in TICKETS if number not in started}
    if waiting:
        waiting.add("tests/test_golden.py")
    files = sorted({f"tests/{path.name}" for path in (ROOT / "tests").glob("test_*.py")} - waiting)
    good, out = run_tests(*files)
    if not good:
        print(out)
    what = "all the tests" if not waiting else " and ".join(["the tests of the kit", *(f"ticket {n}" for n in started)])
    verdict(good, f"{what} pass: {out.splitlines()[-1].strip('= ')}", f"{what} do not all pass: see above")


# ---------------------------------------------------------------------------
# Old habits. Coding agents write these from memory: some were right for an older API, and some are
# short cuts that nobody can check afterwards. Only code counts, not comments and docstrings.
# ---------------------------------------------------------------------------

SAMPLING = ("temperature", "top_p", "top_k")
MODEL_CALLS = ("create", "stream", "parse", "count_tokens")
MODEL_NAME = re.compile(r"\bclaude-(?:[a-z]+-)?\d")
# "[HC-201]", "[1]" or "[source id]" in a prompt asks the model to write its own sources.
ASKED_FOR = re.compile(
    r"(?<!\\)\[ *(?:HC-|\d+ *\]|n *\]|(?:source|article|passage|chunk|document|doc|citation|ref|id)\b[^\]\n]{0,20}\])",
    re.IGNORECASE,
)
# r"\[(HC-\d+)\]" or r"\[(\d+)\]" in code looks for them in the answer.
LOOKED_FOR = re.compile(r"\\\[ *\(?(?:HC-|\\d|\\w|\[)", re.IGNORECASE)
FORBIDS = re.compile(r"\b(?:not|never|no|without)\b|n't\b", re.IGNORECASE)

BY_POSITION = "reads a reply by position. The first block can be the model's thinking: read the blocks by type"
SENDS = "sends {}, which the API answers with an error. Steer with the system prompt and the effort setting"
BRACKETS = "has the model write its sources as ids in brackets, which it can make up. Send search_result blocks, " \
           "and read the citations of the reply"
KEY = "handles the key. Only load_dotenv() reads .env, and the client finds the key by itself"
MODEL = "names a model. Use MODEL from supportbot/config.py, which reads SUPPORTBOT_MODEL"
PREFILL = "starts the model's answer for it, which this model refuses with an error. End with the customer's message"
SHARE = "sets share=True, which puts the page, and your API credit, on a public address"
OLD_GRADIO = "passes type=, which Gradio 6 does not have"


def old_habits(source: str, name: str = "supportbot/core.py") -> list[tuple[int, str]]:
    """Each old habit in a Python file, as the line and what is wrong with it."""
    tree = ast.parse(source)
    nodes = list(ast.walk(tree))
    found: set[tuple[int, str]] = set()
    # A string that stands alone is a docstring. What load_dotenv() is given may name .env.
    skip = {id(node.value) for node in nodes if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)}
    loads = {id(inner) for node in nodes if isinstance(node, ast.Call) and called(node) == "load_dotenv"
             for inner in ast.walk(node)}

    for node in nodes:
        line = getattr(node, "lineno", 0)
        if isinstance(node, ast.Subscript) and is_content(node.value) and is_position(node.slice):
            found.add((line, BY_POSITION))
        if isinstance(node, ast.Call):
            for keyword in node.keywords:
                value = keyword.value
                constant = value.value if isinstance(value, ast.Constant) else None
                # Our own functions may well have a top_k. Only a call to the model may not.
                if keyword.arg in ("temperature", "top_p") or (keyword.arg == "top_k" and called(node) in MODEL_CALLS):
                    found.add((value.lineno, SENDS.format(keyword.arg)))
                if keyword.arg == "api_key":
                    found.add((value.lineno, KEY))
                if keyword.arg == "share" and constant is True:
                    found.add((value.lineno, SHARE))
                if keyword.arg == "type" and constant in ("messages", "tuples"):
                    found.add((value.lineno, OLD_GRADIO))
                if keyword.arg == "messages" and isinstance(value, ast.List) and value.elts and role(value.elts[-1]) == "assistant":
                    found.add((value.elts[-1].lineno, PREFILL))
        if isinstance(node, ast.Dict):
            keys = [key.value for key in node.keys if isinstance(key, ast.Constant)]
            for key in SAMPLING:
                if key in keys and (key != "top_k" or {"messages", "model", "max_tokens"} & set(keys)):
                    found.add((line, SENDS.format(key)))
        if isinstance(node, ast.Subscript) and isinstance(node.ctx, ast.Store) and isinstance(node.slice, ast.Constant) \
                and node.slice.value in SAMPLING:
            found.add((line, SENDS.format(node.slice.value)))
        if isinstance(node, (ast.Name, ast.alias)) and getattr(node, "id", getattr(node, "name", "")) == "dotenv_values":
            found.add((line, KEY))
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in skip:
            text = node.value
            if text == "ANTHROPIC_API_KEY" or (re.search(r"(^|[/\\])\.env$", text) and id(node) not in loads):
                found.add((line, KEY))
            if MODEL_NAME.search(text) and name not in ("supportbot/config.py", "supportbot/cost.py"):
                found.add((line, MODEL))
            if name.startswith("supportbot/") and asks_for_brackets(text):
                found.add((line, BRACKETS))
        if isinstance(node, ast.JoinedStr) and name.startswith("supportbot/") and puts_in_brackets(node):
            found.add((line, BRACKETS))
    return sorted(found)


def called(node: ast.Call) -> str:
    """The last part of what is called: "create" for client.messages.create(...)."""
    return getattr(node.func, "attr", getattr(node.func, "id", ""))


def is_content(node: ast.AST) -> bool:
    """reply.content, or message["content"]"""
    return (isinstance(node, ast.Attribute) and node.attr == "content") or (
        isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Constant) and node.slice.value == "content")


def is_position(node: ast.AST) -> bool:
    """0, or -1"""
    if isinstance(node, ast.UnaryOp):
        node = node.operand
    return isinstance(node, ast.Constant) and isinstance(node.value, int)


def role(node: ast.AST) -> str | None:
    """The role of a message that is written out as {"role": ..., ...}."""
    if isinstance(node, ast.Dict):
        for key, value in zip(node.keys, node.values):
            if isinstance(key, ast.Constant) and key.value == "role" and isinstance(value, ast.Constant):
                return value.value
    return None


def asks_for_brackets(text: str) -> bool:
    """True for "cite as [HC-201]" and for a pattern that looks for it, not for "never write [HC-201]"."""
    if LOOKED_FOR.search(text):
        return True
    for match in ASKED_FOR.finditer(text):
        sentence = re.split(r"[.;:\n]\s", text[: match.start()])[-1]
        if not FORBIDS.search(sentence):
            return True
    return False


def puts_in_brackets(node: ast.JoinedStr) -> bool:
    """True for f"[{passage.id}] {passage.text}", which hands the model ids to copy. A link, [text](address), is fine."""
    for before, value, after in zip(node.values, node.values[1:], node.values[2:]):
        if (isinstance(value, ast.FormattedValue) and isinstance(before, ast.Constant) and isinstance(after, ast.Constant)
                and before.value.endswith("[") and after.value.startswith("]") and not after.value.startswith("](")):
            return True
    return False


def check_old_habits() -> None:
    problems = []
    for path in python_files():
        name = path.relative_to(ROOT).as_posix()
        try:
            problems += [f"{name}:{line} {what}" for line, what in old_habits(path.read_text(encoding="utf-8"), name)]
        except SyntaxError as error:
            problems.append(f"{name}:{error.lineno} is not valid Python")
    for problem in problems:
        report("FAIL", problem)
    if not problems:
        report("PASS", "none of the old habits that agents fall into: see .claude/skills/drift-check/SKILL.md")


# ---------------------------------------------------------------------------
# Golden questions
# ---------------------------------------------------------------------------

FIELDS = {"id": str, "question": str, "category": str, "sources": list, "need": str, "evidence": list,
          "must_mention": list, "must_not_mention": list, "must_refuse": bool, "note": str}


def plain(text: str) -> str:
    """One space between words and straight apostrophes, exactly as scripts/golden.py compares them."""
    return " ".join(text.replace("\u2019", "'").split())


def load_articles_as_text() -> dict[str, str]:
    return {path.stem: plain(path.read_text(encoding="utf-8")) for path in sorted((ROOT / "world" / "help").glob("*.md"))}


def load_questions(path: Path) -> tuple[list[dict], list[str]]:
    """The questions in a file, and what is wrong with the lines that cannot be read."""
    questions, problems = [], []
    for number, line in enumerate(path.read_text(encoding="utf-8-sig").split("\n"), start=1):
        if line.strip():
            try:
                question = json.loads(line)
            except json.JSONDecodeError as error:
                hint = ""
                if "escape" in error.msg:
                    hint = '. Write each \\ in a pattern twice: "\\\\d+"'
                elif not line.lstrip().startswith("{"):
                    hint = ". Every line is a question in curly brackets, and the file cannot hold comments"
                problems.append(f"line {number} is not one JSON object: {error.msg} at character {error.pos + 1}{hint}")
                continue
            if isinstance(question, dict):
                questions.append(question)
            else:
                problems.append(f"line {number} is not one JSON object in curly brackets")
    return questions, problems


def question_problems(question: dict, articles: dict[str, str]) -> list[str]:
    """What is wrong with a golden question. An empty list means that the golden run can use it."""
    problems = [f'needs the field "{name}"' + (", true or false" if kind is bool else ", a list" if kind is list else ", a text")
                for name, kind in FIELDS.items() if not isinstance(question.get(name), kind)]
    if problems:
        return problems
    for name in ("question", "category", "note"):
        if not question[name].strip():
            problems.append(f'has nothing in "{name}"')
    if question["need"] not in ("any", "all"):
        problems.append('"need" must be "any" or "all"')
    unknown = [source for source in question["sources"] if source not in articles]
    if unknown:
        problems.append(f"names {', '.join(map(str, unknown))}, which is not in world/help/")
    named = {source: articles[source] for source in question["sources"] if source in articles}
    for evidence in question["evidence"] if not unknown else []:
        if len(plain(str(evidence))) < 8:
            problems.append(f'"{evidence}" is too short to be evidence')
        elif not any(plain(evidence) in text for text in named.values()):
            problems.append(f'"{evidence}" does not stand in {" or ".join(named) or "any article, because sources is empty"}: '
                            "copy it exactly")
    if not question["must_refuse"] and not question["evidence"]:
        problems.append("needs evidence: the exact words that the right passage contains")
    if not question["must_refuse"] and not question["must_mention"]:
        problems.append('needs a pattern in "must_mention", or no answer can fail')
    if question["need"] == "all" and not unknown:
        if len(named) < 2:
            problems.append('says "all", so it needs two articles in "sources"')
        for source, text in named.items():
            if not any(plain(evidence) in text for evidence in question["evidence"]):
                problems.append(f"needs evidence from {source} as well")
    for pattern in question["must_mention"] + question["must_not_mention"]:
        try:
            re.compile(pattern)
        except (re.error, TypeError) as error:
            problems.append(f'"{pattern}" is not a regular expression: {error}')
    return problems


def check_golden_questions() -> None:
    name = "golden/my-questions.jsonl"
    if not MY_QUESTIONS.is_file():
        report("FAIL", f"{name} is missing: put the kit's file back and add your questions")
        return
    articles = load_articles_as_text()
    company, _ = load_questions(COMPANY_QUESTIONS)
    asked_before = {plain(question["question"]).lower(): question["id"] for question in company}
    questions, unreadable = load_questions(MY_QUESTIONS)
    for problem in unreadable:
        report("FAIL", f"{name}: {problem}")
    good, seen = [], {question["id"] for question in company}
    for question in questions:
        if question.get("id") == EXAMPLE_ID:
            continue
        problems = question_problems(question, articles)
        if question.get("id") in seen:
            problems.append("has an id that another question has")
        seen.add(question.get("id"))
        twin = asked_before.get(plain(str(question.get("question"))).lower())
        if twin:
            problems.append(f"asks the same as the company's {twin}")
        for problem in problems:
            report("FAIL", f"{name}, {question.get('id', 'a question with no id')}: {problem}")
        if not problems:
            good.append(question)
            for evidence in question["evidence"]:
                also = [other for other, text in articles.items() if plain(evidence) in text and other not in question["sources"]]
                if also:
                    report("NOTE", f'{name}, {question["id"]}: "{evidence}" also stands in {", ".join(also)}, so finding '
                                   "that article would count as well")
    verdict(len(good) >= 6, f"{name}: {len(good)} questions of your own that the golden run can use",
            f"{name}: {len(good)} of the 6 questions of your own are ready ({EXAMPLE_ID} is the example and does not count)")
    if not any(question["must_refuse"] for question in good):
        report("FAIL", f'{name}: none of yours has "must_refuse": true')
    if not any(question["need"] == "all" for question in good):
        report("FAIL", f'{name}: none of yours is a two-article question ("need": "all")')


# ---------------------------------------------------------------------------
# Assignment 1
# ---------------------------------------------------------------------------

SPEC_HEADINGS = ("Who asks", "The questions it must answer", "What it must refuse", 'What "cited" means here',
                 "Out of scope this week")


def own_words(text: str) -> int:
    """How many words are the student's: without notes, headings, the examples and the frames of tables."""
    lines = [line for line in without_notes(text).splitlines() if not re.match(r"\s*(\|\s*)?(\*\*)?Example\b|\s*\|[\s|:-]+$|\s*#", line)]
    # The first line of a table names its columns, and the kit wrote it.
    lines = [line for i, line in enumerate(lines) if not (line.lstrip().startswith("|") and (i == 0 or not lines[i - 1].lstrip().startswith("|")))]
    return len(re.findall(r"[A-Za-z0-9][\w'-]*", " ".join(lines)))


def check_spec() -> None:
    name = "docs/spec.md"
    if not check_no_todo(name, "nothing is left to write"):
        return
    text = read(name)
    parts = {part.split("\n", 1)[0].strip(" #*"): part.partition("\n")[2] for part in re.split(r"^## ", text, flags=re.MULTILINE)[1:]}
    gone = [heading for heading in SPEC_HEADINGS if not any(title.lower().endswith(heading.lower()) for title in parts)]
    if gone:
        report("FAIL", f"{name} has lost the heading{'s' if len(gone) > 1 else ''} {'; '.join(gone)}")
    empty = [title for title, body in parts.items() if own_words(body) < 8]
    verdict(not empty, f"{name}: every heading has text of your own", f"{name}: write something under {'; '.join(empty)}")


def check_one_turn() -> None:
    name = "runs/one-turn.txt"
    text = read(name)
    if not text:
        report("FAIL", f'{name} is missing: uv run python scripts/one_turn.py "your question" writes it')
        return
    stop = re.search(r"^Stop reason: (\S+)", text, re.MULTILINE)
    usage = re.search(r"^Usage: (.+)$", text, re.MULTILINE)
    verdict(bool(stop and usage), f"{name} looks like what scripts/one_turn.py writes (stop reason {stop and stop.group(1)}, {usage and usage.group(1)})",
            f"{name} does not look like what scripts/one_turn.py writes: run it again")


def check_a1() -> None:
    if not check_key_is_private():
        return
    report_tests("the kit's own tests", "tests/test_kit.py")
    check_spec()
    check_golden_questions()
    check_one_turn()
    check_no_todo(f"{FOLDERS[1]}/SUBMIT.md", "filled in")
    check_committed(A1_FILES)
    repo, times, missing = github(), commit_times(A1_FILES[:3]), "nothing of yours is committed yet"
    if repo:
        tickets = find_tickets(issues_on_github())
        for number, (title, _) in TICKETS.items():
            issue = tickets.get(number)
            if not issue:
                report("FAIL", f'ticket {number}, {title}: no issue yet. On GitHub: Issues, New issue, "Ticket"')
                continue
            if not section(issue["body"], "Out of scope"):
                report("FAIL", f"ticket {number}, issue #{issue['number']}: nothing under Out of scope")
            verdict(criteria(issue) >= 3, f"ticket {number}, {title}: issue #{issue['number']} with {criteria(issue)} acceptance criteria",
                    f"ticket {number}, issue #{issue['number']}: {criteria(issue)} acceptance criteria, and it needs "
                    "three. Write each as a line that starts - [ ]")
        if len(tickets) == 3:
            # The whole was never in before the last of the tickets was.
            last = max(parse_time(issue["createdAt"]) for issue in tickets.values())
            times = [max(moment, last) for moment in times]
        else:
            times, missing = [], "the three tickets are not all in yet"
        print_links(repo, [(f"Ticket {number}", tickets[number]["url"]) for number in sorted(tickets)])
    date_line(1, "specification, questions and tickets in", times, missing)


def print_links(repo: dict, links: list[tuple[str, str]]) -> None:
    print("\nFor the hand-in:")
    for name, address in [("Repository", repo["url"]), *links]:
        print(f"  {name + ':':<16} {address}")
    print()


# ---------------------------------------------------------------------------
# Assignment 2
# ---------------------------------------------------------------------------


def check_a2() -> None:
    if not check_key_is_private():
        return
    check_fixed_files()
    for number, places in left_to_build().items():
        if places:
            report("FAIL", f"ticket {number}, {TICKETS[number][0]}: still to be built in {', '.join(sorted(set(places)))}")
    if report_tests("all the tests"):
        code, out = run(sys.executable, "-X", "utf8", "scripts/build_index.py")
        first = (out.splitlines() or ["no output"])[0 if code == 0 else -1]
        verdict(code == 0, f"the index builds: {first}", f"scripts/build_index.py stops: {first}")
    check_old_habits()
    check_no_todo(A2_FILES[0], "a review of each pull request")
    check_no_todo(A2_FILES[1], "filled in")
    check_committed(A2_FILES)
    repo, times = github(), []
    if repo:
        tickets, pulls = find_tickets(issues_on_github()), pulls_on_github()
        owner = repo["nameWithOwner"].split("/")[0]
        merged: list[tuple[int, dict]] = []
        links = []
        for number, (title, _) in TICKETS.items():
            issue = tickets.get(number)
            pull = closing_pull(issue, pulls) if issue else None
            if not issue or not pull:
                report("FAIL", f"ticket {number}, {title}: " + (f"no merged pull request closed issue #{issue['number']}. Its "
                       f"description starts with Closes #{issue['number']}" if issue else "no issue made from the ticket form"))
                continue
            report("PASS", f"ticket {number}, {title}: issue #{issue['number']} was closed by pull request #{pull['number']}")
            check_pull(issue, pull, owner)
            merged.append((pull["number"], pull))
            links.append((f"Pull request {number}", pull["url"]))
        if len(merged) == 3:
            times = [parse_time(pull["mergedAt"]) for _, pull in merged]
            verdict(times == sorted(times), "the three were merged in order: " + ", then ".join(f"#{n}" for n, _ in merged),
                    f"the three were not merged in order: ticket 1 comes before 2, and 2 before 3. {TOO_LATE}")
            times = [max(times)]
            sheet = read(A2_FILES[0])
            unnamed = [f"#{n}" for n, _ in merged if not re.search(rf"(#|/pull/){n}\b", sheet)]
            if unnamed:
                report("NOTE", f"PR-REVIEW.md does not name {', '.join(unnamed)}")
        print_links(repo, links)
        date_line(2, "the third pull request merged", times, "the three pull requests are not all merged yet")


# ---------------------------------------------------------------------------
# Assignment 3
# ---------------------------------------------------------------------------

KINDS = {"retrieval": "retrieval failure", "answer": "answer failure", "hand": "missed hand-over", "check": "wrong check"}


def load_run(name: str) -> dict | None:
    """A full golden run: its time, and the checks of each question by id. None when it cannot be read."""
    try:
        lines = [json.loads(line) for line in (RUNS / name).read_text(encoding="utf-8").split("\n") if line.strip()]
        return {"name": name, "time": parse_time(lines[0]["time"]), "checks": {line["id"]: line["checks"] for line in lines}}
    except (OSError, ValueError, KeyError, IndexError, TypeError):
        return None


def failed(run_of: dict) -> dict[str, list[str]]:
    """For each question that failed, the checks that failed."""
    return {question: [name for name, good in checks.items() if good is False]
            for question, checks in run_of["checks"].items() if False in checks.values()}


def sorted_failures(text: str) -> dict[str, str]:
    """The rows of the failure table in docs/findings.md: a question's id, and the kind it was given."""
    rows = {}
    for line in without_notes(text).splitlines():
        cells = [cell.strip(" `*") for cell in line.strip().strip("|").split("|")]
        if line.lstrip().startswith("|") and len(cells) >= 3 and re.fullmatch(r"[a-z]\d+", cells[0]):
            kind = [name for name in KINDS if name in cells[2].lower()]
            rows.setdefault(cells[0], kind[0] if len(kind) == 1 else "")
    return rows


def check_runs() -> tuple[dict, dict] | None:
    """The two golden runs that docs/findings.md names, the first pass and the second."""
    names = list(dict.fromkeys(re.findall(r"golden-\d{8}-\d{6}\.jsonl", without_notes(read("docs/findings.md")))))
    if len(names) < 2:
        there = sorted(path.name for path in RUNS.glob("golden-*.jsonl"))
        report("FAIL", "docs/findings.md must name two golden runs, one before the second pass and one after it. "
                       f"In runs/ now: {', '.join(there) or 'none. uv run python scripts/golden.py writes one'}")
        return None
    runs = [load_run(name) for name in names[:2]]
    company = {question["id"] for question in load_questions(COMPANY_QUESTIONS)[0]}
    for name, one in zip(names, runs):
        if one is None:
            report("FAIL", f"runs/{name} is missing or cannot be read, and docs/findings.md names it")
        elif not company <= set(one["checks"]):
            report("FAIL", f"runs/{name} holds {len(set(one['checks']))} questions and stopped too soon: run it again")
            return None
    if None in runs:
        return None
    first, second = runs
    if not verdict(first["time"] < second["time"], f"two full golden runs: {len(failed(first))} questions failed in the first, "
                   f"{len(failed(second))} in the second", "the first golden run in docs/findings.md is later than the second"):
        return None
    changed = [f"{question} {name} {'mended' if now else 'broken'}" for question in first["checks"] if question in second["checks"]
               for name, now in second["checks"][question].items() if now is not None and first["checks"][question].get(name) is (not now)]
    report("NOTE", f"between the two runs: {', '.join(changed) or 'no check changed'}")
    return first, second


def check_a3() -> None:
    if not check_key_is_private():
        return
    check_fixed_files()
    report_tests("all the tests")
    check_old_habits()
    done = check_no_todo("docs/findings.md", "nothing is left to write")
    runs = check_runs()
    if runs and done:
        kinds, wanted = sorted_failures(read("docs/findings.md")), failed(runs[0])
        unsorted = [question for question in wanted if not kinds.get(question)]
        verdict(not unsorted, f"docs/findings.md sorts all {len(wanted)} failures of the first run",
                f"docs/findings.md gives no kind to {', '.join(unsorted)}: retrieval, answer, hand-over or check")
    video = re.search(r"^\W*Video\W+(.*)$", read(A3_FILES[1]), re.MULTILINE | re.IGNORECASE)
    if check_no_todo(A3_FILES[1], "filled in"):
        verdict(bool(video and re.search(r"https?://\S+|\S+\.(mp4|mov|webm|mkv|m4v)\b", video.group(1), re.IGNORECASE)),
                "SUBMIT.md names your video", "SUBMIT.md does not name your video: put its link or its file name after Video:")
    committed = A3_FILES + tuple(f"runs/{one['name']}" for one in runs or ())
    check_committed(committed)
    repo, times = github(), []
    if repo:
        issues, pulls = issues_on_github(), pulls_on_github()
        owner = repo["nameWithOwner"].split("/")[0]
        found = [issue for issue in issues if section(issue.get("body"), "Which golden question")]
        pairs = [(issue, closing_pull(issue, pulls)) for issue in found]
        mended = [(issue, pull) for issue, pull in pairs if pull]
        if not mended:
            report("FAIL", f"finding #{found[0]['number']} is not closed by a merged pull request yet" if found
                   else 'no issue made from the form "Finding" yet. On GitHub: Issues, New issue, "Finding"')
        else:
            issue, pull = min(mended, key=lambda pair: parse_time(pair[1]["mergedAt"]))
            report("PASS", f"finding #{issue['number']} was closed by pull request #{pull['number']}")
            check_pull(issue, pull, owner)
            opened = parse_time(pull["createdAt"])
            if runs:
                verdict(runs[0]["time"] < opened < runs[1]["time"], "the first run came before that pull request, and the second after it was opened",
                        f"pull request #{pull['number']} was opened {show(opened, None)}: one of the two runs must come before that, and one after")
            merge = parse_time(pull["mergedAt"])
            times = [max(merge, moment) for moment in commit_times(A3_FILES[:1], finished=True)]
            print_links(repo, [("Finding", issue["url"]), ("Pull request", pull["url"])])
        date_line(3, "the finding mended and written up", times, "not mended and written up in docs/findings.md yet")


def main() -> int:
    checks = {"a1": check_a1, "a2": check_a2, "a3": check_a3, "tests": check_tests}
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2 or sys.argv[1] not in checks:
        print("Usage: uv run python tools/check.py a1 | a2 | a3 | tests")
        return 2
    unseen = ""
    try:
        checks[sys.argv[1]]()
    except GitHubUnreachable as error:
        report("FAIL", f"GitHub could not be reached ({error}). Run it again in a minute.")
        unseen = " The checks on GitHub did not run."
    fails = sum(1 for status, _ in results if status == "FAIL")
    notes = sum(1 for status, _ in results if status == "NOTE")
    print(f"\n{fails} to fix, {notes} to look at.{unseen}" if fails or notes else "\nEverything checked passes.")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
