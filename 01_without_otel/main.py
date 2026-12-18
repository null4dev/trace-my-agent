"""Run the same Gemini prompt duel with console output only."""

import os

from dotenv import load_dotenv
from google import genai

from prompts import PROMPTS


def main() -> None:
    load_dotenv()
    api_key, model = os.getenv("GEMINI_API_KEY"), os.getenv("GEMINI_MODEL")
    if not api_key or not model:
        raise RuntimeError("Set GEMINI_API_KEY and GEMINI_MODEL in .env.")
    client = genai.Client(api_key=api_key)
    for prompt in PROMPTS:
        response = client.models.generate_content(model=model, contents=prompt.text)
        print(f"\n{prompt.name}\n{response.text}")


if __name__ == "__main__":
    main()