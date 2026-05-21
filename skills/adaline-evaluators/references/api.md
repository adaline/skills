# Adaline Evaluators REST API Reference

Base URL: `https://api.adaline.ai/v2`

All requests require: `Authorization: Bearer $ADALINE_API_KEY`

---

## Endpoints

| Method | Path | Description |
|---|---|---|
| GET | /prompts/{promptId}/evaluators | List evaluators |
| POST | /prompts/{promptId}/evaluators | Create evaluator |
| GET | /prompts/{promptId}/evaluators/{evaluatorId} | Get evaluator |
| PATCH | /prompts/{promptId}/evaluators/{evaluatorId} | Update evaluator |
| DELETE | /prompts/{promptId}/evaluators/{evaluatorId} | Delete evaluator |

List query params: `limit`, `cursor`, `sort`, `createdAfter`, `createdBefore`.

---

## List Evaluators

```bash
curl "https://api.adaline.ai/v2/prompts/prompt_abc123/evaluators?limit=20" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

List responses are lightweight and do not include full config:

```json
{
  "evaluators": [
    {
      "id": "evaluator_abc123",
      "promptId": "prompt_abc123",
      "title": "Factual accuracy",
      "datasetId": "dataset_abc123",
      "status": "active",
      "createdAt": 1713657600000,
      "updatedAt": 1713657600000
    }
  ],
  "pagination": { "limit": 20, "returned": 1, "hasMore": false, "nextCursor": null }
}
```

---

## Create Evaluator

Required body fields: `projectId`, `title`, `datasetId`, `config`.

```bash
curl -X POST "https://api.adaline.ai/v2/prompts/prompt_abc123/evaluators" \
  -H "Authorization: Bearer $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "projectId": "project_abc123",
    "title": "Factual accuracy",
    "datasetId": "dataset_abc123",
    "config": {
      "type": "llm-as-a-judge",
      "value": "Pass only if all claims are grounded in the reference answer."
    }
  }'
```

Response includes the full `Evaluator` object, including `config`.

---

## Config Shapes

### LLM-as-a-Judge

```json
{
  "type": "llm-as-a-judge",
  "value": "Pass only if the answer is accurate and complete."
}
```

### JavaScript

```json
{
  "type": "javascript",
  "value": "try { const parsed = JSON.parse(output); return parsed.answer ? 'pass' : 'fail'; } catch { return 'fail'; }"
}
```

### Text Matcher

```json
{
  "type": "text-matcher",
  "value": {
    "operator": "contains-all",
    "value": ["Summary", "Recommendation"]
  }
}
```

`value.operator`: `regex`, `equals`, `starts-with`, `ends-with`, `contains-all`, `contains-any`, or `not-contains-any`.

`value.value`: string or string array, depending on operator.

### Cost

```json
{
  "type": "cost",
  "value": {
    "value": 0.01,
    "unit": "USD",
    "operator": "less"
  }
}
```

### Latency

```json
{
  "type": "latency",
  "value": {
    "value": 2000,
    "unit": "ms",
    "operator": "less"
  }
}
```

### Response Length

```json
{
  "type": "response-length",
  "value": {
    "value": 200,
    "unit": "words",
    "operator": "less"
  }
}
```

Comparison operators: `less`, `greater`, `equals`.

---

## Get, Update, Delete

```bash
curl "https://api.adaline.ai/v2/prompts/prompt_abc123/evaluators/evaluator_abc123" \
  -H "Authorization: Bearer $ADALINE_API_KEY"

curl -X PATCH "https://api.adaline.ai/v2/prompts/prompt_abc123/evaluators/evaluator_abc123" \
  -H "Authorization: Bearer $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Updated factual accuracy",
    "config": {
      "type": "llm-as-a-judge",
      "value": "Updated rubric."
    }
  }'

curl -X DELETE "https://api.adaline.ai/v2/prompts/prompt_abc123/evaluators/evaluator_abc123" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

Delete returns `204 No Content`.

---

## Common Pitfalls

- Do not include legacy `group` fields.
- Do not wrap performance rules in `{ "threshold": ... }`.
- Do not use `pattern` / `patterns`; use `value.value`.
- Do not expect config in list results; fetch the evaluator by ID.
