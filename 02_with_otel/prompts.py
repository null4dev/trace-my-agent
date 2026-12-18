"""Prompt duel shared by both demos."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Prompt:
    name: str
    text: str
    version: str = "v1"


PROMPTS = (
    Prompt(
        "verbose_summary",
        "Explain HTTP status codes. Cover their history, each class, edge cases, "
        "and implementation details. Be thorough but summarize as bullet points.",
    ),
    Prompt(
        "concise_summary",
        "Summarize HTTP status code classes in three concise bullet points.",
    ),
)