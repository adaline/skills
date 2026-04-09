# Adaline Evaluators API Reference

Base URL: `https://api.adaline.ai/v2`

All requests require:
- `Authorization: Bearer $ADALINE_API_KEY`
- `Content-Type: application/json`

---

## Endpoints

### List Evaluators

`GET /prompts/{promptId}/evaluators`

Returns all evaluators attached to a prompt. Supports pagination.

Query parameters:
- `page` (integer, optional) — page number, 1-indexed
- `pageSize` (integer, optional) — results per page

Request:

```bash
curl -X GET "https://api.adaline.ai/v2/prompts/{promptId}/evaluators?page=1&pageSize=20" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

Response:

```json
{
  "data": [
    {
      "id": "eval_abc123",
      "promptId": "prompt_xyz",
      "projectId": "proj_123",
      "title": "Factual accuracy judge",
      "datasetId": "ds_456",
      "config": {
        "type": "llm-as-a-judge",
        "group": "ai-powered",
        "value": "Does the response answer the question accurately?"
      },
      "createdAt": "2024-01-15T10:00:00.000Z",
      "updatedAt": "2024-01-15T10:00:00.000Z"
    }
  ],
  "pagination": {
    "page": 1,
    "pageSize": 20,
    "total": 1
  }
}
```

---

### Create Evaluator

`POST /prompts/{promptId}/evaluators`

Creates a new evaluator and attaches it to the specified prompt.

Required body fields:
- `projectId` (string) — project the prompt belongs to
- `title` (string) — human-readable name for the evaluator
- `datasetId` (string) — dataset to run evaluations against
- `config` (object) — evaluator configuration (see Config Formats below)

#### LLM-as-a-Judge

```bash
curl -X POST "https://api.adaline.ai/v2/prompts/{promptId}/evaluators" \
  -H "Authorization: Bearer $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "projectId": "proj_123",
    "title": "Factual accuracy judge",
    "datasetId": "ds_456",
    "config": {
      "type": "llm-as-a-judge",
      "group": "ai-powered",
      "value": "Does the response answer the user question completely and without hallucination? Pass if all claims are grounded in the provided context. Fail if any claim is fabricated or not supported by the context."
    }
  }'
```

#### JavaScript

```bash
curl -X POST "https://api.adaline.ai/v2/prompts/{promptId}/evaluators" \
  -H "Authorization: Bearer $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "projectId": "proj_123",
    "title": "Valid JSON with required fields",
    "datasetId": "ds_456",
    "config": {
      "type": "javascript",
      "group": "code",
      "value": "try { const parsed = JSON.parse(output); return (parsed.hasOwnProperty(\"answer\") && parsed.hasOwnProperty(\"confidence\")) ? \"pass\" : \"fail\"; } catch (e) { return \"fail\"; }"
    }
  }'
```

The JavaScript function body receives three variables:
- `output` (string) — the model response text
- `input` (string) — the prompt input
- `expectedOutput` (string) — expected output from the dataset row, if set

Return `'pass'` or `'fail'` as a string.

#### Text Matcher — contains-all

```bash
curl -X POST "https://api.adaline.ai/v2/prompts/{promptId}/evaluators" \
  -H "Authorization: Bearer $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "projectId": "proj_123",
    "title": "Required sections present",
    "datasetId": "ds_456",
    "config": {
      "type": "text-matcher",
      "group": "code",
      "value": {
        "operator": "contains-all",
        "patterns": ["## Summary", "## Recommendations"]
      }
    }
  }'
```

#### Text Matcher — regex

```bash
curl -X POST "https://api.adaline.ai/v2/prompts/{promptId}/evaluators" \
  -H "Authorization: Bearer $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "projectId": "proj_123",
    "title": "Starts with greeting",
    "datasetId": "ds_456",
    "config": {
      "type": "text-matcher",
      "group": "code",
      "value": {
        "operator": "regex",
        "pattern": "^(Hello|Hi|Hey)[,!]"
      }
    }
  }'
```

Text Matcher operators and their value shape:

| Operator | Value shape | Description |
|---|---|---|
| `regex` | `{ "operator": "regex", "pattern": "string" }` | Output matches regular expression |
| `equals` | `{ "operator": "equals", "pattern": "string" }` | Output exactly equals pattern |
| `starts-with` | `{ "operator": "starts-with", "pattern": "string" }` | Output starts with pattern |
| `ends-with` | `{ "operator": "ends-with", "pattern": "string" }` | Output ends with pattern |
| `contains-all` | `{ "operator": "contains-all", "patterns": ["string"] }` | Output contains all listed strings |
| `contains-any` | `{ "operator": "contains-any", "patterns": ["string"] }` | Output contains at least one listed string |
| `not-contains-any` | `{ "operator": "not-contains-any", "patterns": ["string"] }` | Output contains none of the listed strings |

#### Cost

```bash
curl -X POST "https://api.adaline.ai/v2/prompts/{promptId}/evaluators" \
  -H "Authorization: Bearer $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "projectId": "proj_123",
    "title": "Under $0.01 per run",
    "datasetId": "ds_456",
    "config": {
      "type": "cost",
      "group": "performance",
      "value": {
        "threshold": {
          "value": 0.01,
          "unit": "USD",
          "operator": "less"
        }
      }
    }
  }'
```

#### Latency

```bash
curl -X POST "https://api.adaline.ai/v2/prompts/{promptId}/evaluators" \
  -H "Authorization: Bearer $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "projectId": "proj_123",
    "title": "Response under 2 seconds",
    "datasetId": "ds_456",
    "config": {
      "type": "latency",
      "group": "performance",
      "value": {
        "threshold": {
          "value": 2000,
          "unit": "ms",
          "operator": "less"
        }
      }
    }
  }'
```

#### Response Length

```bash
curl -X POST "https://api.adaline.ai/v2/prompts/{promptId}/evaluators" \
  -H "Authorization: Bearer $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "projectId": "proj_123",
    "title": "Response under 200 words",
    "datasetId": "ds_456",
    "config": {
      "type": "response-length",
      "group": "performance",
      "value": {
        "threshold": {
          "value": 200,
          "unit": "words",
          "operator": "less"
        }
      }
    }
  }'
```

Response Length units: `words`, `tokens`, `characters`

Create response (all types):

```json
{
  "id": "eval_abc123",
  "promptId": "prompt_xyz",
  "projectId": "proj_123",
  "title": "Response under 200 words",
  "datasetId": "ds_456",
  "config": {
    "type": "response-length",
    "group": "performance",
    "value": {
      "threshold": {
        "value": 200,
        "unit": "words",
        "operator": "less"
      }
    }
  },
  "createdAt": "2024-01-15T10:00:00.000Z",
  "updatedAt": "2024-01-15T10:00:00.000Z"
}
```

---

### Get Evaluator

`GET /prompts/{promptId}/evaluators/{id}`

Returns a single evaluator by ID.

```bash
curl -X GET "https://api.adaline.ai/v2/prompts/{promptId}/evaluators/{id}" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

Response: same shape as a single item in the list response.

---

### Update Evaluator

`PATCH /prompts/{promptId}/evaluators/{id}`

Updates an existing evaluator. Send only the fields you want to change.

```bash
curl -X PATCH "https://api.adaline.ai/v2/prompts/{promptId}/evaluators/{id}" \
  -H "Authorization: Bearer $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Updated evaluator title",
    "config": {
      "type": "llm-as-a-judge",
      "group": "ai-powered",
      "value": "Updated rubric: does the response stay on topic and answer the question directly?"
    }
  }'
```

Response: updated evaluator object.

---

### Delete Evaluator

`DELETE /prompts/{promptId}/evaluators/{id}`

Removes an evaluator from the prompt.

```bash
curl -X DELETE "https://api.adaline.ai/v2/prompts/{promptId}/evaluators/{id}" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

Response: `204 No Content`

---

## Config Formats Summary

| Type | Group | value shape |
|---|---|---|
| `llm-as-a-judge` | `ai-powered` | string (rubric) |
| `javascript` | `code` | string (function body) |
| `text-matcher` | `code` | object with `operator` and `pattern` or `patterns` |
| `cost` | `performance` | `{ threshold: { value: number, unit: "USD", operator: string } }` |
| `latency` | `performance` | `{ threshold: { value: number, unit: "ms", operator: string } }` |
| `response-length` | `performance` | `{ threshold: { value: number, unit: "words"\|"tokens"\|"characters", operator: string } }` |

Threshold operators: `less`, `greater`, `equals`
