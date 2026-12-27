"""The turn record: one line of JSON for every turn, with all that is needed to check the turn later.

The records go to runs/turns.jsonl. Each line stands alone, so open the file in any editor.
"""

import json
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from .config import RUNS_DIR

TURNS_FILE = RUNS_DIR / "turns.jsonl"


def turn_record(question: str, answer) -> dict:
    """What was asked, what was found, what came back and what it cost."""
    return {
        "time": datetime.now().astimezone().isoformat(timespec="seconds"),
        "question": question,
        "model": answer.model,
        "passages": [{"id": p.id, "score": round(p.score, 4)} for p in answer.passages],
        "answer": answer.text,
        "citations": [asdict(citation) for citation in answer.citations],
        "grounded": answer.grounded,
        "handed_over": answer.handed_over,
        "stop_reason": answer.stop_reason,
        "usage": answer.usage,
        "cost_usd": answer.cost_usd,
    }


def append_line(path: Path, record: dict) -> None:
    """Add one record to the end of a file, and make the file if it is not there yet."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record, ensure_ascii=False) + "\n")


def record_turn(question: str, answer) -> None:
    append_line(TURNS_FILE, turn_record(question, answer))
