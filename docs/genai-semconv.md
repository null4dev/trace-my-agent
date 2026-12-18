# OpenTelemetry GenAI Semantic Conventions (Contract for Google AI Studio)

Reference source: `open-telemetry/semantic-conventions-genai` (`gen_ai.client.inference` span specification).

## 1. Span Identity and Kind

- **Span Kind:** `CLIENT`
- **Span Name:** `{gen_ai.operation.name} {gen_ai.request.model}`
  - Fallback if model is unavailable: `{gen_ai.operation.name}`
  - Example: `generate_content gemini-2.5-flash-lite`
- **Parent / Child Hierarchy:**
  - Root span represents the CLI workflow run (for example, `prompt_duel`).
  - Each LLM API call runs inside its own child `CLIENT` span.

## 2. Provider and Operation (Set at Span Creation Time)

| Attribute | Requirement | Type | Value / Rule |
| :--- | :--- | :--- | :--- |
| `gen_ai.operation.name` | Required | `string` | `"generate_content"` for Gemini Developer API calls. |
| `gen_ai.provider.name` | Required | `string` | `"gcp.gemini"` (well-known value for `generativelanguage.googleapis.com` / Google AI Studio). Must be set when the span is created. |
| `gen_ai.request.model` | Conditionally Required | `string` | Exact model identifier sent in the request. |

## 3. Prompt Identification (For A/B Comparison)

Use official attributes instead of custom keys to compare prompts in the trace viewer:

| Attribute | Requirement | Type | Example |
| :--- | :--- | :--- | :--- |
| `gen_ai.prompt.name` | Conditionally Required | `string` | `"verbose_summary"` or `"concise_summary"` |
| `gen_ai.prompt.version` | Conditionally Required | `string` | `"v1"` |

## 4. Token Usage and Response Metadata (Set After Response)

| Attribute | Requirement | Type | Mapping from `google-genai` SDK |
| :--- | :--- | :--- | :--- |
| `gen_ai.usage.input_tokens` | Recommended | `int` | `response.usage_metadata.prompt_token_count` (set only when not `None`). |
| `gen_ai.usage.output_tokens` | Recommended | `int` | `response.usage_metadata.candidates_token_count` (set only when not `None`). |
| `gen_ai.response.model` | Recommended | `string` | Actual model version returned by the API, if exposed on the response. |
| `gen_ai.response.finish_reasons` | Recommended | `string[]` | List of finish reasons from candidates (for example, `["stop"]`), if available. |

## 5. Error Recording Rules

When the LLM call raises an exception:

1. Record the exception event on the span.
2. Set the span status to `ERROR` with a concise description.
3. Set `error.type` (Conditionally Required, `string`) to a low-cardinality error class (for example, exception class name or HTTP status code such as `"429"` or `"timeout"`).
4. Re-raise or handle cleanly without skipping telemetry shutdown.

## 6. Privacy and Scope Guardrail

- Do not attach raw prompt text or raw model responses as span attributes by default.
- Never include real credentials, API keys, or personal data in prompts or telemetry attributes.
