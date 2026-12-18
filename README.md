# OpenTelemetry GenAI Demo

Compare two prompts that summarize HTTP status codes: first with console output, then with OpenTelemetry spans visible in Honeycomb.

## Quick start

```bash
git clone https://github.com/null4dev/trace-my-agent.git
cd trace-my-agent
uv sync
cp .env.example .env
```

Edit `.env` and set `GEMINI_API_KEY`, `GEMINI_MODEL`, `OTEL_SERVICE_NAME`, `OTEL_EXPORTER_OTLP_ENDPOINT`, and `OTEL_EXPORTER_OTLP_HEADERS`. Keep `.env` private; the Python code reads its settings from the environment.

## Run the demos

Console output only:

```bash
uv run python 01_without_otel/main.py
```

Export OpenTelemetry traces:

```bash
uv run python 02_with_otel/main.py
```

In Honeycomb, open the `otel-genai-demo` dataset and view the `prompt_duel` trace. Each Gemini call has a `CLIENT` span with prompt identity, model, token usage, and response metadata.

Run the tests:

```bash
uv run pytest
```
