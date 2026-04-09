# Adaline Python SDK Reference

## Installation

```bash
pip install adaline-client
```

## Setup

```python
import os
from adaline import Adaline

adaline = Adaline(api_key=os.environ["ADALINE_API_KEY"])
```

## adaline.get_latest_deployment()

Fetches the latest deployment for an environment.

### Signature

```python
adaline.get_latest_deployment(
    prompt_id: str,
    deployment_environment_id: str,
) -> Deployment
```

### Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `prompt_id` | str | Yes | The ID of the prompt to fetch |
| `deployment_environment_id` | str | Yes | The environment to fetch from |

---

## adaline.get_deployment()

Fetches a specific deployment by its deployment ID.

### Signature

```python
adaline.get_deployment(
    prompt_id: str,
    deployment_id: str,
) -> Deployment
```

### Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `prompt_id` | str | Yes | The ID of the prompt to fetch |
| `deployment_id` | str | Yes | The specific deployment ID to fetch |

---

### Return Type

```python
from dataclasses import dataclass
from typing import Any

@dataclass
class PromptConfig:
    provider: str
    model: str
    temperature: float | None
    max_tokens: int | None
    top_p: float | None
    frequency_penalty: float | None
    presence_penalty: float | None

@dataclass
class Message:
    role: str   # "system", "user", or "assistant"
    content: str

@dataclass
class Variable:
    name: str
    type: str
    description: str | None

@dataclass
class Tool:
    name: str
    description: str
    parameters: dict[str, Any]

@dataclass
class Prompt:
    config: PromptConfig
    messages: list[Message]
    variables: list[Variable]
    tools: list[Tool]

@dataclass
class Deployment:
    id: str
    created_at: str
    prompt_id: str
    deployment_environment_id: str
    prompt: Prompt
```

## Usage Examples

### Fetch and Cache at Startup

```python
import os
from functools import lru_cache
from adaline import Adaline

adaline = Adaline(api_key=os.environ["ADALINE_API_KEY"])

_deployment_cache: dict = {}

def get_deployment_config():
    key = (os.environ["PROMPT_ID"], os.environ["DEPLOYMENT_ENV_ID"])
    if key not in _deployment_cache:
        _deployment_cache[key] = adaline.get_latest_deployment(
            prompt_id=os.environ["PROMPT_ID"],
            deployment_environment_id=os.environ["DEPLOYMENT_ENV_ID"],
        )
    return _deployment_cache[key]
```

### Fetch Deployment and Use Config to Make an LLM Call

```python
import os
import re
from adaline import Adaline
from openai import OpenAI

adaline = Adaline(api_key=os.environ["ADALINE_API_KEY"])
openai_client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

def run_with_deployed_prompt(variables: dict[str, str]) -> str:
    # 1. Fetch the deployed prompt config
    deployment = adaline.get_latest_deployment(
        prompt_id=os.environ["PROMPT_ID"],
        deployment_environment_id=os.environ["DEPLOYMENT_ENV_ID"],
    )

    config = deployment.prompt.config
    messages = deployment.prompt.messages

    # 2. Substitute variables into message templates
    def substitute(content: str) -> str:
        return re.sub(
            r"\{\{(\w+)\}\}",
            lambda m: variables.get(m.group(1), m.group(0)),
            content,
        )

    resolved_messages = [
        {"role": msg.role, "content": substitute(msg.content)}
        for msg in messages
    ]

    # 3. Build tool definitions if any
    tools = None
    if deployment.prompt.tools:
        tools = [
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.parameters,
                },
            }
            for tool in deployment.prompt.tools
        ]

    # 4. Call the LLM using the deployment's model config
    response = openai_client.chat.completions.create(
        model=config.model,
        messages=resolved_messages,
        temperature=config.temperature,
        max_tokens=config.max_tokens,
        tools=tools,
    )

    return response.choices[0].message.content


# Usage
result = run_with_deployed_prompt({
    "userName": "Alice",
    "userMessage": "What is the weather today?",
})
print(result)
```

### Invalidate Cache on Webhook (FastAPI)

```python
import hashlib
import hmac
import os
from fastapi import FastAPI, Request, Response

app = FastAPI()

deployment_cache: dict = {}

@app.post("/webhooks/adaline")
async def handle_webhook(request: Request):
    raw_body = await request.body()
    signature_header = request.headers.get("x-adaline-signature", "")
    provided_sig = signature_header.replace("sha256=", "")

    expected_sig = hmac.new(
        os.environ["ADALINE_WEBHOOK_SECRET"].encode(),
        raw_body,
        hashlib.sha256,
    ).hexdigest()

    if not hmac.compare_digest(provided_sig, expected_sig):
        return Response(content="Invalid signature", status_code=401)

    import json
    event = json.loads(raw_body)
    if event.get("event") == "create-deployment":
        # Clear cache so the next request fetches the new deployment
        deployment_cache.clear()

    return {"received": True}
```

### Fetch a Specific Deployment by ID

```python
deployment = adaline.get_deployment(
    prompt_id="pmt_abc123",
    deployment_id="dep_def456",   # pin to a specific version
)
```
