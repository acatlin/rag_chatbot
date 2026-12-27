"""What holds for every test: no .env, no network, and nothing written in runs/."""

import os
import socket

import pytest

os.environ["PYTHON_DOTENV_DISABLED"] = "1"  # set before supportbot is imported, so .env is never read


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """A test that tries to reach another computer fails."""

    def refuse(*args):
        raise RuntimeError("A test tried to use the network.")

    monkeypatch.setattr(socket.socket, "connect", refuse)


@pytest.fixture(autouse=True)
def turns_file(tmp_path, monkeypatch):
    """Turn records go to a temporary file while a test runs."""
    path = tmp_path / "turns.jsonl"
    monkeypatch.setattr("supportbot.records.TURNS_FILE", path)
    return path
