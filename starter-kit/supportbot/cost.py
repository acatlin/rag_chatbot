"""What a turn costs: the model's prices, and the cost of one reply.

Prices read on 27 December 2026 from https://platform.claude.com/docs/en/about-claude/pricing
"""

# US dollars for a million tokens, as (input, output). This model has two rate cards, and the
# length of the prompt decides which one a request pays.
PRICES = {
    "claude-haiku-5-5": {"short prompt": (0.10, 0.50), "long prompt": (0.50, 2.50)},
}
LONGEST_SHORT_PROMPT = 100_000  # tokens


def cost_usd(model: str, usage: dict) -> float:
    """The cost of one reply in US dollars, from the token counts that came back with it."""
    if model not in PRICES:
        raise ValueError(f"No prices for {model}. Add them to PRICES in supportbot/cost.py.")
    tokens_in, tokens_out = usage["input_tokens"], usage["output_tokens"]
    card = "short prompt" if tokens_in <= LONGEST_SHORT_PROMPT else "long prompt"
    price_in, price_out = PRICES[model][card]
    return (tokens_in * price_in + tokens_out * price_out) / 1_000_000
