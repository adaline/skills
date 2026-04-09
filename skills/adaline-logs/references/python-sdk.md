# Adaline Logs Python SDK Reference

## Install

```bash
pip install adaline-client
```

## Setup

```python
import os
from adaline import Adaline

adaline = Adaline(api_key=os.environ["ADALINE_API_KEY"])
```

`Adaline` constructor parameters:

| Parameter | Type | Required | Description |
|---|---|---|---|
| api_key | str | yes | Your Adaline API key |
| base_url | str | no | Override API base URL (default: https://api.adaline.ai/v2) |

---

## Monitor

### adaline.init_monitor(project_id)

Returns a `Monitor` instance scoped to a project.

```python
monitor = adaline.init_monitor(project_id="your-project-id")
```

Parameters:

| Parameter | Type | Required | Description |
|---|---|---|---|
| project_id | str | yes | Target project ID from the Adaline dashboard |

---

## Trace

### monitor.log_trace(...)

Creates a trace and returns a `Trace` instance for adding spans. The SDK records timestamps internally; call `trace.end()` when the traced work is complete.

```python
trace = monitor.log_trace(
    name="chat-request",
    status="unknown",
    reference_id="req_uuid_abc",
    session_id="conv_xyz",
    tags=["production", "gpt-4o"],
    attributes={"user_id": "user_123", "region": "us-east-1"},
)

# ... do work ...

trace.update({"status": "success"})
trace.end()  # marks trace + children ready for flush
```

Parameters:

| Parameter | Type | Required | Description |
|---|---|---|---|
| name | str | yes | Human-readable trace name |
| status | str | no | 'success', 'failure', 'aborted', 'cancelled', 'pending', or 'unknown' |
| reference_id | str | no | Caller-supplied ID for distributed tracing |
| session_id | str | no | Group related traces (e.g., conversation turns) |
| tags | list[str] | no | Filterable string labels |
| attributes | dict[str, str \| int \| float \| bool] | no | Key-value metadata |

Returns: `Trace`

---

## Span

### trace.log_span(...)

Adds a span to the trace. The SDK records timestamps internally; call `span.end()` when the span's work is complete.

```python
span = trace.log_span(
    name="gpt-4o-call",
    status="success",
    content={
        "type": "Model",
        "input": json.dumps(openai_request),
        "output": json.dumps(openai_response),
    },
    prompt_id="prompt_v3_abc",
    reference_id="span_llm_1",
    parent_reference_id="span_agent_loop",
    tags=["llm", "gpt-4o"],
    attributes={"model": "gpt-4o", "prompt_tokens": 150, "completion_tokens": 42},
)

span.end()  # marks span ready for flush
```

Parameters:

| Parameter | Type | Required | Description |
|---|---|---|---|
| name | str | yes | Human-readable span name |
| status | str | no | 'success', 'failure', 'aborted', 'cancelled', or 'unknown' |
| content | dict | no | Structured payload (see Content Types below) |
| prompt_id | str | no | Link to a saved prompt version in Adaline |
| reference_id | str | no | Caller-supplied span ID |
| parent_reference_id | str | no | reference_id of the parent span for nesting |
| tags | list[str] | no | Filterable string labels |
| attributes | dict[str, str \| int \| float \| bool] | no | Key-value metadata |

Returns: `Span`

---

## Content Types

The `content` dict uses a `type` key to identify the span category. All `input` and `output` values are **JSON strings** (use `json.dumps()` on your objects).

```python
import json

# Model — LLM chat/completion call
content = {
    "type": "Model",
    "input": json.dumps(provider_request),
    "output": json.dumps(provider_response),
}

# ModelStream — streaming LLM call
content = {
    "type": "ModelStream",
    "input": json.dumps(provider_request),
    "output": json.dumps(accumulated_response),
}

# Tool — tool/function call made by the model
content = {
    "type": "Tool",
    "input": json.dumps({"name": "get_weather", "arguments": {"city": "Paris"}}),
    "output": json.dumps({"temperature": 18, "condition": "cloudy"}),
}

# Retrieval — vector search or document lookup
content = {
    "type": "Retrieval",
    "input": json.dumps({"query": "Paris capital", "top_k": 5}),
    "output": json.dumps(retrieval_results),
}

# Embeddings — embedding generation
content = {
    "type": "Embeddings",
    "input": json.dumps(embedding_request),
    "output": json.dumps(embedding_response),
}

# Function — custom application logic
content = {
    "type": "Function",
    "input": json.dumps(function_input),
    "output": json.dumps(function_output),
}

# Guardrail — content moderation or safety check
content = {
    "type": "Guardrail",
    "input": json.dumps({"text": user_input}),
    "output": json.dumps({"passed": True, "flags": []}),
}

# Other — anything else
content = {
    "type": "Other",
    "input": json.dumps(anything),
    "output": json.dumps(anything),
}
```

---

## Flush

### monitor.flush()

Flushes any buffered spans to the Adaline API. Always call before process exit. The Python SDK is async-first; use `await monitor.flush()` in async contexts.

```python
# async context
await monitor.flush()

# sync context (blocks until complete)
monitor.flush()
```

---

## Full Example: Wrapping an OpenAI Call (Sync)

```python
import json
import os

import openai
from adaline import Adaline

openai_client = openai.OpenAI(api_key=os.environ["OPENAI_API_KEY"])
adaline = Adaline(api_key=os.environ["ADALINE_API_KEY"])
monitor = adaline.init_monitor(project_id=os.environ["ADALINE_PROJECT_ID"])


def chat_with_observability(user_message: str, session_id: str) -> str:
    openai_request = {
        "model": "gpt-4o",
        "messages": [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": user_message},
        ],
        "temperature": 0.7,
    }

    trace = monitor.log_trace(
        name="chat-request",
        status="unknown",
        session_id=session_id,
        tags=["chat", "gpt-4o"],
        attributes={"user_id": session_id},
    )

    openai_response = None
    span_status = "success"

    try:
        openai_response = openai_client.chat.completions.create(**openai_request)
        return openai_response.choices[0].message.content or ""
    except Exception as e:
        span_status = "failure"
        raise
    finally:
        span = trace.log_span(
            name="gpt-4o-completion",
            status=span_status,
            content={
                "type": "Model",
                "input": json.dumps(openai_request),
                "output": json.dumps(openai_response.model_dump()) if openai_response else None,
            },
            attributes={
                "model": "gpt-4o",
                "prompt_tokens": openai_response.usage.prompt_tokens if openai_response and openai_response.usage else 0,
                "completion_tokens": openai_response.usage.completion_tokens if openai_response and openai_response.usage else 0,
            },
        )
        span.end()

        trace.update({"status": span_status})
        trace.end()

        monitor.flush()


# Usage
reply = chat_with_observability("What is the capital of France?", "conv_001")
print(reply)
```

---

## Full Example: Async Support with asyncio

```python
import asyncio
import json
import os

import openai
from adaline import Adaline

openai_client = openai.AsyncOpenAI(api_key=os.environ["OPENAI_API_KEY"])
adaline = Adaline(api_key=os.environ["ADALINE_API_KEY"])
monitor = adaline.init_monitor(project_id=os.environ["ADALINE_PROJECT_ID"])


async def async_chat(user_message: str, session_id: str) -> str:
    openai_request = {
        "model": "gpt-4o",
        "messages": [{"role": "user", "content": user_message}],
    }

    trace = monitor.log_trace(
        name="async-chat-request",
        status="unknown",
        session_id=session_id,
    )

    openai_response = await openai_client.chat.completions.create(**openai_request)

    span = trace.log_span(
        name="gpt-4o-completion",
        status="success",
        content={
            "type": "Model",
            "input": json.dumps(openai_request),
            "output": json.dumps(openai_response.model_dump()),
        },
        attributes={
            "prompt_tokens": openai_response.usage.prompt_tokens if openai_response.usage else 0,
            "completion_tokens": openai_response.usage.completion_tokens if openai_response.usage else 0,
        },
    )
    span.end()

    trace.update({"status": "success"})
    trace.end()

    await monitor.flush()
    return openai_response.choices[0].message.content or ""


# Usage
reply = asyncio.run(async_chat("What is the capital of France?", "conv_001"))
print(reply)
```

---

## Full Example: RAG Pipeline

```python
import json
import os

from adaline import Adaline

adaline = Adaline(api_key=os.environ["ADALINE_API_KEY"])
monitor = adaline.init_monitor(project_id=os.environ["ADALINE_PROJECT_ID"])


def rag_query(query: str) -> str:
    trace = monitor.log_trace(
        name="rag-query",
        status="unknown",
    )

    try:
        # Embedding step
        embedding = generate_embedding(query)
        embed_span = trace.log_span(
            name="embed-query",
            status="success",
            content={
                "type": "Embeddings",
                "input": json.dumps({"model": "text-embedding-3-small", "input": query}),
                "output": json.dumps({"dimensions": len(embedding)}),
            },
        )
        embed_span.end()

        # Retrieval step
        docs = vector_search(embedding, top_k=5)
        retrieve_span = trace.log_span(
            name="vector-search",
            status="success",
            content={
                "type": "Retrieval",
                "input": json.dumps({"top_k": 5}),
                "output": json.dumps(docs),
            },
        )
        retrieve_span.end()

        # Generation step
        answer = generate_answer(query, docs)
        llm_span = trace.log_span(
            name="generate-answer",
            status="success",
            content={
                "type": "Model",
                "input": json.dumps({"model": "gpt-4o", "messages": build_messages(query, docs)}),
                "output": json.dumps(answer),
            },
        )
        llm_span.end()

        trace.update({"status": "success"})
        return answer["choices"][0]["message"]["content"]
    except Exception:
        trace.update({"status": "failure"})
        raise
    finally:
        trace.end()
        monitor.flush()
```

---

## Distributed Tracing Example

When multiple services contribute spans to a single logical request:

```python
# Service A — creates the trace with a reference_id
import uuid

request_id = str(uuid.uuid4())

trace = monitor.log_trace(
    name="orchestrator",
    status="unknown",
    reference_id=request_id,
)

# Pass request_id to downstream services via headers or message queue

# Service B — adds a span using traceReferenceId (REST API)
import requests

requests.post(
    "https://api.adaline.ai/v2/logs/span",
    headers={"Authorization": f"Bearer {os.environ['ADALINE_API_KEY']}"},
    json={
        "traceReferenceId": request_id,
        "name": "retrieval-service",
        "status": "success",
        "startedAt": span_start.isoformat(),
        "endedAt": span_end.isoformat(),
        "content": {
            "type": "Retrieval",
            "input": json.dumps(retrieval_query),
            "output": json.dumps(retrieval_results),
        },
    },
)
```
