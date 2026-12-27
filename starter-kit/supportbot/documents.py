"""The help centre: loads its articles, and cuts each one into chunks.

Where the cut falls decides what the retriever can find, and what a citation can point to.

Ticket 2 builds this file. The names, the fields and the signatures are fixed: the index, the scripts
and the tests use them. Where to cut is not fixed: the ticket's acceptance criteria say it.
"""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Article:
    id: str
    title: str
    models: list[str]  # the products it is about
    updated: str
    text: str  # what the article says, without the lines about itself at the top


@dataclass(frozen=True)
class Chunk:
    id: str  # the article's id and the chunk's number in it, such as HC-301#2
    article_id: str
    article_title: str
    heading: str
    text: str


def load_articles(help_dir: Path) -> list[Article]:
    """Every article in the folder, in the order of their ids.

    In:  a folder of Markdown files. Each starts with "name: value" lines (id, title, models, updated)
         between two lines of dashes. The article follows.
    Out: one Article for each file. The title has no quotation marks round it, models is a list, and
         text holds none of the lines at the top.
    """
    raise NotImplementedError("Ticket 2: read the articles")


def chunk_article(article: Article) -> list[Chunk]:
    """Cut one article into chunks, in the order in which they stand.

    In:  an Article.
    Out: its chunks. Each has an id of its own that starts with the article's id and a "#", the
         article's title, and text that is not empty.

    Every article has a line that starts "Invented for teaching". It is a note to people and says
    nothing about the product, so drop it before cutting. Keep all other text exactly as it stands:
    a row of a table with its bars is evidence, and the tests look for the evidence of every golden
    question, whole, inside one chunk.
    """
    raise NotImplementedError("Ticket 2: cut an article into chunks")
