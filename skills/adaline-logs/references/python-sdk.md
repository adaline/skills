# Adaline Logs Python SDK Reference

Install: `pip install adaline-client adaline-api`

The Python SDK is async-first for API I/O. Trace/span creation and `end()` are synchronous local-buffer operations; `monitor.flush()` is async.

## Setup

```python
from adaline import Adaline

adaline = Adaline()  # reads ADALINE_API_KEY
monitor = adaline.init_monitor(project_id="project_abc123")
```

## Trace and Span Lifecycle

```python
import json
from adaline_api.models.log_span_content import LogSpanContent
from adaline_api.models.log_span_model_content import LogSpanModelContent

trace = monitor.log_trace(
    name="chat-request",
    status="unknown",
    session_id="thread-123",
    reference_id="request-123",
    tags=["production"],
    attributes={"user_id": "user_42"},
)

span = trace.log_span(
    name="llm-call",
    status="unknown",
    reference_id="span-123",
)

span.update({
    "status": "success",
    "content": LogSpanContent(LogSpanModelContent(
        type="Model",
        provider="openai",
        model="gpt-4o",
        input=json.dumps(openai_request),
        output=json.dumps(openai_response),
    )),
})
span.end()

trace.update({"status": "success"})
trace.end()

await monitor.flush()
monitor.stop()
```

## Nested Spans

```python
parent = trace.log_span(name="agent-loop", reference_id="loop-1")
child = parent.log_span(name="tool-call")
child.end()
parent.end()
```

## Content Types

In Python SDK code, pass generated model instances wrapped in `LogSpanContent(...)`.

```python
from adaline_api.models.log_span_content import LogSpanContent
from adaline_api.models.log_span_retrieval_content import LogSpanRetrievalContent

content = LogSpanContent(LogSpanRetrievalContent(
    type="Retrieval",
    input=json.dumps({"query": "refund policy"}),
    output=json.dumps({"documents": []}),
))
```

Supported concrete content models include:
- `LogSpanModelContent`
- `LogSpanModelStreamContent`
- `LogSpanToolContent`
- `LogSpanRetrievalContent`
- `LogSpanEmbeddingsContent`
- `LogSpanFunctionContent`
- `LogSpanGuardrailContent`
- `LogSpanOtherContent`

## Distributed Spans

For spans emitted by a different process, use REST `POST /logs/span` or the escape hatch `adaline.logs_api.create_log_span(...)` with `trace_reference_id`.

## Flush

```python
await monitor.flush()
monitor.stop()
```

Always await flush before serverless return or process shutdown.
