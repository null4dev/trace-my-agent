from google import genai
from opentelemetry.trace import SpanKind, Tracer

from prompts import Prompt


def generate_summary(
    client: genai.Client, tracer: Tracer, model: str, prompt: Prompt
) -> str:
    attributes = {
        "gen_ai.operation.name": "generate_content",
        "gen_ai.provider.name": "gcp.gemini",
        "gen_ai.request.model": model,
        "gen_ai.prompt.name": prompt.name,
        "gen_ai.prompt.version": prompt.version,
    }
    with tracer.start_as_current_span(
        f"generate_content {model}", kind=SpanKind.CLIENT, attributes=attributes
    ) as span:
        try:
            response = client.models.generate_content(model=model, contents=prompt.text)
            usage = response.usage_metadata
            if usage and usage.prompt_token_count is not None:
                span.set_attribute("gen_ai.usage.input_tokens", usage.prompt_token_count)
            if usage and usage.candidates_token_count is not None:
                span.set_attribute("gen_ai.usage.output_tokens", usage.candidates_token_count)
            if response.model_version:
                span.set_attribute("gen_ai.response.model", response.model_version)
            reasons: list[str] = []
            for candidate in response.candidates or []:
                reason = candidate.finish_reason
                if reason is not None:
                    reasons.append(str(getattr(reason, "value", reason)).lower())
            if reasons:
                span.set_attribute("gen_ai.response.finish_reasons", reasons)
            return response.text or ""
        except Exception as error:
            span.set_attribute("error.type", type(error).__name__)
            raise