# Adaline Logs REST API Reference

Base URL: `https://api.adaline.ai/v2`

All requests require: `Authorization: Bearer $ADALINE_API_KEY`

---

## POST /logs/trace

Create a trace, optionally with child spans.

```json
{
  "projectId": "project_abc123",
  "trace": {
    "startedAt": 1713657600000,
    "endedAt": 1713657602500,
    "name": "chat-request",
    "status": "success",
    "referenceId": "request-123",
    "sessionId": "thread-123",
    "attributes": { "userId": "user_42" },
    "tags": ["production"]
  },
  "spans": [
    {
      "startedAt": 1713657600100,
      "endedAt": 1713657602400,
      "name": "llm-call",
      "status": "success",
      "referenceId": "span-123",
      "promptId": "prompt_abc123",
      "deploymentId": "deploy_abc123",
      "content": {
        "type": "Model",
        "provider": "openai",
        "model": "gpt-4o",
        "input": "{\"messages\":[]}",
        "output": "{\"choices\":[]}"
      }
    }
  ]
}
```

Response:

```json
{
  "traceId": "trace_abc123",
  "spanIds": ["span_abc123"]
}
```

Trace status values: `success`, `failure`, `aborted`, `cancelled`, `pending`, `unknown`.

Span status values: `success`, `failure`, `aborted`, `cancelled`, `unknown`.

---

## POST /logs/span

Create a span under an existing trace. Use either server ID or caller reference ID.

```json
{
  "projectId": "project_abc123",
  "span": {
    "traceReferenceId": "request-123",
    "parentReferenceId": "parent-span-123",
    "referenceId": "retrieval-span-123",
    "startedAt": 1713657600200,
    "endedAt": 1713657600500,
    "name": "retrieval",
    "status": "success",
    "content": {
      "type": "Retrieval",
      "input": "{\"query\":\"refund policy\"}",
      "output": "{\"documents\":[]}"
    }
  }
}
```

---

## PATCH /logs/trace

Update a trace by `traceId` or `referenceId`.

```json
{
  "projectId": "project_abc123",
  "referenceId": "request-123",
  "logTrace": {
    "status": "success",
    "endedAt": 1713657603000,
    "attributes": [
      { "operation": "create", "key": "feedback", "value": "thumbs_up" },
      { "operation": "delete", "key": "temporary_flag" }
    ],
    "tags": [
      { "operation": "create", "tag": "resolved" },
      { "operation": "delete", "tag": "needs-review" }
    ]
  }
}
```

---

## Search and List

| Method | Path | Description |
|---|---|---|
| POST | /logs/traces | Search traces with typed filters |
| POST | /logs/spans | Search spans with typed filters |
| GET | /logs | List lightweight trace metadata |

Search payloads use `projectId`, optional flat filters (`status`, `name`, `referenceId`, `sessionId`, time range), optional typed `filters`, `sort`, `limit`, and `cursor`.

`POST /logs/spans` also supports `promptId`, `provider`, and `model`.

---

## Span Content Types

All span content uses a `type` discriminator.

Model:

```json
{
  "type": "Model",
  "provider": "openai",
  "model": "gpt-4o",
  "input": "{\"messages\":[]}",
  "output": "{\"choices\":[]}",
  "cost": 0.001
}
```

ModelStream:

```json
{
  "type": "ModelStream",
  "provider": "openai",
  "model": "gpt-4o",
  "input": "{\"messages\":[]}",
  "output": "chunk text",
  "aggregateOutput": "{\"content\":\"final\"}"
}
```

Tool / Retrieval / Embeddings / Function / Guardrail / Other:

```json
{
  "type": "Tool",
  "input": "{\"name\":\"search\"}",
  "output": "{\"results\":[]}"
}
```

For these types, set `type` to `Tool`, `Retrieval`, `Embeddings`, `Function`, `Guardrail`, or `Other`.

---

## Common Pitfalls

- Do not send ISO timestamp strings; use Unix milliseconds.
- Do not put `attributes` or `tags` at the top level of `PATCH /logs/trace`; they belong under `logTrace`.
- Do not use `pending` for spans; it is trace-only.
- Keep `input` and `output` as valid JSON strings whenever possible.
