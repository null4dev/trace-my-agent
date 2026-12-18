from types import SimpleNamespace
from unittest.mock import Mock

import pytest
import main as main_module
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.trace import SpanKind, StatusCode

from genai_client import generate_summary
from main import run
from prompts import Prompt


def test_generate_summary_emits_genai_client_span() -> None:
    exporter = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    client = Mock()
    client.models.generate_content.return_value = SimpleNamespace(
        text="Use 4xx for client errors.",
        usage_metadata=SimpleNamespace(prompt_token_count=12, candidates_token_count=8),
        model_version="gemini-test-001",
        candidates=[SimpleNamespace(finish_reason="STOP")],
    )
    prompt = Prompt("concise_summary", "Summarize HTTP status codes.", "v1")

    try:
        result = generate_summary(client, provider.get_tracer(__name__), "gemini-test", prompt)
        span = exporter.get_finished_spans()[0]
        attributes = span.attributes

        assert result == "Use 4xx for client errors."
        assert client.models.generate_content.call_args.kwargs == {
            "model": "gemini-test",
            "contents": prompt.text,
        }
        assert span.kind is SpanKind.CLIENT
        assert span.name == "generate_content gemini-test"
        assert attributes["gen_ai.operation.name"] == "generate_content"
        assert attributes["gen_ai.provider.name"] == "gcp.gemini"
        assert attributes["gen_ai.request.model"] == "gemini-test"
        assert attributes["gen_ai.prompt.name"] == "concise_summary"
        assert attributes["gen_ai.prompt.version"] == "v1"
        assert attributes["gen_ai.usage.input_tokens"] == 12
        assert attributes["gen_ai.usage.output_tokens"] == 8
        assert attributes["gen_ai.response.model"] == "gemini-test-001"
        assert attributes["gen_ai.response.finish_reasons"] == ("stop",)
    finally:
        provider.shutdown()


def test_generate_summary_records_client_errors() -> None:
    exporter = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    client = Mock()
    client.models.generate_content.side_effect = RuntimeError("request failed")
    prompt = Prompt("concise_summary", "Summarize HTTP status codes.")

    try:
        with pytest.raises(RuntimeError, match="request failed"):
            generate_summary(client, provider.get_tracer(__name__), "gemini-test", prompt)
        span = exporter.get_finished_spans()[0]

        assert span.status.status_code is StatusCode.ERROR
        assert span.attributes["error.type"] == "RuntimeError"
        assert any(event.name == "exception" for event in span.events)
    finally:
        provider.shutdown()


class SpyProvider(TracerProvider):
    def __init__(self) -> None:
        super().__init__()
        self.flushed = False
        self.closed = False

    def force_flush(self, timeout_millis: int = 30000) -> bool:
        self.flushed = True
        return super().force_flush(timeout_millis)

    def shutdown(self) -> None:
        self.closed = True
        super().shutdown()


def test_run_flushes_and_shuts_down_after_client_error() -> None:
    provider = SpyProvider()
    client = Mock()
    client.models.generate_content.side_effect = RuntimeError("request failed")

    with pytest.raises(RuntimeError, match="request failed"):
        run(client, provider, provider.get_tracer(__name__), "gemini-test")

    assert provider.flushed
    assert provider.closed


def test_main_builds_client_before_configuring_telemetry(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(main_module, "load_dotenv", lambda: None)
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_MODEL", "test-model")
    monkeypatch.setattr(main_module.genai, "Client", Mock(side_effect=RuntimeError("bad key")))
    configure = Mock()
    configure.return_value = (None, None)
    monkeypatch.setattr(main_module, "configure_telemetry", configure)

    with pytest.raises(RuntimeError, match="bad key"):
        main_module.main()

    configure.assert_not_called()