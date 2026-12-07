"""LLM adapters for the HERA supervisor (real + mock)."""

from __future__ import annotations

import os
from typing import Any, List


class MockEmbeddings:
    async def create(self, input_list: list[str], model: str = "mock"):
        class MockData:
            def __init__(self, text: str):
                self.embedding = [len(text) * 0.01, (len(text) % 5) * 0.1, 0.5]

        class MockResponse:
            def __init__(self, inputs: list[str]):
                self.data = [MockData(t) for t in inputs]

        return MockResponse(input_list)


class MockChatCompletions:
    async def create(self, model: str, messages: list[dict], temperature: float = 0.0):
        class MockMessage:
            def __init__(self, content: str):
                self.content = content

        class MockChoice:
            def __init__(self, content: str):
                self.message = MockMessage(content)

        class MockResponse:
            def __init__(self, content: str):
                self.choices = [MockChoice(content)]

        last_prompt = messages[-1]["content"].lower() if messages else ""

        if "contradict" in last_prompt:
            if "contradictory_payload" in last_prompt:
                return MockResponse("YES - The response contradicts the history.")
            return MockResponse("NO - No contradictions found.")

        if "audit" in last_prompt or "identity" in last_prompt or "violate" in last_prompt:
            if "violation_payload" in last_prompt:
                return MockResponse("VIOLATION - Tone rules broken.")
            return MockResponse("COMPLIANT")

        if "failed our stability" in last_prompt:
            return MockResponse('{"output": "Fixed stable output", "format": "json"}')

        return MockResponse("Default mock completion fallback.")


class MockModelClient:
    def __init__(self):
        self.embeddings = MockEmbeddings()
        self.chat = MockChatCompletions()


class BaseLLMAdapter:
    def __init__(self, provider: str = "openai", api_key: str | None = None, model: str | None = None):
        self.provider = provider
        self.model = model or ("gpt-4o-mini" if provider == "openai" else "grok-beta")
        if api_key:
            self.api_key = api_key
        else:
            self.api_key = (
                os.getenv("OPENAI_API_KEY")
                if provider == "openai"
                else os.getenv("GROK_API_KEY")
            )

    async def chat_create(self, messages: List[dict], temperature: float = 0.0, **kwargs):
        raise NotImplementedError

    async def embeddings_create(self, input_list: List[str], model: str | None = None):
        raise NotImplementedError


class OpenAIAdapter(BaseLLMAdapter):
    def __init__(self, api_key: str | None = None, model: str | None = None):
        super().__init__(provider="openai", api_key=api_key, model=model)
        try:
            from openai import AsyncOpenAI
            self.client = AsyncOpenAI(api_key=self.api_key)
        except ImportError:
            self.client = None

    async def chat_create(self, messages: List[dict], temperature: float = 0.0, **kwargs):
        if not self.client:
            return await MockChatCompletions().create("openai", messages, temperature)
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            **kwargs,
        )
        return response

    async def embeddings_create(self, input_list: List[str], model: str | None = None):
        if not self.client:
            return await MockEmbeddings().create(input_list, model or "text-embedding-3-small")
        response = await self.client.embeddings.create(
            input=input_list,
            model=model or "text-embedding-3-small",
        )
        return response


class GrokAdapter(BaseLLMAdapter):
    def __init__(self, api_key: str | None = None, model: str = "grok-beta"):
        super().__init__(provider="grok", api_key=api_key, model=model)
        try:
            from openai import AsyncOpenAI
            self.client = AsyncOpenAI(
                api_key=self.api_key,
                base_url="https://api.x.ai/v1",
            )
        except ImportError:
            self.client = None

    async def chat_create(self, messages: List[dict], temperature: float = 0.0, **kwargs):
        if not self.client:
            return await MockChatCompletions().create("grok", messages, temperature)
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            **kwargs,
        )
        return response

    async def embeddings_create(self, input_list: List[str], model: str | None = None):
        if not self.client:
            return await MockEmbeddings().create(input_list, model or "mock")
        # Grok embeddings may differ; fall back to mock for now if unavailable
        return await MockEmbeddings().create(input_list, model or "mock")


class RealModelClient:
    """Unified client that can use real LLMs or fall back to mocks."""

    def __init__(self, provider: str = "openai", api_key: str | None = None, model: str | None = None):
        if provider == "grok":
            self.adapter = GrokAdapter(api_key, model)
        else:
            self.adapter = OpenAIAdapter(api_key, model)
        self.chat = self.adapter
        self.embeddings = self.adapter
