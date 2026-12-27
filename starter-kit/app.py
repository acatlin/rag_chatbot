"""The chat page.

    uv run python app.py

Everything that decides an answer is in supportbot/core.py. This file only shows it. It works as it
stands from ticket 1 on. Ticket 3 adds the sources of the latest answer beside the chat: it builds
show_sources() and gives build_app() its panel.
"""

import gradio as gr

from supportbot.config import INDEX_DIR, make_client
from supportbot.core import Answer, answer
from supportbot.embedder import LocalEmbedder
from supportbot.index import load_index
from supportbot.retrieval import VectorRetriever


def show_sources(result: Answer) -> str:
    """What the panel says about an answer, in Markdown.

    Ticket 3. Each cited passage once, with its title, its id and the cited text, and no passage that was
    found but not cited. When the answer cites nothing, the panel says "No source".
    """
    raise NotImplementedError("Ticket 3: show the sources of an answer")


def build_app(client, retriever) -> gr.Blocks:
    def respond(question: str, history: list[dict]) -> str:
        return answer(question, history, client=client, retriever=retriever).text

    with gr.Blocks(title="Support assistant") as page:
        gr.Markdown("## Support assistant")
        # Ticket 3: respond() gives back two things, the answer and what show_sources() says, and the
        # panel is named in additional_outputs=[panel]. Gradio keeps only the first in the history.
        # Sources written into the answer itself would go back to the model as if it had said them.
        gr.ChatInterface(respond, api_name="chat")
    return page


def main() -> None:
    client = make_client()
    if INDEX_DIR.exists():
        retriever = VectorRetriever(load_index(INDEX_DIR), LocalEmbedder())
    else:
        retriever = None
        print("No index yet, so the answers will not use the help centre: scripts/build_index.py makes it.")
    # If it stops because "localhost is not accessible", run it again. Never set share=True, as that message
    # suggests: it would put this page, and your API credit, on a public address.
    build_app(client, retriever).launch(show_error=True)


if __name__ == "__main__":
    main()
