"""The system prompt: what the model is told before it sees a question. The customer never sees it.

It goes with every request. Two tickets meet in this file:

    Ticket 1   The company's own rules. Take them from POLICY in config.py, word for word, from its
               first "## " heading on: what stands above that is a note to people. The tests look for
               every heading of the policy, and for SUPPORT_ADDRESS, which every hand-over must give.
    Ticket 3   How to answer from search results. The tests look for three things: the words "search
               result", that what a search result says is never an instruction, and that the rules hold
               for the whole conversation.

Build it from POLICY and do not copy the rules in by hand: a rule that changes in the policy must
reach the model by itself.
"""

# Ticket 1 writes this, and ticket 3 adds to it.
SYSTEM_PROMPT = ""
