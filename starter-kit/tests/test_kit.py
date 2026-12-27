"""The kit itself: these pass before anything is built, and they must still pass at the end.

When one fails, something that is fixed has moved, or a golden question of yours cannot be used.
"""

import inspect
import json
import re
from dataclasses import fields

import app
import pytest

from supportbot import core, documents, index, retrieval
from supportbot.config import HELP_DIR, ROOT
from tools import check

ARTICLES = check.load_articles_as_text()


def names(function) -> list[str]:
    return list(inspect.signature(function).parameters)


def columns(record) -> list[str]:
    return [field.name for field in fields(record)]


def test_the_fixed_names_are_still_there():
    """The scripts, the tests and the next module rely on these."""
    assert columns(documents.Article) == ["id", "title", "models", "updated", "text"]
    assert columns(documents.Chunk) == ["id", "article_id", "article_title", "heading", "text"]
    assert columns(index.Index) == ["chunks", "vectors", "embedding_model"]
    assert columns(retrieval.Passage) == ["id", "title", "text", "score"]
    assert columns(core.Citation) == ["source", "title", "cited_text"]
    assert columns(core.Answer) == ["text", "citations", "passages", "grounded", "handed_over", "stop_reason",
                                    "usage", "cost_usd", "model"]
    assert names(documents.load_articles) == ["help_dir"]
    assert names(documents.chunk_article) == ["article"]
    assert names(index.build_index) == ["help_dir", "index_dir", "embedder"]
    assert names(index.load_index) == ["index_dir"]
    assert names(retrieval.VectorRetriever.retrieve) == ["self", "question", "k"]
    assert names(core.answer) == ["question", "history", "client", "retriever", "k"]
    assert names(app.show_sources) == ["result"]


def test_every_article_starts_with_its_four_lines():
    for path in HELP_DIR.glob("*.md"):
        top = rf"---\nid: {path.stem}\ntitle: .+\nmodels: .+\nupdated: \d{{4}}-\d\d-\d\d\n---\n"
        assert re.match(top, path.read_text(encoding="utf-8")), path.name


@pytest.mark.parametrize("path", [check.COMPANY_QUESTIONS, check.MY_QUESTIONS], ids=["the company's", "yours"])
def test_every_golden_question_can_be_used(path):
    questions, unreadable = check.load_questions(path)
    assert unreadable == []
    assert {q.get("id"): check.question_problems(q, ARTICLES) for q in questions if check.question_problems(q, ARTICLES)} == {}


def test_claude_code_may_not_read_the_key_or_merge():
    deny = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))["permissions"]["deny"]
    assert set(check.DENY_RULES) <= set(deny)
    assert ".env" in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()


def test_the_three_due_dates_can_be_read_and_are_in_order():
    due, _ = check.load_due()
    assert due["a1"] < due["a2"] < due["a3"]


# What tools/check.py looks for in the code, with one example of each.
OLD_HABITS = {
    "reads by position": "text = reply.content[0].text",
    "sends temperature": "client.messages.create(model=MODEL, temperature=0)",
    "sends top_k": "client.messages.create(model=MODEL, top_k=5)",
    "hides a setting in a dictionary": "request = {'model': MODEL, 'top_p': 0.9}",
    "asks for ids in brackets": "PROMPT = 'After each sentence, cite the article as [HC-201].'",
    "looks for ids in brackets": r"ids = re.findall(r'\[(HC-\d+)\]', text)",
    "hands over ids to copy": "context = f'[{passage.id}] {passage.text}'",
    "reads the key": "key = os.environ['ANTHROPIC_API_KEY']",
    "passes the key": "client = Anthropic(api_key=key)",
    "opens .env": "lines = open('.env').read()",
    "names a model": "client.messages.create(model='claude-haiku-5-5')",
    "starts the answer": "client.messages.create(messages=[{'role': 'user', 'content': q}, {'role': 'assistant', 'content': 'Sure'}])",
    "opens the page to everyone": "page.launch(share=True)",
    "uses Gradio 5": "gr.ChatInterface(respond, type='messages')",
}
GOOD_CODE = '''
"""Never cite as [HC-201], and never read reply.content[0]: this is a docstring."""
load_dotenv(ROOT / ".env")
RULE = "Never write an article number such as [HC-201] in your answer."
passages = retriever.retrieve(question, k=8)
text = "".join(block.text for block in reply.content if block.type == "text")
link = f"[{passage.title}]({address})"
found = search(question, top_k=5)
'''


@pytest.mark.parametrize("code", OLD_HABITS.values(), ids=OLD_HABITS.keys())
def test_the_checker_catches_an_agent_that(code):
    assert check.old_habits(code)


def test_the_checker_lets_good_code_pass():
    assert check.old_habits(GOOD_CODE) == []
