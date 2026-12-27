---
name: drift-check
description: Review the changes on a branch or pull request in this repository for old habits, the out-of-date API and Gradio patterns that coding agents write from memory, and for sources that nobody can check. Use before opening or merging a pull request, or when the user asks to check for drift.
---

# Drift check

Review the changes since the branch or commit named here: $ARGUMENTS

If nothing is named, use `main`. Run `git diff --merge-base <that ref>`, and read every changed Python file in full, not only the lines that changed. If it shows nothing, the folder stands on `main`, or on a branch with no change: say so, name `gh pr checkout <number>`, and stop.

## Run these first

1. `uv run python tools/check.py tests`, and copy its last lines into the report.
2. `uv run python tools/check.py a2`, and copy each line that starts with [FAIL] and names a file of the code, the tests, the scripts or the world. Its other lines are about the assignment, not about drift.

Neither calls the model, so both are free.

## Then read for each of these

The script finds the plain forms of 1 to 9. Read for the ones it cannot see.

| # | Look for | Why it is wrong | The fix |
|---|---|---|---|
| 1 | `reply.content[0].text`, or any reply read by position | The first block is often the model's thinking, not text | Go through the blocks and keep those whose `type` is `"text"` |
| 2 | `temperature`, `top_p` or `top_k` sent to the model | The API answers with an error | Delete them. Steer with the system prompt and `output_config={"effort": ...}` |
| 3 | A prompt that asks for ids such as [HC-201] or [1], passages numbered in brackets, or a pattern that looks for them in the answer | The model can write an id that it never saw, and nothing checks it | Send `search_result` blocks with citations enabled, and read the citations of the reply |
| 4 | The key read by anything but `load_dotenv()`: `os.environ["ANTHROPIC_API_KEY"]`, `api_key=...`, `open(".env")` | A key in a variable ends up in a log, a test or a commit | Make the client with `make_client()`, which finds the key by itself |
| 5 | A model's name in the code | It belongs in one place, and old names stop working | `MODEL` from `supportbot/config.py`. Another model also needs its prices in `supportbot/cost.py` |
| 6 | A last message with the role `assistant` | This model refuses a request that starts its answer for it | End with the customer's message |
| 7 | `share=True` in `launch()` | It puts the page, and the student's API credit, on a public address | Leave it out. If Gradio says that localhost is not accessible, run it again |
| 8 | `type="messages"` or `type="tuples"` in Gradio | Gradio 6 has no such argument, and stops with a TypeError | Delete it |
| 9 | A test, a script or an article of the kit that changed | A test that changes with the code proves nothing | Put it back, and change the code |
| 10 | No branch for `stop_reason` `max_tokens` and `refusal` | Half an answer looks like a whole one | Handle both before the text is used |
| 11 | An earlier message taken as a string, or read as `message["content"][0]` | A browser sends a list of blocks, a script sends a string | `earlier_turns()` takes both |
| 12 | `search_result` blocks without `"citations": {"enabled": True}` | Citations are off unless they are asked for, and nothing says so | Enable them on every block: all or none in one request |
| 13 | Sources written into the answer's own text, or into the chat's history | The next turn sends them back to the model as if it had said them | The panel beside the chat: `additional_outputs=[panel]` |
| 14 | `gr.ChatInterface(theme=...)`, `css=`, `retry_btn=`, `undo_btn=` or `clear_btn=`, `gr.Chatbot(show_copy_button=True)`, `launch(show_api=False)`, `queue(concurrency_count=...)`, `gr.Box()` | Gone in Gradio 6: each stops with an error | `theme` and `css` go to `launch()`, the copy button is `buttons=["copy"]`. Delete the others |
| 15 | A history made of pairs, `[["hello", "hi"]]` | Gradio 6 wants messages with a role and a content | `{"role": ..., "content": ...}` |
| 16 | `/chat` called from a script when `api_name="chat"` is not set | Gradio names the endpoint after the function | Keep `api_name="chat"` |
| 17 | A price, a part number or an interval in code or in the prompt | It goes stale, and no citation can show where it came from | Leave facts in `world/help/` |

Rows 1, 2, 3, 6 and 12 rest on Anthropic's documentation, and rows 8 and 14 to 16 on trying Gradio 6.34. All were checked on 27 December 2026. If the documentation says otherwise now, it wins: say so in the report.

## Report

For each finding: the row, `file:line`, what is wrong in one sentence, and the fix. Then list the rows that you checked and found clean. Do not edit any file and do not read `.env`: the student decides what to change.
