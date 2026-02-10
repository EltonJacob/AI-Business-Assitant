"""Test script to verify Claude API connectivity."""

from dotenv import load_dotenv
load_dotenv()

import anthropic


def test_claude_api():
    client = anthropic.Anthropic()  # Uses ANTHROPIC_API_KEY env var

    print("Sending test message to Claude...")
    response = client.messages.create(
        model="claude-sonnet-4-5-20250929",
        max_tokens=256,
        messages=[
            {"role": "user", "content": "Say hello and confirm you're working. One sentence only."}
        ],
    )

    reply = response.content[0].text
    print(f"Claude response: {reply}")
    print(f"Model: {response.model}")
    print(f"Usage: {response.usage.input_tokens} input, {response.usage.output_tokens} output tokens")
    print("\nClaude API is working!")


if __name__ == "__main__":
    test_claude_api()
