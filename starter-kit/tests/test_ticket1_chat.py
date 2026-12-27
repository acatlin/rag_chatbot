"""Ticket 1, a chat that talks: what goes to the model, what is read from its reply, what is recorded.

There are no documents yet, so the retriever is None in every test here.
"""

import json
import re

import pytest
from fakes import FakeClient, reply, said

from supportbot.config import MODEL, POLICY, SUPPORT_ADDRESS
from supportbot.core import answer
from supportbot.prompts import SYSTEM_PROMPT


def ask(client, question="Do you sell gift cards?", history=()):
    return answer(question, list(history), client=client, retriever=None)


# What goes to the model


def test_the_question_goes_to_the_chosen_model_with_the_system_prompt():
    client = FakeClient(reply(said("Hello.")))
    ask(client, "Do you sell gift cards?")
    request = client.requests[0]
    assert request["model"] == MODEL
    assert request["system"] == SYSTEM_PROMPT
    assert "Do you sell gift cards?" in str(request["messages"][-1])


def test_the_last_message_is_the_customers_and_never_the_start_of_an_answer():
    client = FakeClient(reply(said("Hello.")))
    ask(client)
    assert client.requests[0]["messages"][-1]["role"] == "user"


def test_earlier_turns_are_sent_again_oldest_first():
    client = FakeClient(reply(said("Every two months.")))
    history = [
        {"role": "user", "content": "I have an Arc."},
        {"role": "assistant", "content": "How can I help?"},
    ]
    ask(client, "How often should I descale it?", history)
    first, second, last = client.requests[0]["messages"]
    assert first == {"role": "user", "content": "I have an Arc."}
    assert second == {"role": "assistant", "content": "How can I help?"}
    assert "How often should I descale it?" in str(last)


def test_a_history_in_the_browsers_form_is_sent_as_plain_text():
    client = FakeClient(reply(said("Every two months.")))
    from_the_browser = {
        "role": "user",
        "content": [{"type": "text", "text": "I have an Arc."}],
        "metadata": None,
        "options": None,
    }
    ask(client, history=[from_the_browser])
    assert client.requests[0]["messages"][0] == {"role": "user", "content": "I have an Arc."}


def test_the_system_prompt_is_built_from_the_policy_and_holds_every_rule():
    headings = re.findall(r"^## (.+)$", POLICY, flags=re.MULTILINE)
    assert headings
    assert [heading for heading in headings if heading not in SYSTEM_PROMPT] == []
    assert SUPPORT_ADDRESS in SYSTEM_PROMPT


# What is read from the reply


def test_the_answer_is_the_text_and_not_the_thinking_that_comes_before_it():
    result = ask(FakeClient(reply(said("We do."))))
    assert result.text == "We do."


def test_an_answer_in_several_pieces_is_joined():
    result = ask(FakeClient(reply(said("We do. "), said("They never run out."))))
    assert result.text == "We do. They never run out."


def test_an_answer_that_ran_out_of_room_says_so():
    result = ask(FakeClient(reply(said("First, empty the"), stop_reason="max_tokens")))
    assert result.stop_reason == "max_tokens"
    assert result.text.startswith("First, empty the")
    assert "cut short" in result.text


def test_a_declined_reply_is_replaced_by_a_hand_over():
    result = ask(FakeClient(reply(said("Half of a"), stop_reason="refusal")))
    assert result.stop_reason == "refusal"
    assert "Half of a" not in result.text
    assert result.handed_over


def test_an_answer_with_the_support_address_counts_as_a_hand_over():
    assert ask(FakeClient(reply(said(f"Please write to {SUPPORT_ADDRESS}.")))).handed_over
    assert not ask(FakeClient(reply(said("We do.")))).handed_over


# What is recorded


def test_the_cost_comes_from_the_tokens_of_the_reply():
    result = ask(FakeClient(reply(said("We do."))))
    assert result.usage == {"input_tokens": 2000, "output_tokens": 100}
    assert result.cost_usd == pytest.approx(0.00025)  # 2,000 at $0.10 a million and 100 at $0.50


def test_every_turn_leaves_one_line_in_the_record(turns_file):
    client = FakeClient(reply(said("We do.")), reply(said("They never run out.")))
    ask(client, "Do you sell gift cards?")
    ask(client, "When do they run out?")
    first, second = [json.loads(line) for line in turns_file.read_text(encoding="utf-8").splitlines()]
    assert first["question"] == "Do you sell gift cards?"
    assert first["answer"] == "We do."
    assert first["stop_reason"] == "end_turn"
    assert first["cost_usd"] > 0
    assert second["question"] == "When do they run out?"
