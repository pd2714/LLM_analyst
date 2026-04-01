"""Thin wrapper around the OpenAI Python SDK with structured output helpers."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Protocol

from openai import OpenAI

from src.config import Settings
from src.utils import json_loads_maybe_fenced


class LLMClientProtocol(Protocol):
    """Minimal protocol used by the pipeline and tests."""

    def generate_json(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        json_schema: dict[str, Any],
        schema_name: str,
        temperature: float = 0.0,
        max_output_tokens: int = 1200,
    ) -> dict[str, Any]:
        ...

    def generate_text(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.2,
        max_output_tokens: int = 500,
    ) -> str:
        ...


class LLMNotConfiguredError(RuntimeError):
    """Raised when the project tries to call the API without credentials."""


@dataclass
class OpenAILLMClient:
    """Small adapter for the OpenAI SDK."""

    settings: Settings

    def __post_init__(self) -> None:
        if not self.settings.openai_api_key:
            raise LLMNotConfiguredError(
                "OPENAI_API_KEY is not set. Copy .env.example to .env and add your API key."
            )
        self.client = OpenAI(api_key=self.settings.openai_api_key)

    def generate_json(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        json_schema: dict[str, Any],
        schema_name: str,
        temperature: float = 0.0,
        max_output_tokens: int = 1200,
    ) -> dict[str, Any]:
        """Return structured JSON using the preferred Responses API with a fallback."""
        response_text: str | None = None

        try:
            response = self.client.responses.create(
                model=self.settings.openai_model,
                instructions=system_prompt,
                input=user_prompt,
                temperature=temperature,
                max_output_tokens=max_output_tokens,
                text={
                    "format": {
                        "type": "json_schema",
                        "name": schema_name,
                        "schema": json_schema,
                        "strict": True,
                    }
                },
            )
            response_text = getattr(response, "output_text", None)
        except Exception:
            response = self.client.chat.completions.create(
                model=self.settings.openai_model,
                temperature=temperature,
                max_completion_tokens=max_output_tokens,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": schema_name,
                        "schema": json_schema,
                        "strict": True,
                    },
                },
            )
            message = response.choices[0].message
            response_text = message.content or "{}"

        if not response_text:
            raise RuntimeError("The LLM returned an empty structured response.")
        return json_loads_maybe_fenced(response_text)

    def generate_text(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.2,
        max_output_tokens: int = 500,
    ) -> str:
        """Return plain text with the same Responses-first approach."""
        try:
            response = self.client.responses.create(
                model=self.settings.openai_model,
                instructions=system_prompt,
                input=user_prompt,
                temperature=temperature,
                max_output_tokens=max_output_tokens,
            )
            if getattr(response, "output_text", None):
                return response.output_text.strip()
        except Exception:
            pass

        response = self.client.chat.completions.create(
            model=self.settings.openai_model,
            temperature=temperature,
            max_completion_tokens=max_output_tokens,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        return (response.choices[0].message.content or "").strip()


def pretty_json(payload: dict[str, Any]) -> str:
    """Render JSON for logging or prompts."""
    return json.dumps(payload, indent=2, ensure_ascii=True)
