# Adaline Logs REST API Reference

Base URL: `https://api.adaline.ai/v2`

Authentication: `Authorization: Bearer <ADALINE_API_KEY>`

All request and response bodies are JSON. All timestamps are ISO 8601 strings (e.g., `"2024-01-15T10:00:00.000Z"`).

---

## POST /v2/logs/trace

Create a trace, optionally with inline spans.

### Request Body

```json
{
  "projectId": "string (required)",
  "trace": {
    "name": "string (required)",
    "status": "success | failure | aborted | cancelled | pending | unknown",
    "startedAt": "ISO 8601 timestamp",
    "endedAt": "ISO 8601 timestamp",
    "referenceId": "string — caller-supplied ID for distributed tracing",
    "sessionId": "string — groups related traces (e.g., conversation turns)",
    "tags": ["string"],
    "attributes": {
      "key": "value (string | number | boolean)"
    }
  },
  "spans": [
    {
      "name": "string (required)",
      "status": "success | failure | aborted | cancelled | unknown",
      "startedAt": "ISO 8601 timestamp",
      "endedAt": "ISO 8601 timestamp",
      "content": { ... },
      "promptId": "string — link to a saved prompt version",
      "referenceId": "string — caller-supplied span ID",
      "parentReferenceId": "string — referenceId of the parent span",
      "tags": ["string"],
      "attributes": {
        "key": "value"
      }
    }
  ]
}
```

### Response

```json
{
  "traceId": "string",
  "spanIds": ["string"]
}
```

### Examples

**curl**
```bash
curl -X POST https://api.adaline.ai/v2/logs/trace \
  -H "Authorization: Bearer $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "projectId": "proj_abc123",
    "trace": {
      "name": "rag-pipeline",
      "status": "success",
      "startedAt": "2024-01-15T10:00:00.000Z",
      "endedAt": "2024-01-15T10:00:02.100Z",
      "sessionId": "conv_xyz789"
    },
    "spans": [
      {
        "name": "embed-query",
        "status": "success",
        "startedAt": "2024-01-15T10:00:00.050Z",
        "endedAt": "2024-01-15T10:00:00.300Z",
        "content": {
          "type": "Embeddings",
          "input": "{\"model\":\"text-embedding-3-small\",\"input\":\"What is the capital of France?\"}",
          "output": "{\"data\":[{\"embedding\":[0.1,0.2,...]}]}"
        }
      },
      {
        "name": "vector-search",
        "status": "success",
        "startedAt": "2024-01-15T10:00:00.310Z",
        "endedAt": "2024-01-15T10:00:00.600Z",
        "content": {
          "type": "Retrieval",
          "input": "{\"query\":\"What is the capital of France?\",\"topK\":5}",
          "output": "{\"results\":[{\"id\":\"doc_1\",\"score\":0.97,\"text\":\"Paris is the capital...\"}]}"
        }
      },
      {
        "name": "generate-answer",
        "status": "success",
        "startedAt": "2024-01-15T10:00:00.610Z",
        "endedAt": "2024-01-15T10:00:02.050Z",
        "content": {
          "type": "Model",
          "input": "{\"model\":\"gpt-4o\",\"messages\":[{\"role\":\"user\",\"content\":\"...\"}]}",
          "output": "{\"choices\":[{\"message\":{\"role\":\"assistant\",\"content\":\"Paris is the capital of France.\"}}],\"usage\":{\"prompt_tokens\":150,\"completion_tokens\":12}}"
        }
      }
    ]
  }'
```

**TypeScript fetch**
```typescript
const response = await fetch('https://api.adaline.ai/v2/logs/trace', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${process.env.ADALINE_API_KEY}`,
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    projectId: 'proj_abc123',
    trace: {
      name: 'rag-pipeline',
      status: 'success',
      startedAt: new Date().toISOString(),
      endedAt: new Date().toISOString(),
    },
    spans: [
      {
        name: 'gpt-4o-call',
        status: 'success',
        startedAt: spanStart.toISOString(),
        endedAt: spanEnd.toISOString(),
        content: {
          type: 'Model',
          input: JSON.stringify(openaiRequest),
          output: JSON.stringify(openaiResponse),
        },
      },
    ],
  }),
});
const { traceId, spanIds } = await response.json();
```

**Python requests**
```python
import requests, os, json
from datetime import datetime, timezone

response = requests.post(
    'https://api.adaline.ai/v2/logs/trace',
    headers={
        'Authorization': f'Bearer {os.environ["ADALINE_API_KEY"]}',
        'Content-Type': 'application/json',
    },
    json={
        'projectId': 'proj_abc123',
        'trace': {
            'name': 'rag-pipeline',
            'status': 'success',
            'startedAt': datetime.now(timezone.utc).isoformat(),
            'endedAt': datetime.now(timezone.utc).isoformat(),
        },
        'spans': [
            {
                'name': 'gpt-4o-call',
                'status': 'success',
                'startedAt': span_start.isoformat(),
                'endedAt': span_end.isoformat(),
                'content': {
                    'type': 'Model',
                    'input': json.dumps(openai_request),
                    'output': json.dumps(openai_response),
                },
            }
        ],
    },
)
data = response.json()
trace_id = data['traceId']
```

---

## PATCH /v2/logs/trace

Update a trace after creation. Used to set final status, add tags, or attach attributes (e.g., user feedback scores).

### Request Body

```json
{
  "traceId": "string (required — use traceId or traceReferenceId)",
  "traceReferenceId": "string (alternative to traceId)",
  "status": "success | failure | aborted | cancelled | pending | unknown",
  "tags": {
    "operations": [
      { "operation": "create", "value": "string" },
      { "operation": "delete", "value": "string" }
    ]
  },
  "attributes": {
    "operations": [
      { "operation": "create", "key": "string", "value": "string | number | boolean" },
      { "operation": "delete", "key": "string" }
    ]
  }
}
```

### Response

```json
{ "success": true }
```

### Examples

**Add user feedback after the fact**
```bash
curl -X PATCH https://api.adaline.ai/v2/logs/trace \
  -H "Authorization: Bearer $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "traceId": "tr_abc123",
    "status": "success",
    "attributes": {
      "operations": [
        { "operation": "create", "key": "user_rating", "value": 5 },
        { "operation": "create", "key": "user_feedback", "value": "Very helpful response" }
      ]
    },
    "tags": {
      "operations": [
        { "operation": "create", "value": "user-approved" }
      ]
    }
  }'
```

**Mark trace as error via referenceId**
```bash
curl -X PATCH https://api.adaline.ai/v2/logs/trace \
  -H "Authorization: Bearer $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "traceReferenceId": "req_uuid_from_caller",
    "status": "failure",
    "attributes": {
      "operations": [
        { "operation": "create", "key": "error_message", "value": "Timeout after 30s" }
      ]
    }
  }'
```

---

## POST /v2/logs/span

Add a span to an existing trace. Use when spans are created asynchronously or from a different service than the one that created the trace.

### Request Body

```json
{
  "traceId": "string (use traceId or traceReferenceId)",
  "traceReferenceId": "string (alternative to traceId)",
  "name": "string (required)",
  "status": "success | failure | aborted | cancelled | unknown",
  "startedAt": "ISO 8601 timestamp",
  "endedAt": "ISO 8601 timestamp",
  "content": { ... },
  "promptId": "string — link to a saved prompt version in Adaline",
  "referenceId": "string — caller-supplied span ID",
  "parentReferenceId": "string — referenceId of parent span for nesting",
  "tags": ["string"],
  "attributes": {
    "key": "value"
  }
}
```

### Response

```json
{ "spanId": "string" }
```

### Examples

**curl**
```bash
curl -X POST https://api.adaline.ai/v2/logs/span \
  -H "Authorization: Bearer $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "traceId": "tr_abc123",
    "name": "tool-execution",
    "status": "success",
    "startedAt": "2024-01-15T10:00:01.000Z",
    "endedAt": "2024-01-15T10:00:01.800Z",
    "content": {
      "type": "Tool",
      "input": "{\"name\":\"get_weather\",\"arguments\":{\"city\":\"Paris\"}}",
      "output": "{\"temperature\":18,\"condition\":\"cloudy\"}"
    },
    "tags": ["tool-call", "weather-api"]
  }'
```

**TypeScript fetch**
```typescript
const response = await fetch('https://api.adaline.ai/v2/logs/span', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${process.env.ADALINE_API_KEY}`,
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    traceReferenceId: requestId,
    name: 'retrieval-service',
    status: 'success',
    startedAt: start.toISOString(),
    endedAt: end.toISOString(),
    content: {
      type: 'Retrieval',
      input: JSON.stringify(retrievalQuery),
      output: JSON.stringify(retrievalResults),
    },
  }),
});
const { spanId } = await response.json();
```

---

## Content Type Schemas

The `content` field on a span accepts one of the following structures. All `input` and `output` fields are **JSON strings** (stringify your provider request/response objects).

### Model

For standard LLM chat/completion calls.

```json
{
  "type": "Model",
  "input": "string (JSON-stringified provider request)",
  "output": "string (JSON-stringified provider response)"
}
```

Example input (OpenAI format):
```json
"{\"model\":\"gpt-4o\",\"messages\":[{\"role\":\"system\",\"content\":\"You are helpful\"},{\"role\":\"user\",\"content\":\"Hello\"}],\"temperature\":0.7}"
```

### ModelStream

For streaming LLM calls. Same shape as Model but signals to the dashboard that this was a streaming response.

```json
{
  "type": "ModelStream",
  "input": "string (JSON-stringified provider request)",
  "output": "string (JSON-stringified accumulated response or chunks)",
  "error": "string (optional)"
}
```

### Tool

For tool/function calls executed by the model.

```json
{
  "type": "Tool",
  "input": "string (JSON-stringified tool call — name + arguments)",
  "output": "string (JSON-stringified tool result)",
  "error": "string (optional)"
}
```

### Retrieval

For vector search, document lookup, or any retrieval operation.

```json
{
  "type": "Retrieval",
  "input": "string (JSON-stringified query and search params)",
  "output": "string (JSON-stringified results array)",
  "error": "string (optional)"
}
```

### Embeddings

For embedding generation calls.

```json
{
  "type": "Embeddings",
  "input": "string (JSON-stringified embedding request)",
  "output": "string (JSON-stringified embedding response with vectors)",
  "error": "string (optional)"
}
```

### Function

For custom application logic that you want to trace (e.g., a data transformation step).

```json
{
  "type": "Function",
  "input": "string (JSON-stringified function input)",
  "output": "string (JSON-stringified function output)",
  "error": "string (optional)"
}
```

### Guardrail

For content moderation, safety checks, or any validation step.

```json
{
  "type": "Guardrail",
  "input": "string (JSON-stringified content being checked)",
  "output": "string (JSON-stringified check result — passed/blocked + reason)",
  "error": "string (optional)"
}
```

### Other

Catch-all for any operation not covered by the above types.

```json
{
  "type": "Other",
  "input": "string",
  "output": "string",
  "error": "string (optional)"
}
```

---

## Error Responses

| HTTP Status | Meaning |
|---|---|
| 400 | Bad request — missing required field or invalid format |
| 401 | Unauthorized — invalid or missing API key |
| 404 | Not found — traceId or traceReferenceId does not exist |
| 429 | Rate limit exceeded |
| 500 | Internal server error |

Error body: `{ "error": "string", "message": "string" }`
