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
| api_key | str | Yes | Your Adaline API key |
| base_url | str | No | Override the API base URL (default: https://api.adaline.ai/v2) |

### Controller

Returned by `adaline.init_controller()`. Top-level manager used to create monitors and share configuration across your application.

### Monitor

Returned by `adaline.init_monitor()` or `controller.init_monitor()`. Handles trace and span creation, buffering, and flushing for a specific project.

```python
monitor = adaline.init_monitor(project_id="your-project-id")
```

### Trace

Returned by `monitor.log_trace()`. Represents a single end-to-end request flow. Use `trace.log_span()` to add spans to it.

### Span

Represents a single operation within a trace (one LLM call, one tool invocation, one retrieval step, etc.). Created via `trace.log_span()` or `monitor.log_span()`.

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
trace.end(status="success")  # "success" | "failure" | "aborted" | "cancelled" | "pending" | "unknown"
```

### trace.log_span(options)

Add a span to a trace. Returns a `Span` instance.

```python
span = trace.log_span(
    name="gpt-4o-call",
    content={
        "type": "Model",
        "input": json.dumps(openai_request),
        "output": json.dumps(openai_response),
    },
    reference_id="optional-span-id",
    parent_reference_id="optional-parent-span-id",
    tags=["optional"],
    attributes={"model_name": "gpt-4o"},
)
span.end(status="success")  # "success" | "failure" | "aborted" | "cancelled" | "unknown"
```

### monitor.log_span(options)

Add a span to a trace identified by `trace_id` or `trace_reference_id`. Use this when adding spans from a different service or process than the one that created the trace.

```python
span = monitor.log_span(
    trace_reference_id=request_id,   # or trace_id="tr_abc123"
    name="retrieval-step",
    content={"type": "Retrieval", "input": "...", "output": "..."},
)
span.end(status="success")  # "success" | "failure" | "aborted" | "cancelled" | "unknown"
```

### monitor.get_deployment(options)

Fetch a deployed prompt at runtime. Returns the prompt messages, model config, and metadata.

```python
deployment = monitor.get_deployment(
    prompt_id=os.environ["ADALINE_PROMPT_ID"],
    deployment_environment_id=os.environ["ADALINE_DEPLOYMENT_ENVIRONMENT_ID"],
    # or: deployment_id="latest"
)
```

See the adaline-deployments skill for the full response shape and how to apply variable substitution.

### monitor.flush()

Flush all buffered traces and spans to the Adaline API. Call this before process exit to avoid losing data.

```python
monitor.flush()
```

---

## Async Support

The Python SDK supports asyncio. Use the async variants of all methods in async contexts:

```python
import asyncio
import json
import os
from adaline import Adaline

async def main():
    adaline = Adaline(api_key=os.environ["ADALINE_API_KEY"])
    monitor = adaline.init_monitor(project_id="your-project-id")

    trace = await monitor.log_trace_async(name="chat-request")

    span = await trace.log_span_async(
        name="gpt-4o-call",
        content={
            "type": "Model",
            "input": json.dumps(openai_request),
            "output": json.dumps(openai_response),
        },
    )
    await span.end_async(status="success")
    await trace.end_async(status="success")

    await monitor.flush_async()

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
trace.log_span(name="agent-loop", reference_id="loop-1", ...)
trace.log_span(name="tool-call", parent_reference_id="loop-1", ...)
trace.log_span(name="llm-response", parent_reference_id="loop-1", ...)
```

---

## Detailed Usage

- Logging traces and spans: see the **adaline-logs** skill
- Fetching deployed prompts: see the **adaline-deployments** skill
