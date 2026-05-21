# Adaline Deployments Python SDK Reference

Package: `adaline-client`

Install: `pip install adaline-client adaline-api`

The Python SDK is async-first. Await API calls and `monitor.flush()` inside an asyncio event loop.

## Setup

```python
from adaline import Adaline

adaline = Adaline()  # reads ADALINE_API_KEY and ADALINE_BASE_URL
```

Constructor option for a custom API host is `host`.

## Methods

```python
deployment = await adaline.get_latest_deployment(
    prompt_id="prompt_abc123",
    deployment_environment_id="environment_abc123",
)

deployment = await adaline.get_deployment(
    prompt_id="prompt_abc123",
    deployment_id="deploy_xyz789",
)
```

## Complete Inference Example

```python
import asyncio
import os
import re
from typing import Any

from adaline import Adaline
from openai import AsyncOpenAI

adaline = Adaline()
openai_client = AsyncOpenAI()


def substitute_text(value: str, variables: dict[str, str]) -> str:
    return re.sub(r"\{\{(\w+)\}\}", lambda m: variables.get(m.group(1), m.group(0)), value)


def to_openai_message(message: Any, variables: dict[str, str]) -> dict[str, str]:
    parts: list[str] = []
    for content in message.content:
        if content.modality == "text":
            parts.append(substitute_text(content.value, variables))
    return {"role": message.role, "content": "\n".join(parts)}


async def run_with_deployed_prompt(variables: dict[str, str]) -> str:
    deployment = await adaline.get_latest_deployment(
        prompt_id=os.environ["ADALINE_PROMPT_ID"],
        deployment_environment_id=os.environ["ADALINE_DEPLOYMENT_ENVIRONMENT_ID"],
    )

    messages = [to_openai_message(message, variables) for message in deployment.prompt.messages]

    response = await openai_client.chat.completions.create(
        model=deployment.prompt.config.model or "gpt-4o",
        messages=messages,
        **(deployment.prompt.config.settings or {}),
    )

    return response.choices[0].message.content or ""


asyncio.run(run_with_deployed_prompt({"question": "How do I reset my password?"}))
```

## Caching Pattern

```python
import time

_cached = None
_fetched_at = 0.0


async def get_deployment(ttl_seconds: int = 60):
    global _cached, _fetched_at
    if _cached is None or time.time() - _fetched_at > ttl_seconds:
        _cached = await adaline.get_latest_deployment(
            prompt_id=os.environ["ADALINE_PROMPT_ID"],
            deployment_environment_id=os.environ["ADALINE_DEPLOYMENT_ENVIRONMENT_ID"],
        )
        _fetched_at = time.time()
    return _cached
```
