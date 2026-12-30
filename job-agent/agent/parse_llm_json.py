import json


def parse_llm_json(reply):
    # Step 1: Validate input
    if not isinstance(reply, str):
        raise ValueError("LLM reply is not text")

    # Step 2: Remove extra spaces and newlines
    text = reply.strip()

    # Step 3: Remove opening Markdown code fence
    if text.startswith("```"):
        newline = text.find("\n")

        if newline != -1:
            text = text[newline + 1:]
        else:
            text = text[3:]

    # Step 4: Remove closing Markdown code fence
    if text.endswith("```"):
        text = text[:-3]

    # Step 5: Clean whitespace again
    text = text.strip()

    # Step 6: Convert JSON string into Python object
    try:
        return json.loads(text)

    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON from LLM: {e}") from e

