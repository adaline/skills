# Adaline Python SDK Overview

Package: `adaline-client`

Install: `pip install adaline-client`

This is a high-level overview. For full usage examples and content type schemas, see the adaline-logs skill and adaline-deployments skill.

---

## Main Classes

### Adaline

The entry point. Instantiate once with your API key and reuse throughout your application.

```python
import os
from adaline import Adaline

adaline = Adaline(api_key=os.environ["ADALINE_API_KEY"])
```

Constructor options:

| Option | Type | Required | Description |
|--------|------|----------|-------------|
| api_key | str | No | Your Adaline API key; defaults to `ADALINE_API_KEY` |
| host | str | No | Override the API base URL; defaults to `ADALINE_BASE_URL` or https://api.adaline.ai/v2 |
| debug | bool | No | Enable DEBUG-level SDK logging |

### Monitor

Returned by `adaline.init_monitor()`. Handles trace and span creation, buffering, and flushing for a specific project.

```python
monitor = adaline.init_monitor(project_id="your-project-id")
```

### Trace

Returned by `monitor.log_trace()`. Represents a single end-to-end request flow. Use `trace.log_span()` to add spans to it.

### Span

Represents a single operation within a trace (one LLM call, one tool invocation, one retrieval step, etc.). Created via `trace.log_span()` or nested with `span.log_span()`.

---

## Key Methods

### adaline.init_monitor(options)

Initialize a monitor for a project. Returns a `Monitor` instance.

```python
monitor = adaline.init_monitor(project_id="your-project-id")
```

### monitor.log_trace(options)

Create a new trace. Returns a `Trace` instance.

```python
from datetime import datetime, timezone

trace = monitor.log_trace(
    name="chat-request",
    reference_id="optional-caller-id",    # for distributed tracing
    session_id="optional-session-id",     # for grouping related traces
    tags=["optional", "tags"],
    attributes={"user_id": "u_123"},
)
# ... do work ...
trace.update({"status": "success"})
trace.end()
```

### trace.log_span(options)

Add a span to a trace. Returns a `Span` instance.

```python
from adaline_api.models.log_span_content import LogSpanContent
from adaline_api.models.log_span_model_content import LogSpanModelContent

span = trace.log_span(
    name="gpt-4o-call",
    content=LogSpanContent(LogSpanModelContent(
        type="Model",
        input=json.dumps(openai_request),
        output=json.dumps(openai_response),
    )),
    reference_id="optional-span-id",
    tags=["optional"],
    attributes={"model_name": "gpt-4o"},
)
span.update({"status": "success"})
span.end()
```

For distributed spans from another process, use the raw REST API `POST /logs/span` or the SDK `adaline.logs_api.create_log_span(...)` escape hatch with `trace_reference_id`. The `Monitor` object does not expose a top-level span creator.

### adaline.get_latest_deployment(...) / adaline.get_deployment(...)

Fetch a deployed prompt at runtime. Returns the prompt messages, model config, and metadata.

```python
deployment = await adaline.get_latest_deployment(
    prompt_id=os.environ["ADALINE_PROMPT_ID"],
    deployment_environment_id=os.environ["ADALINE_DEPLOYMENT_ENVIRONMENT_ID"],
)
```

See the adaline-deployments skill for the full response shape and how to apply variable substitution.

### monitor.flush()

Flush all buffered traces and spans to the Adaline API. Call this before process exit to avoid losing data.

```python
await monitor.flush()
```

---

## Async Support

The Python SDK is async-first. Client API calls and `monitor.flush()` are awaitable; trace/span creation and `end()` are synchronous local buffer operations:

```python
import asyncio
import json
import os
from adaline import Adaline
from adaline_api.models.log_span_content import LogSpanContent
from adaline_api.models.log_span_model_content import LogSpanModelContent

async def main():
    adaline = Adaline(api_key=os.environ["ADALINE_API_KEY"])
    monitor = adaline.init_monitor(project_id="your-project-id")

    trace = monitor.log_trace(name="chat-request")

    span = trace.log_span(
        name="gpt-4o-call",
        content=LogSpanContent(LogSpanModelContent(
            type="Model",
            input=json.dumps(openai_request),
            output=json.dumps(openai_response),
        )),
    )
    span.update({"status": "success"})
    span.end()
    trace.update({"status": "success"})
    trace.end()

    await monitor.flush()

asyncio.run(main())
```

---

## Content Types

The `content["type"]` field on a span determines how Adaline parses and displays it. Supported values:

| Type | Use for |
|------|---------|
| Model | Standard LLM chat/completion calls |
| ModelStream | Streaming LLM calls |
| Tool | Tool/function calls made by the model |
| Retrieval | Vector search, document lookup |
| Embeddings | Embedding generation |
| Function | Custom application logic |
| Guardrail | Content moderation, safety checks |
| Other | Anything else |

Pass the raw provider request and response as JSON strings in `content["input"]` and `content["output"]`. Adaline parses these to extract token counts, model names, and prompt content.

---

## Span Nesting

Use `reference_id` and `parent_reference_id` to build span trees within a trace:

```python
parent = trace.log_span(name="agent-loop", reference_id="loop-1")
parent.log_span(name="tool-call")
parent.log_span(name="llm-response")
```

---

## Detailed Usage

- Logging traces and spans: see the **adaline-logs** skill
- Fetching deployed prompts: see the **adaline-deployments** skill
