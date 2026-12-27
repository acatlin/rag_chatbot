"""One chat turn: a question goes in, an answer and its sources come out. Read answer() first.

There is no user interface here, and the client and the retriever are passed in: the tests pass fakes.

Two tickets meet in this file. The names, the fields and the signatures are fixed for both.

    Ticket 1   answer() with no documents, read_reply() for the words, earlier_turns()
    Ticket 3   answer() with a retriever, search_result(), read_reply() for the citations

What is ready to use: MODEL, MAX_TOKENS, EFFORT and SUPPORT_ADDRESS in config.py, SYSTEM_PROMPT in
prompts.py, cost_usd() in cost.py and record_turn() in records.py.
"""

from dataclasses import dataclass

from .config import TOP_K
from .retrieval import Passage, Retriever


@dataclass
class Citation:
    source: str  # the id of the passage it points to
    title: str
    cited_text: str


@dataclass
class Answer:
    text: str
    citations: list[Citation]
    passages: list[Passage]  # all that the retriever found, cited or not
    grounded: bool  # at least one citation came back
    handed_over: bool  # the reply points the customer to a person
    stop_reason: str
    usage: dict
    cost_usd: float
    model: str


def answer(
    question: str, history: list[dict], *, client, retriever: Retriever | None, k: int = TOP_K
) -> Answer:
    """One turn: ask the model, read its reply, and leave one line in the turn record.

    In:  the customer's question; the earlier messages, as Gradio keeps them; the client and the
         retriever; k, how many passages to ask the retriever for.
    Out: an Answer. usage holds "input_tokens" and "output_tokens". handed_over is true when
         SUPPORT_ADDRESS is in the text, and grounded when there is at least one citation.

    Ticket 1, when retriever is None: one call to client.messages.create() with the model, the
    system prompt, MAX_TOKENS, output_config={"effort": EFFORT}, the earlier turns and, last, the
    question as the customer's message. The lists of passages and citations are empty. Until ticket 3
    is built, a retriever may be passed in and is not used.

    Ticket 3, when there is a retriever: ask it for k passages, with the question as it stands. Put a
    search_result() for each before the question, in the same message. When nothing is found, one
    text block takes their place: "No results found." Send no passages of earlier turns again.
    """
    raise NotImplementedError("Ticket 1: ask the model and read its reply")


def search_result(passage: Passage) -> dict:
    """A passage in the form that the API can cite: a block of the type "search_result".

    Ticket 3. The source is the passage's id and the title is its title. The content is a list with one
    text block, the passage's text. Citations are switched on with {"enabled": True}: they are off
    unless you ask. A citation comes back with this source and title, so it leads to the passage.
    """
    raise NotImplementedError("Ticket 3: turn a passage into a search result block")


def read_reply(reply) -> tuple[str, list[Citation]]:
    """The words of a reply, and its citations.

    Ticket 1, the words: the text of every block of the type "text", joined. Read the blocks by type
    and never by position: the first is often the model's thinking. Look at stop_reason before you use
    them. "max_tokens" means that the reply ran out of room: add a line that says it was "cut short".
    "refusal" means that the model declined: give a hand-over of your own, with SUPPORT_ADDRESS, in
    place of whatever there is, and no citations.

    Ticket 3, the citations: every citation of every text block, in order. A block that cites nothing
    has None there, and not an empty list.
    """
    raise NotImplementedError("Ticket 1: read the words of a reply")


def earlier_turns(history: list[dict]) -> list[dict]:
    """The conversation so far, as the API takes it: who spoke, and their words, and nothing else.

    Ticket 1. The model remembers nothing between requests, so every request carries them all, oldest
    first. Gradio hands over a message in two shapes, and both must come out as the first one:

        from a script    {"role": "user", "content": "hello"}
        from a browser   {"role": "user", "content": [{"type": "text", "text": "hello"}],
                          "metadata": None, "options": None}
    """
    raise NotImplementedError("Ticket 1: rebuild the earlier messages")
