# Adaline Evaluations REST API Reference

Base URL: `https://api.adaline.ai/v2`

All requests require: `Authorization: Bearer $ADALINE_API_KEY`

---

## POST /prompts/{promptId}/evaluations

Create an evaluation run.

Request body:

```json
{
  "evaluatorId": "evaluator_abc123",
  "datasetId": "dataset_abc123"
}
```

`evaluatorId` and `datasetId` are optional in the generated schema, but a useful run normally includes an evaluator; the evaluator itself already points at a dataset.

Response: `202 Accepted` with an `Evaluation` object:

```json
{
  "runId": "run_abc123",
  "evaluatorId": "evaluator_abc123",
  "datasetId": "dataset_abc123",
  "status": "queued",
  "progress": {
    "totalRows": 100,
    "completedRows": 0,
    "failedRows": 0,
    "percent": 0
  },
  "metrics": {
    "passRuns": 0,
    "failRuns": 0,
    "unknownRuns": 0,
    "totalCost": 0,
    "totalLatency": 0,
    "totalTokenCount": 0
  },
  "timeline": {}
}
```

Use `runId` as `{evaluationId}` in all follow-up calls.

---

## GET /prompts/{promptId}/evaluations

List evaluation runs for a prompt.

Query params: `status`, `evaluatorId`, `datasetId`, `sort`, `createdAfter`, `createdBefore`, `limit`, `cursor`.

```bash
curl "https://api.adaline.ai/v2/prompts/prompt_abc123/evaluations?status=completed&limit=20" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

Response envelope:

```json
{
  "evaluations": [
    {
      "runId": "run_abc123",
      "evaluatorId": "evaluator_abc123",
      "datasetId": "dataset_abc123",
      "status": "completed",
      "progress": { "totalRows": 100, "completedRows": 100, "failedRows": 0, "percent": 100 },
      "metrics": { "passRuns": 92, "failRuns": 6, "unknownRuns": 2, "totalCost": 0.12, "totalLatency": 84000, "totalTokenCount": 45000 },
      "timeline": {}
    }
  ],
  "pagination": { "limit": 20, "returned": 1, "hasMore": false, "nextCursor": null }
}
```

---

## GET /prompts/{promptId}/evaluations/{evaluationId}

Get one evaluation run by `runId`.

```bash
curl "https://api.adaline.ai/v2/prompts/prompt_abc123/evaluations/run_abc123" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

---

## GET /prompts/{promptId}/evaluations/{evaluationId}/results

List per-row results.

Query params:
- `grade`: `pass`, `fail`, or `unknown`
- `expand`: `row`
- `sort`: `createdAt:asc`, `createdAt:desc`, `score:asc`, or `score:desc`
- `limit`, `cursor`

```bash
curl "https://api.adaline.ai/v2/prompts/prompt_abc123/evaluations/run_abc123/results?grade=fail&expand=row&sort=score:asc&limit=50" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

Response envelope:

```json
{
  "results": [
    {
      "id": "result_abc123",
      "rowId": "row_abc123",
      "grade": "fail",
      "score": 0.42,
      "reason": "The response omitted the required citation.",
      "cost": 0.0018,
      "latency": 1240,
      "tokenCount": 712,
      "createdAt": 1713657600000,
      "row": {}
    }
  ],
  "pagination": { "limit": 50, "returned": 1, "hasMore": false, "nextCursor": null }
}
```

---

## POST /prompts/{promptId}/evaluations/{evaluationId}/cancel

Cancel a queued or running evaluation.

```bash
curl -X POST "https://api.adaline.ai/v2/prompts/prompt_abc123/evaluations/run_abc123/cancel" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

Returns the updated `Evaluation`.

---

## Status and Grade Values

Evaluation status: `queued`, `running`, `completed`, `failed`, `cancelled`, `cancelling`.

Result grade: `pass`, `fail`, `unknown`.

---

## Common Pitfalls

- Use the v2 host and bearer auth.
- Send singular `evaluatorId`; the current create body does not use the old plural evaluator field.
- Do not expect response field `id`; use `runId`.
- Do not use `sort=-score`; use `score:desc`.
