import asyncio
import json
from abc import ABC, abstractmethod

import anthropic

from app.config import settings
from app.services.llm_config import ANTHROPIC_MODEL, get_llm_config

MAX_RETRIES = 3
RETRY_DELAYS = [1.0, 2.0, 4.0]


def _to_openai_tools(anthropic_tools: list[dict]) -> list[dict]:
    """Convert Anthropic tool schema format to OpenAI/Ollama format."""
    return [
        {
            "type": "function",
            "function": {
                "name": t["name"],
                "description": t.get("description", ""),
                "parameters": t["input_schema"],
            },
        }
        for t in anthropic_tools
    ]


class BaseAgent(ABC):
    """Routes tool-use calls to either Anthropic or Ollama based on active config."""

    def __init__(self):
        self.last_token_usage: dict = {}

    @property
    @abstractmethod
    def system_prompt(self) -> str: ...

    @property
    @abstractmethod
    def tools(self) -> list[dict]: ...

    async def run(self, user_message: str) -> dict:
        cfg = get_llm_config()
        if cfg["provider"] == "ollama":
            return await self._run_ollama(user_message, cfg["model"])
        return await self._run_anthropic(user_message)

    # ── Anthropic ─────────────────────────────────────────────────────────────

    async def _run_anthropic(self, user_message: str) -> dict:
        client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
        messages = [{"role": "user", "content": user_message}]

        for attempt in range(MAX_RETRIES):
            try:
                response = await client.messages.create(
                    model=ANTHROPIC_MODEL,
                    max_tokens=4096,
                    system=[
                        {
                            "type": "text",
                            "text": self.system_prompt,
                            "cache_control": {"type": "ephemeral"},
                        }
                    ],
                    tools=self.tools,
                    messages=messages,
                )
                break
            except anthropic.APIStatusError as e:
                if e.status_code in (429, 529) and attempt < MAX_RETRIES - 1:
                    await asyncio.sleep(RETRY_DELAYS[attempt])
                    continue
                raise

        self.last_token_usage = {
            "input_tokens": response.usage.input_tokens,
            "output_tokens": response.usage.output_tokens,
            "cache_read_tokens": getattr(response.usage, "cache_read_input_tokens", 0),
        }

        for block in response.content:
            if block.type == "tool_use":
                return block.input

        raise RuntimeError(f"Anthropic agent did not call a tool. stop_reason={response.stop_reason}")

    # ── Ollama ────────────────────────────────────────────────────────────────

    async def _run_ollama(self, user_message: str, model: str) -> dict:
        from openai import AsyncOpenAI

        client = AsyncOpenAI(
            base_url=f"{settings.ollama_base_url}/v1",
            api_key="ollama",
        )

        response = await client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": user_message},
            ],
            tools=_to_openai_tools(self.tools),
            tool_choice="auto",
        )

        usage = response.usage
        self.last_token_usage = {
            "input_tokens": usage.prompt_tokens if usage else 0,
            "output_tokens": usage.completion_tokens if usage else 0,
            "cache_read_tokens": 0,
        }

        message = response.choices[0].message
        if message.tool_calls:
            return json.loads(message.tool_calls[0].function.arguments)

        # Some models return JSON in content instead of tool_calls
        if message.content:
            try:
                return json.loads(message.content)
            except json.JSONDecodeError:
                pass

        raise RuntimeError(f"Ollama agent ({model}) did not call a tool and returned no parseable JSON.")
