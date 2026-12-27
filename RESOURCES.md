# Resources

The curated sources for this module. Lessons draw their claims from here, not from memory. The
public version is `resources.html`; this file is the working list for whoever extends the module,
and a test keeps the two to the same links. Everything was opened on 27 December 2026; an entry
changed later carries its own date.

## How a chat model and a chat turn work

- [How Does ChatGPT Work? A Guide for the Rest of Us](https://www.producttalk.org/how-does-chatgpt-work/):
  Teresa Torres, Product Talk, 21 January 2026. Read it first if token, system prompt and context
  window are new words to you. Trust: written by a product coach for readers with no engineering
  background; it simplifies on purpose, so use it for the picture and the official pages for the
  facts. Lesson 1.
- [How coding agents work (a chapter of Agentic Engineering Patterns)](https://simonwillison.net/guides/agentic-engineering-patterns/how-coding-agents-work/):
  Simon Willison, 2026. Read it to see that a chat, and Claude Code itself, is a program replaying
  text to a model that remembers nothing. Trust: an independent developer who has written about
  these tools for years and sells no model; reliable on how the parts fit together. Lessons 1 and
  5.

## The Claude API

- [Using the Messages API](https://platform.claude.com/docs/en/build-with-claude/working-with-messages):
  Anthropic, no date given. Use it to check the shape of a request and a reply: messages, roles,
  content blocks, stop reason and usage. Trust: the official page from the company that runs the
  API; authoritative on what is sent and what comes back. Lesson 1.
- [Stop reasons and fallback](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons):
  Anthropic, no date given. Use the table at the top to look up what each stop reason means and
  what the app should do about it; this module meets three: end_turn, max_tokens and refusal.
  Trust: Official and authoritative; it lists nine stop reasons today, one of them in beta, so
  expect the list to grow. Lesson 1.
- [Claude API errors](https://platform.claude.com/docs/en/api/errors):
  Anthropic, no date given. Open it when a call fails: the list at the top says what each HTTP
  status means, and the part on retries says which failures the SDK tries again by itself. Trust:
  Official and authoritative on what each status means; a page to look things up in, and most of
  it is about cases this module never meets. Read this part: the list under "HTTP errors" and the
  part on retries, about 1,000 words and 5 minutes.
- [Change tools or instructions without failing the prefix check](https://platform.claude.com/docs/en/build-with-claude/preserved-thinking/change-tools-or-instructions):
  Anthropic, no date given. Read only the short part headed Leave out thinking. It says which
  thinking blocks an app may leave out when it sends a conversation back; your kit leaves out all
  of them. Trust: Official and authoritative, and written for people who run long conversations
  with tools; most of it is beyond this module. Read this part: the part headed Leave out
  thinking.
- [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices):
  Anthropic, no date given. Use the sections on giving Claude a role (the system prompt) and on
  long documents in the prompt. Trust: Official advice from the model's maker, based on its own
  tests, which it reports without publishing the data. Lessons 1, 2 and 4.
- [Streaming messages](https://platform.claude.com/docs/en/build-with-claude/streaming):
  Anthropic, no date given. Use it when you want the reply to appear word by word, which the kit
  leaves out. Trust: Official and authoritative; most of the page is code in ten languages, so
  read only the Python parts. Lesson 1.
- [Claude Haiku 5.5 (model overview)](https://platform.claude.com/docs/en/models/haiku-5-5/overview):
  Anthropic, 7 October 2026. Use it for the model's context window, its two price levels and its
  model ID. Trust: the official specification of the model this module uses; check it again before
  you quote a price, because prices and models change. Lessons 1 and 2.
- [Pricing](https://platform.claude.com/docs/en/about-claude/pricing):
  Anthropic, no date given. Use it to work out what one turn costs and why a prompt past 100,000
  tokens costs five times as much a token on Haiku 5.5. Trust: the official price list; the only
  page to trust on cost, and only on the day you read it. Lessons 1 and 2.
- [Token counting](https://platform.claude.com/docs/en/build-with-claude/token-counting):
  Anthropic, no date given. Use it to find out, free of charge, how many tokens a set of documents
  comes to before you decide on retrieval. Trust: Official; it says itself that the count is an
  estimate, so expect a small difference from the bill. Lessons 1 and 2.
- [Glossary](https://platform.claude.com/docs/en/about-claude/glossary):
  Anthropic, no date given. Use its entry on tokens to turn a number of characters into a rough
  number of tokens, and allow for the extra 30 per cent on newer models. Trust: Official and
  short; the rates it gives for tokens are approximate, as it says, and only the API gives an
  exact count. Lesson 2.
- [Context windows](https://platform.claude.com/docs/en/build-with-claude/context-windows):
  Anthropic, no date given. Use it for the definition of a context window and for the warning that
  more text is not automatically better. Trust: Official, and notable because the seller of a very
  large context window says here that filling it has a cost in accuracy. Lessons 1 and 2.
- [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching):
  Anthropic, no date given. Use it to see how sending the same documents on every turn is made
  cheaper, and for how long the discount lasts. Trust: Official and authoritative on prices and
  limits; long, and mostly code. Lessons 1 and 2.
- [Embeddings](https://platform.claude.com/docs/en/build-with-claude/embeddings):
  Anthropic, no date given. Use it for the fact that Claude has no embedding model of its own, so
  your app needs a second model to search by meaning. Trust: Official about Claude; most of the
  page describes one paid partner, Voyage AI, so read its product advice as a recommendation and
  not a comparison. Lesson 3.
- [Search results](https://platform.claude.com/docs/en/build-with-claude/search-results):
  Anthropic, no date given. Use it to see how retrieved passages are handed to Claude so that each
  answer can cite them by source and title. Trust: Official and authoritative; this is the page
  the kit's answering step is built on. Lessons 4 and 5.
- [Citations](https://platform.claude.com/docs/en/build-with-claude/citations):
  Anthropic, no date given. Use it to learn what a citation contains and what the API does and
  does not guarantee about it. Trust: Official; note exactly what it promises: that a citation
  points at real text you supplied, not that the sentence reads that text correctly. Lesson 4.
- [Reduce hallucinations](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations):
  Anthropic, no date given. Use it for the simplest fix of all: telling the model it may say it
  does not know. Trust: Official and short; it gives techniques without measurements, and says
  plainly that they do not remove the problem. Lesson 4.
- [Introducing Contextual Retrieval](https://www.anthropic.com/research/contextual-retrieval):
  Anthropic, 19 September 2024. Use it for the case against retrieval when the documents are few,
  and for a clear account of search by meaning beside keyword search. Trust: written by
  Anthropic's engineers with their own test results; its rule of thumb dates from 2024, when
  context windows were smaller and one price applied to every prompt. Lessons 2 and 3.
- [API key best practices: keep your keys safe and secure](https://support.claude.com/en/articles/9767949-api-key-best-practices-keep-your-keys-safe-and-secure):
  Anthropic, Claude Help Center, no date given. Use it to decide where the key lives and what to
  do if it leaks. Trust: Official advice from the company that issues the key; sound, general and
  short. Lesson 1.

## Gradio

- [Creating a Chatbot Fast (gr.ChatInterface)](https://www.gradio.app/guides/creating-a-chatbot-fast):
  Gradio, no date given. Use it to read the few lines of code that turn an answering function into
  a chat page, and to see what the history holds. Trust: the official guide from the library's
  makers; right about the current version, so check that yours matches. Lessons 1 and 5.
- [Chatbot (component reference)](https://www.gradio.app/docs/gradio/chatbot):
  Gradio, no date given. Use it when you specify how the page should show an answer's sources.
  Trust: the official reference; complete, dry, and meant to be searched and not read through.
  Lessons 4 and 5.

## RAG foundations

- [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401):
  Patrick Lewis, Ethan Perez and ten others, 22 May 2020. Use it for where the name comes from;
  the abstract is enough. Trust: the paper that named RAG, accepted at the NeurIPS conference in
  2020; it trained its own retriever and generator together, which is not what most people now
  mean by the word. Abstract read; the paper itself was opened and not read. Lesson 2.
- [Emerging Patterns in Building GenAI Products](https://martinfowler.com/articles/gen-ai-patterns/):
  Bharani Subramaniam and Martin Fowler, Thoughtworks, 25 February 2025. The week's technical
  reading: read from "Embeddings" to "Putting together a Realistic RAG". Trust: written by
  consultants from their own client projects; their firm sells this kind of work, but the article
  pushes no product, and its model names are from early 2025. Read this part: from the heading
  "Embeddings" to the end of "Putting together a Realistic RAG": 4,360 words, 22 minutes. Lessons
  2, 3 and 4.
- [Retrieval-Augmented Generation (RAG)](https://www.pinecone.io/learn/retrieval-augmented-generation/):
  Jenna Pederson, Pinecone, 12 June 2025. Use it as the shortest plain account of why models need
  documents and of the steps from ingestion to answer. Trust: Clear and correct, from a company
  that sells a vector database, so ignore the suggestion that you need one. Lesson 2.

## Chunking

- [Chunking Strategies for LLM Applications](https://www.pinecone.io/learn/chunking-strategies/):
  Roie Schwaber-Cohen and Arjun Patel, Pinecone, 22 October 2026. Use it to choose where to cut
  your articles and to write that choice into a ticket. Trust: Practical and even-handed on
  chunking itself, though the publisher sells a vector database; it gives rules of thumb and no
  measurements. Lesson 3.
- [Evaluating Chunking Strategies for Retrieval](https://www.trychroma.com/research/evaluating-chunking):
  Brandon Smith and Anton Troynikov, Chroma, 3 July 2024. Use it as evidence that the cut changes
  what is found, and that a library's default cut is not safe. Trust: a technical report from a
  vector database maker, with method, data and code published, so its numbers can be checked; not
  peer reviewed. Lesson 3.

## Embeddings and vector search

- [Embeddings: What they are and why they matter](https://simonwillison.net/2023/Oct/23/embeddings/):
  Simon Willison, 23 October 2023. Use it for the clearest picture of an embedding as a place in
  space, with real examples. Trust: an independent developer explaining what he built and showing
  his working; the idea has not aged, though the model names have. Lesson 3.
- [MTEB: Massive Text Embedding Benchmark](https://arxiv.org/abs/2210.07316):
  Niklas Muennighoff, Nouamane Tazi, Loïc Magne and Nils Reimers, 13 October 2022. Use it, with
  the public leaderboard it links to, to compare embedding models, then test on your own
  questions. Trust: the paper behind a public leaderboard for embedding models; a high rank there
  does not promise a good result on your documents. Abstract page read; the paper itself was not
  read. Lesson 3.
- [Semantic Search (Sentence Transformers documentation)](https://sbert.net/examples/sentence_transformer/applications/semantic-search/README.html):
  Sentence Transformers (open-source project), no date given. Use it for search by meaning in a
  few lines, and for how large a collection can be before you need special software. Trust:
  Documentation of a widely used open library for embeddings, written by its maintainers;
  practical, with nothing to sell. Lesson 3.
- [Model2Vec (README)](https://github.com/MinishLab/model2vec):
  The Minish Lab, no date given. Use it to see how an embedding model can be small enough to run
  on a laptop with no key and no cost. Trust: the makers' own page: trust it on installation and
  use, and treat its speed and quality figures as claims until you test them. Lesson 3.
- [blink-8M (model card)](https://huggingface.co/minishlab/blink-8M):
  The Minish Lab, on Hugging Face, no date given. Use it to see what the kit's embedding model is:
  a table of 30,000 word pieces with 256 numbers each, 31 MB, for English, under the MIT licence.
  Trust: the makers' own page, last changed on 8 December 2026: trust it on size, licence and use,
  and treat its benchmark tables as claims until you test the model on your own questions. Read
  this part: the opening paragraph, above the heading "Usage": 100 words, under a minute. Lesson
  3.
- [FastEmbed (documentation)](https://qdrant.github.io/fastembed/):
  Qdrant, no date given. Use it as the alternative small local embedding library, which runs
  larger models than Model2Vec. Trust: Official documentation from a company that sells a vector
  database; the library itself is free and works without that database. Lesson 3.
- [Getting Started (Chroma documentation)](https://docs.trychroma.com/docs/overview/getting-started):
  Chroma, no date given. Use it to see what a vector store adds once an index in plain files is no
  longer enough. Trust: Official documentation for an open-source vector store whose maker also
  sells a hosted version. Lesson 3.

## Keyword search, hybrid search and reranking

- [Practical BM25, Part 2: The BM25 Algorithm and its Variables](https://www.elastic.co/blog/practical-bm25-part-2-the-bm25-algorithm-and-its-variables):
  Shane Connelly, Elastic, 19 April 2018. Use it to see why a rare word counts for more than a
  common one in keyword search. Trust: written by the company that makes and sells the
  Elasticsearch search engine; it takes the formula one part at a time, and the explanation holds
  for other tools that use BM25. Lesson 3.
- [Retrieve & Re-Rank (Sentence Transformers documentation)](https://sbert.net/examples/sentence_transformer/applications/retrieve_rerank/README.html):
  Sentence Transformers (open-source project), no date given. Use it when the right passage is
  found but sits too low in the list; reranking goes beyond this week's kit. Trust: Documentation
  from the people who maintain the library; the claim of improvement comes without figures on this
  page. Lessons 3 and 5.

## Citations, abstention and grounding

- [Evaluating Verifiability in Generative Search Engines](https://arxiv.org/abs/2304.09848):
  Nelson F. Liu, Tianyi Zhang and Percy Liang, 19 April 2023. Use it as the evidence that an
  answer with citations still has to be checked, sentence against source. Trust: Academic work in
  which people judged the answers of four search products of early 2023; quote the lesson, and do
  not give the numbers as today's. Abstract page read; the paper itself was not read. Lessons 4
  and 5.
- [Hallucination-Free? Assessing the Reliability of Leading AI Legal Research Tools](https://arxiv.org/abs/2405.20362):
  Varun Magesh, Faiz Surani, Matthew Dahl and others, 30 May 2024. Use it when someone tells you
  that adding retrieval removes made-up answers. Trust: Academic researchers who registered their
  test plan in advance; the products have changed since 2024, the warning about sellers' claims
  has not. Abstract page read; the paper itself was not read. Lessons 4 and 5.
- [Deeper insights into retrieval augmented generation: The role of sufficient context](https://research.google/blog/deeper-insights-into-retrieval-augmented-generation-the-role-of-sufficient-context/):
  Google Research, 14 May 2025. Use it to understand why a chatbot given the wrong passages may
  answer more confidently than one given none. Trust: Google researchers summarising their own
  conference paper, with results for Gemini, GPT, Claude and Gemma models; credible, and the size
  of the effect varies by model. Lessons 4 and 5.
- [Air Canada must pay after chatbot lies to grieving passenger](https://www.theregister.com/software/2024/02/15/air-canada-must-pay-after-chatbot-lies-to-grieving-passenger/834890):
  Katyanna Quach, The Register, 15 February 2024. Use it for the real case behind this week: a
  company was held to what its chatbot said. Trust: a news report that quotes the tribunal's
  written decision; the tribunal's own page could not be opened here, so the quotation is second
  hand. Lessons 2 and 4.

## Checking a RAG system

- [Q: How should I approach evaluating my RAG system?](https://hamel.dev/blog/posts/evals-faq/how-should-i-approach-evaluating-my-rag-system.html):
  Hamel Husain and Shreya Shankar, 10 June 2025. Use it as the one-page method for lesson 5: check
  retrieval on its own first, then the answers. Trust: Two practitioners who teach a course on
  this subject; the page is short and free, and it was revised in September 2026. Lesson 5.
- [There Are Only 6 RAG Evals](https://jxnl.co/writing/2025/05/19/there-are-only-6-rag-evals/):
  Jason Liu, 19 May 2025. Use it to name what a check compares: the question, the passages or the
  answer. Trust: a consultant who teaches RAG and promotes his own course on the page; the
  reasoning can be followed and checked on the page, and the title overstates its case. Lesson 5.
- [Seven Failure Points When Engineering a Retrieval Augmented Generation System](https://arxiv.org/html/2401.05856):
  Scott Barnett, Stefanus Kurniawan, Srikanth Thudumu, Zach Brannelly and Mohamed Abdelrazek,
  Deakin University, 2024. Use it as a checklist of the ways a RAG chatbot fails, from missing
  content to an answer that leaves half out. Trust: Researchers reporting on three systems they
  built themselves; a small sample, and an honest and useful list. Lessons 4 and 5.
- [Your AI Product Needs Evals](https://hamel.dev/blog/posts/evals/):
  Hamel Husain, 29 March 2024. Use it after this module, to see what a trace is and how tests,
  people and a model as judge fit together. Trust: a practitioner's account of one real product,
  Rechat's assistant Lucy; he sells a course on the subject and says so on the page, and the tools
  he names are those of 2024. Page: Looking ahead.

## Security

- [OWASP GenAI LLM Top 10 2026](https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/):
  OWASP Gen AI Security Project, 3 August 2026. Use entries LLM01:2026 (prompt injection) and
  LLM09:2026 (weaknesses in retrieval and embeddings), and skip the rest this week. Trust: an open
  security project whose lists are the common reference; it names commercial sponsors, and the
  free PDF needs no sign-in. PDF opened (LLM01:2026 starts on page 10, LLM09:2026 on page 50);
  only those two entries were looked at, not the whole list. Lesson 4.
- [Mitigate jailbreaks and prompt injections](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/mitigate-jailbreaks):
  Anthropic, no date given. Use it for where untrusted text belongs in a request, and compare that
  with how your own chatbot sends its passages. Trust: Official advice from the model's maker; it
  lowers the risk and does not claim to remove it. Lesson 4.
- [The lethal trifecta for AI agents: private data, untrusted content, and external communication](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/):
  Simon Willison, 16 June 2025. Use it to ask which of the three dangers your chatbot has, and to
  see why a chatbot that can only answer is safer than one that can act. Trust: By the independent
  developer who gave prompt injection its name; clear, argued from real cases, and he sells no
  security product. Lessons 4 and 5.

## When not to use RAG

- [Context Rot: How Increasing Input Tokens Impacts LLM Performance](https://www.trychroma.com/research/context-rot):
  Kelly Hong, Anton Troynikov and Jeff Huber, Chroma, 14 July 2025. Use it as the evidence that a
  longer prompt can give a worse answer even when it fits. Trust: a technical report by a company
  that gains if you retrieve instead of sending everything; its code is public, and Anthropic's
  own page now says the same. Lesson 2.
- [P1: I don't use RAG, I just retrieve documents](https://hamel.dev/notes/llm/rag/p1-intro.html):
  Hamel Husain, notes on a talk by Benjamin Clavié, 25 June 2025. Use it to settle what people
  mean by "RAG is dead", and what they do not mean. Trust: written notes on a 25-minute talk by a
  retrieval researcher; the host promotes his own course on the page, and the notes and video are
  free. Lesson 2.

## Looking ahead to GraphRAG

- [From Local to Global: A Graph RAG Approach to Query-Focused Summarization](https://arxiv.org/abs/2404.16130):
  Darren Edge, Ha Trinh and others, Microsoft Research, 24 April 2024. Use it to see which kind of
  question passage retrieval cannot answer: one about the whole collection. Trust: the paper by
  the team that built GraphRAG, reporting its own comparison with plain RAG, so read the gains
  with care. Abstract read; the paper itself was opened and not read. Lesson 5.
- [Welcome to GraphRAG (documentation)](https://microsoft.github.io/graphrag/):
  Microsoft Research, no date given. Use it for the next module's vocabulary: entities,
  relationships, communities, global search and local search. Trust: the makers' own page, so it
  describes the gains more fully than the cost, which its getting-started page warns about. Lesson
  5.
- [Getting Started (GraphRAG documentation)](https://microsoft.github.io/graphrag/get_started/):
  Microsoft Research, no date given. Use it if you try GraphRAG yourself, and start with its small
  sample, as it asks you to, before you index documents of your own. Trust: the makers' own
  instructions, frank that the method is costly, though they put no figure on it; the example is
  set up for models from OpenAI and Azure. Page: Looking ahead.
- [LazyGraphRAG: Setting a new standard for quality and cost](https://www.microsoft.com/en-us/research/blog/lazygraphrag-setting-a-new-standard-for-quality-and-cost/):
  Darren Edge, Ha Trinh and Jonathan Larson, Microsoft Research, 25 November 2024. Use it to see
  that the cost of a graph depends on when the work is done: this version leaves most of it until
  a question arrives. Trust: the makers' own test, on 100 questions they generated, with a model
  comparing the answers; a note of June 2025 says that the method is now part of Microsoft's own
  Azure products. Page: Looking ahead.
- [When to use Graphs in RAG: A Comprehensive Analysis for Graph Retrieval-Augmented Generation](https://arxiv.org/html/2506.05690v3):
  Zhishang Xiang and others, 6 June 2025. Use it before you choose a graph: in its own tests plain
  RAG was as good or better at finding one simple fact, and graphs were better at complex
  reasoning and summaries. Trust: an academic comparison from university researchers, revised in
  February 2026 and hard going beyond the abstract; the line this module quotes, that GraphRAG
  often does worse than plain RAG, reports other studies and is not its own result. The abstract
  and the numbered observations were read, not the whole paper. Lesson 5.
- [P7: You Don't Need a Graph DB (Probably)](https://hamel.dev/notes/llm/rag/p7-graph-db.html):
  Hamel Husain and Jo Kristian Bergum, 12 July 2025. Use it before you choose a graph: it
  separates the idea of a graph from the need to buy a database for one. Trust: Notes on a talk by
  a search engineer of 25 years' standing who has worked for search companies; opinion, well
  argued. Lesson 5.
- [Knowledge Graph Construction with Claude (notebook)](https://github.com/anthropics/claude-cookbooks/blob/main/capabilities/knowledge_graph/guide.ipynb):
  Anthropic, Claude Cookbooks, no date given. Use it as the practical bridge to the GraphRAG
  module: a graph built in memory, with no database. Trust: an official worked example, small
  enough to read in full; running it costs money, and we read it and did not run it. Lesson 5.

## Directing a coding agent

- [How Claude remembers your project (CLAUDE.md)](https://code.claude.com/docs/en/memory):
  Anthropic, Claude Code documentation, no date given. Use it to write the short file of project
  rules that Claude Code reads at the start of every session. Trust: Official and current (last
  changed 23 December 2026); it is frank that instructions are advice to the agent and not a lock.
  Lesson 5.
- [Configure permissions](https://code.claude.com/docs/en/permissions):
  Anthropic, Claude Code documentation, no date given. Use it to keep the agent out of your .env
  file, and to learn why a deny rule alone is not enough. Trust: Official and current (last
  changed 26 December 2026), including a plain list of what a deny rule does not stop. Lessons 1
  and 5.
- [Data usage](https://code.claude.com/docs/en/data-usage):
  Anthropic, Claude Code documentation, no date given. Use it to find out what Claude Code keeps
  on your disk, what it sends to Anthropic, and whether your account lets your sessions be used
  for training. Trust: Official and current (last changed 23 December 2026); it is the company's
  own statement of what it does with your data, which depends on the plan you are on. Lesson 1.
- [Best practices for Claude Code](https://code.claude.com/docs/en/best-practices):
  Anthropic, Claude Code documentation, no date given. Use it to give the agent a check it can run
  and to ask it for evidence instead of a claim. Trust: Official advice from the tool's makers,
  drawn from their own use; no measurements are given. Lesson 5.
- [What's in a Story?](https://dannorth.net/blog/whats-in-a-story/):
  Dan North, 11 February 2007. Use it to write acceptance criteria that say what the chatbot must
  do in one named situation. Trust: By the person who introduced behaviour-driven development,
  where the Given, When, Then form comes from; old, short and still clear. Lesson 5.

## Deciding what the chatbot should do

- [How we're designing GOV.UK Chat](https://insidegovuk.blog.gov.uk/2024/11/28/how-were-designing-gov-uk-chat/):
  Government Digital Service, United Kingdom, 28 November 2024. First part of the week's
  product-side reading: how a real chatbot tells people what it can and cannot do. Trust: the
  team's own account of its public service, so expect the good news first; the tests and the
  changes they led to are described openly. Lessons 2 and 4.
- [5 things we learned testing GOV.UK Chat: an AI assistant for government](https://insidegovuk.blog.gov.uk/2026/03/16/5-things-we-learned-testing-gov-uk-chat-an-ai-assistant-for-government/):
  Government Digital Service, United Kingdom, 16 March 2026. Second part of the product-side
  reading: what people asked, what went unanswered, and what the team did about it. Trust: the
  same team reporting its own figures, which nobody outside has checked; rare in giving an answer
  rate and an accuracy rate at all. Lessons 2, 4 and 5.
- [Developing GOV.UK Chat: Our data science and AI engineering journey](https://insidegovuk.blog.gov.uk/2026/05/15/developing-gov-uk-chat-our-data-science-and-ai-engineering-journey/):
  Government Digital Service, United Kingdom, 15 May 2026. Third part of the product-side reading:
  how a real team decided when to answer in part and when to say nothing. Trust: the builders
  describing their own system; specific about how it retrieves, refuses and is checked, and
  naturally kind to their own choices. Lessons 2, 3, 4 and 5.

## Tools to install

- [Installing uv](https://docs.astral.sh/uv/getting-started/installation/):
  Astral, no date given. Use it to install uv, which the kit needs: one command for Windows,
  another for macOS and Linux. Trust: the makers' own page, last changed on 17 December 2026; the
  command runs a script from the internet on your computer, so copy it from here and from nowhere
  else. Pages: home and assignments.
- [GitHub CLI: Take GitHub to the command line](https://cli.github.com/):
  GitHub, no date given. Use it to get gh, the command that lets you and Claude Code work with
  issues and pull requests from the terminal. Trust: GitHub's own page for its own free,
  open-source tool; it also advertises GitHub Copilot, which this module does not use. Page: home.
