"""The settings, in one place: the model, the company's folder, and where things are kept.

SUPPORTBOT_MODEL and SUPPORTBOT_WORLD can be set in .env or in the terminal. The rest is changed here.
"""

import os
import re
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent

# Puts the API key where the Anthropic client looks for it. Nothing else in the project reads .env.
load_dotenv(ROOT / ".env")

MODEL = os.environ.get("SUPPORTBOT_MODEL") or "claude-haiku-5-5"
EFFORT = "low"  # how much the model thinks before it writes
MAX_TOKENS = 2048  # the most it may produce in one reply, its thinking included
TOP_K = 8  # how many passages the retriever returns for a question

# The company: its help centre, its policy and its golden questions.
WORLD_DIR = ROOT / (os.environ.get("SUPPORTBOT_WORLD") or "world")
HELP_DIR = WORLD_DIR / "help"
POLICY = (WORLD_DIR / "policies.md").read_text(encoding="utf-8")

# Every hand-over gives this address, so finding it in a reply is how the app knows one.
SUPPORT_ADDRESS = re.search(r"[\w.-]+\.example/support", POLICY).group()

INDEX_DIR = WORLD_DIR.parent / "index"  # beside its own world, so that two companies never share one
RUNS_DIR = ROOT / "runs"


def make_client():
    """The Anthropic client. It finds the key by itself, and this says so plainly when there is none."""
    import anthropic  # here, because the scripts that need no key should not wait for it

    client = anthropic.Anthropic()
    if not (client.api_key or client.credentials):
        raise SystemExit("No API key. Copy .env.example to .env, and put your key after ANTHROPIC_API_KEY=")
    return client
