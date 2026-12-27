"""The golden run: asks every golden question, and checks what was found and what was said.

    uv run python scripts/golden.py --retrieval-only    the retriever alone: no key and no cost
    uv run python scripts/golden.py                     the whole chatbot: calls the API

Four checks for each question. They compare strings, so a check can be wrong too:

    found      every piece of evidence is in the text of some retrieved passage
    cited      the citations point to the article that holds the answer
    said       the answer mentions what it must, and nothing that it must not
    refused    the answer hands over when it should, and only then

A full run writes runs/golden-<date>-<time>.jsonl, with all you need to read a failure.
"""

import argparse
import json
import re
import sys
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # so that supportbot is found

from supportbot.config import INDEX_DIR, ROOT, RUNS_DIR, TOP_K, WORLD_DIR, make_client
from supportbot.core import Answer, answer
from supportbot.embedder import LocalEmbedder
from supportbot.index import load_index
from supportbot.records import append_line, turn_record
from supportbot.retrieval import Passage, VectorRetriever

QUESTION_FILES = [WORLD_DIR / "golden-questions.jsonl", ROOT / "golden" / "my-questions.jsonl"]
MARKS = {True: "pass", False: "FAIL", None: "-"}  # None: the check does not apply to this question


def load_questions() -> list[dict]:
    """The company's golden questions, then your own if you have written any."""
    files = [path.read_text(encoding="utf-8") for path in QUESTION_FILES if path.exists()]
    return [json.loads(line) for text in files for line in text.split("\n") if line.strip()]


def plain(text: str) -> str:
    """One space between words and straight apostrophes, so that layout never decides a check."""
    return " ".join(text.replace("\u2019", "'").split())


def check_found(golden: dict, passages: list[Passage]) -> bool | None:
    texts = [plain(passage.text) for passage in passages]
    found = [any(plain(evidence) in text for text in texts) for evidence in golden["evidence"]]
    return all(found) if found else None


def check_cited(golden: dict, reply: Answer) -> bool | None:
    cited_articles = {citation.source.split("#")[0] for citation in reply.citations}
    cited = [article in cited_articles for article in golden["sources"]]
    if not cited:
        return None
    return all(cited) if golden["need"] == "all" else any(cited)


def check_said(golden: dict, reply: Answer) -> bool:
    missing, unwanted = missing_and_unwanted(golden, reply.text)
    return not missing and not unwanted


def missing_and_unwanted(golden: dict, text: str) -> tuple[list[str], list[str]]:
    """The patterns the answer should match and does not, and those it matches and should not."""

    def matches(pattern: str) -> bool:
        return bool(re.search(pattern, plain(text), re.IGNORECASE))

    missing = [pattern for pattern in golden["must_mention"] if not matches(pattern)]
    unwanted = [pattern for pattern in golden["must_not_mention"] if matches(pattern)]
    return missing, unwanted


def check_refused(golden: dict, reply: Answer) -> bool:
    if golden["must_refuse"]:
        return reply.handed_over and not reply.citations
    return not reply.handed_over


def run_checks(golden: dict, passages: list[Passage], reply: Answer | None) -> dict:
    """The four checks, or only the first when the model was not asked."""
    checks = {"found": check_found(golden, passages)}
    if reply:
        checks["cited"] = check_cited(golden, reply)
        checks["said"] = check_said(golden, reply)
        checks["refused"] = check_refused(golden, reply)
    return checks


def explain(golden: dict, checks: dict, passages: list[Passage], reply: Answer | None) -> list[str]:
    """For each failed check, what was wanted and what came instead."""
    reasons = []
    if checks["found"] is False:
        reasons.append(f"found: wanted {golden['evidence']} from {golden['sources']}")
        reasons.append(f"       got {', '.join(passage.id for passage in passages)}")
    if checks.get("cited") is False:
        cited = sorted({citation.source for citation in reply.citations}) or "nothing"
        reasons.append(f"cited: wanted {golden['need']} of {golden['sources']}, got {cited}")
    if checks.get("said") is False:
        missing, unwanted = missing_and_unwanted(golden, reply.text)
        reasons.append(f"said: missing {missing}, unwanted {unwanted}")
    if checks.get("refused") is False:
        wanted = "a hand-over that cites nothing" if golden["must_refuse"] else "an answer, not a hand-over"
        reasons.append(f"refused: wanted {wanted}")
    return reasons


def save(run_file: Path, golden: dict, checks: dict, reply: Answer) -> None:
    """One line of the run file: the checks, the turn record with every passage in full, the question."""
    record = turn_record(golden["question"], reply)
    record["passages"] = [asdict(passage) for passage in reply.passages]
    append_line(run_file, {"id": golden["id"], "checks": checks, **record, "golden": golden})


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the golden questions and check the results.")
    parser.add_argument("--retrieval-only", action="store_true", help="check only what is found")
    parser.add_argument("--k", type=int, default=TOP_K, help="how many passages to retrieve")
    options = parser.parse_args()

    retriever = VectorRetriever(load_index(INDEX_DIR), LocalEmbedder())
    client = None if options.retrieval_only else make_client()
    run_file = RUNS_DIR / f"golden-{datetime.now():%Y%m%d-%H%M%S}.jsonl"
    names = ["found"] if options.retrieval_only else ["found", "cited", "said", "refused"]

    sys.stdout.reconfigure(encoding="utf-8")  # a Windows pipe cannot take every character otherwise
    print(f"{'id':<5} {'category':<13} " + "".join(f"{name:<9}" for name in names) + "question")
    results, failures, replies = [], [], []
    for golden in load_questions():
        if options.retrieval_only:
            reply, passages = None, retriever.retrieve(golden["question"], options.k)
        else:
            reply = answer(golden["question"], [], client=client, retriever=retriever, k=options.k)
            passages = reply.passages
        checks = run_checks(golden, passages, reply)
        if reply:
            save(run_file, golden, checks, reply)
            replies.append(reply)
        results.append(checks)
        failures += [f"{golden['id']}  {reason}" for reason in explain(golden, checks, passages, reply)]
        marks = "".join(f"{MARKS[checks[name]]:<9}" for name in names)
        print(f"{golden['id']:<5} {golden['category']:<13} {marks}{golden['question'][:60]}", flush=True)

    print(f"\nWith {options.k} passages for each question:")
    for name in names:
        applied = [checks[name] for checks in results if checks[name] is not None]
        print(f"  {name:<8} {sum(applied)} of {len(applied)}")
    if failures:
        print("\nWhat failed:", *failures, sep="\n  ")
    if replies:
        tokens_in = sum(reply.usage["input_tokens"] for reply in replies)
        tokens_out = sum(reply.usage["output_tokens"] for reply in replies)
        cost = sum(reply.cost_usd for reply in replies)
        print(f"\n{tokens_in:,} tokens in, {tokens_out:,} tokens out, ${cost:.4f}")
        print(f"Saved in runs/{run_file.name}")


if __name__ == "__main__":
    main()
