
import json


def extract_mcp_json(result):

    # Handle dictionary responses
    if isinstance(result, dict):
        return result

    # Handle LangChain MCP content blocks
    if isinstance(result, list):

        text_parts = []

        for block in result:

            if (
                isinstance(block, dict)
                and block.get("type") == "text"
            ):
                text_parts.append(block.get("text", ""))

        text = "\n".join(text_parts)

    # Handle direct string responses
    elif isinstance(result, str):

        text = result

    else:

        raise ValueError("Unsupported MCP response format.")

    # Locate the beginning of the JSON object
    start = text.find("{")

    if start == -1:

        raise ValueError("No JSON found in MCP response.")

    # Extract and convert JSON into a Python dictionary
    decoder = json.JSONDecoder()

    data, _ = decoder.raw_decode(text[start:])

    if not isinstance(data, dict):

        raise ValueError("Expected a JSON dictionary.")

    return data
