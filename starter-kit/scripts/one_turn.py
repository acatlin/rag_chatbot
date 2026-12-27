"""One question to the model, with no documents: see what comes back, block by block, and its cost.

    uv run python scripts/one_turn.py "How often should I descale my Arc?"

It calls the API, for an estimated fraction of a cent. What it prints is also saved in runs/one-turn.txt.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # so that supportbot is found

from supportbot.config import EFFORT, MAX_TOKENS, MODEL, RUNS_DIR, make_client
from supportbot.cost import cost_usd


def describe(question: str, reply) -> str:
    """The whole turn in words: what was sent, each block that came back, and what it used."""
    lines = [f"Sent to {MODEL}: {question}", ""]
    for number, block in enumerate(reply.content, start=1):
        lines.append(f"Block {number} of {len(reply.content)}, type: {block.type}")
        if block.type == "text":
            lines.append(block.text)
        elif block.type == "thinking":
            lines.append("(The model thought first. The API leaves out the words unless you ask for them.)")
        lines.append("")
    usage = {"input_tokens": reply.usage.input_tokens, "output_tokens": reply.usage.output_tokens}
    lines += [
        f"Stop reason: {reply.stop_reason}",
        f"Usage: {usage['input_tokens']} tokens in, {usage['output_tokens']} tokens out",
        f"Cost: ${cost_usd(MODEL, usage):.6f}",
    ]
    return "\n".join(lines)


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    question = sys.argv[1]
    reply = make_client().messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        output_config={"effort": EFFORT},
        messages=[{"role": "user", "content": question}],
    )
    report = describe(question, reply)
    sys.stdout.reconfigure(encoding="utf-8")  # a Windows pipe cannot take every character otherwise
    print(report)
    RUNS_DIR.mkdir(exist_ok=True)
    (RUNS_DIR / "one-turn.txt").write_text(report + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
