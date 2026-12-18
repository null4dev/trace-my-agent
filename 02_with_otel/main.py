"""Run the prompt duel with manual OpenTelemetry instrumentation."""

import os

from dotenv import load_dotenv
from google import genai
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.trace import Tracer

from genai_client import generate_summary
from prompts import PROMPTS
from telemetry import configure_telemetry


def run(client: genai.Client, provider: TracerProvider, tracer: Tracer, model: str) -> None:
    try:
        with tracer.start_as_current_span("prompt_duel"):
            for prompt in PROMPTS:
                print(f"\n{prompt.name}")
                print(generate_summary(client, tracer, model, prompt))
    finally:
        try:
            if not provider.force_flush():
                raise RuntimeError("Timed out while flushing telemetry.")
        finally:
            provider.shutdown()


def main() -> None:
    load_dotenv()
    api_key, model = os.getenv("GEMINI_API_KEY"), os.getenv("GEMINI_MODEL")
    if not api_key or not model:
        raise RuntimeError("Set GEMINI_API_KEY and GEMINI_MODEL in .env.")
    client = genai.Client(api_key=api_key)
    provider, tracer = configure_telemetry()
    run(client, provider, tracer, model)


if __name__ == "__main__":
    main()