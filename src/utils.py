from datetime import datetime, timezone
import json
import re

# Extract text from the response and return text only.
def get_google_llm_response_content(response):
    return response.content[0]["text"]

logs_file_path = "/Users/aditya/Studies/AI/Projects/Research_Assistant/logs/llm_usage.jsonl"
# open(logs_file_path, "w").close()

def extract_llm_metadata(response):
    """Extract model information, run ID, and token usage."""

    usage = response.usage_metadata or {}
    response_meta = response.response_metadata or {}

    return {
        "model_name": response_meta.get("model_name"),
        "run_id": response.id,
        "input_tokens": usage.get("input_tokens", 0),
        "output_tokens": usage.get("output_tokens", 0),
        "total_tokens": usage.get("total_tokens", 0),
        "reasoning_tokens": usage.get(
            "output_token_details", {}
        ).get("reasoning", 0),
        "provider": response_meta.get("model_provider")
    }

def log_llm_usage(
    response, 
    filename=logs_file_path, 
    node_name=None
):
    """Append LLM invocation metadata to a JSONL file."""

    metadata = extract_llm_metadata(response=response)

    metadata["node_name"] = node_name
    metadata["timestamp"] = datetime.now(timezone.utc).isoformat()

    with open(filename, "a", encoding="utf-8") as f:
        f.write(json.dumps(metadata) + "\n")

def format_sources(text):
    # Remove inline citation markers
    text = re.sub(r'【\d+】', '', text)

    # Replace source labels [2], [3], etc. with sequential numbering
    counter = 0

    def replace_number(match):
        nonlocal counter
        counter += 1
        print(match.group(1))
        return f"{counter}. {match.group(1)}"

    # Match source links on separate lines
    text = re.sub(
        r'^\[\d+\]\s+(https?://\S+)',
        replace_number,
        text,
        flags=re.MULTILINE
    )

    return text

def format_final_markdown(report: str = None):
    # Read input
    with open("input.md", "r", encoding="utf-8") as f:
        content = f.read()

    # Transform
    result = format_sources(content)

    # Write output
    with open("output.md", "w", encoding="utf-8") as f:
        f.write(result)