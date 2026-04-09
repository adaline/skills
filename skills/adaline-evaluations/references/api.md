# Adaline Evaluations API Reference

Base URL: `https://api.adaline.ai/v1`

Authentication: all requests require the header `x-api-key: <ADALINE_API_KEY>`.

---

## 1. Create Evaluation

Trigger a new evaluation run for a prompt against a dataset.

```
POST /prompts/{promptId}/evaluations
```

### Path Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `promptId` | string | yes | ID of the prompt to evaluate |

### Request Body (JSON)

| Field | Type | Required | Description |
|---|---|---|---|
| `datasetId` | string | yes | ID of the dataset to run the prompt against |
| `evaluatorIds` | string[] | no | IDs of evaluators to run; omit to run all active evaluators on the prompt |

### Response (201)

```json
{
  "id": "eval_01j9xkq2...",
  "promptId": "pmt_01j8abc...",
  "datasetId": "ds_01j7xyz...",
  "status": "queued",
  "progress": {
    "totalRows": 120,
    "completedRows": 0,
    "failedRows": 0,
    "percent": 0
  },
  "metrics": null,
  "createdAt": "2024-11-15T10:30:00Z",
  "updatedAt": "2024-11-15T10:30:00Z"
}
```

### curl Example

```bash
curl -X POST "https://api.adaline.ai/v1/prompts/pmt_01j8abc/evaluations" \
  -H "x-api-key: $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "datasetId": "ds_01j7xyz",
    "evaluatorIds": ["ev_01jaabc", "ev_01jabcd"]
  }'
```

---

## 2. List Evaluations

List all evaluation runs for a prompt, with progress and metrics.

```
GET /prompts/{promptId}/evaluations
```

### Path Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `promptId` | string | yes | ID of the prompt |

### Query Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `limit` | integer | no | Number of results to return (default: 20, max: 100) |
| `cursor` | string | no | Pagination cursor from previous response `nextCursor` |
| `status` | string | no | Filter by status: `queued`, `running`, `completed`, `failed`, `cancelled`, `cancelling` |

### Response (200)

```json
{
  "data": [
    {
      "id": "eval_01j9xkq2...",
      "promptId": "pmt_01j8abc...",
      "datasetId": "ds_01j7xyz...",
      "status": "completed",
      "progress": {
        "totalRows": 120,
        "completedRows": 120,
        "failedRows": 0,
        "percent": 100
      },
      "metrics": {
        "passRuns": 98,
        "failRuns": 18,
        "unknownRuns": 4,
        "totalCost": 0.2341,
        "totalLatency": 148200,
        "totalTokenCount": 84320
      },
      "createdAt": "2024-11-15T10:30:00Z",
      "updatedAt": "2024-11-15T10:45:12Z"
    }
  ],
  "nextCursor": "cur_01jabc...",
  "hasMore": true
}
```

### curl Example

```bash
curl "https://api.adaline.ai/v1/prompts/pmt_01j8abc/evaluations?limit=20&status=completed" \
  -H "x-api-key: $ADALINE_API_KEY"
```

---

## 3. Get Evaluation

Get the current status, progress, and metrics for a single evaluation run.

```
GET /prompts/{promptId}/evaluations/{evaluationId}
```

### Path Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `promptId` | string | yes | ID of the prompt |
| `evaluationId` | string | yes | ID of the evaluation run |

### Response (200)

```json
{
  "id": "eval_01j9xkq2...",
  "promptId": "pmt_01j8abc...",
  "datasetId": "ds_01j7xyz...",
  "status": "running",
  "progress": {
    "totalRows": 120,
    "completedRows": 74,
    "failedRows": 2,
    "percent": 63
  },
  "metrics": null,
  "createdAt": "2024-11-15T10:30:00Z",
  "updatedAt": "2024-11-15T10:38:45Z"
}
```

`metrics` is `null` while the evaluation is not yet `completed`. Once completed:

```json
{
  "id": "eval_01j9xkq2...",
  "status": "completed",
  "progress": {
    "totalRows": 120,
    "completedRows": 120,
    "failedRows": 0,
    "percent": 100
  },
  "metrics": {
    "passRuns": 98,
    "failRuns": 18,
    "unknownRuns": 4,
    "totalCost": 0.2341,
    "totalLatency": 148200,
    "totalTokenCount": 84320
  },
  "createdAt": "2024-11-15T10:30:00Z",
  "updatedAt": "2024-11-15T10:45:12Z"
}
```

### curl Example

```bash
curl "https://api.adaline.ai/v1/prompts/pmt_01j8abc/evaluations/eval_01j9xkq2" \
  -H "x-api-key: $ADALINE_API_KEY"
```

### Polling Pattern

Poll every 5–10 seconds until `status` is a terminal state (`completed`, `failed`, `cancelled`):

```bash
while true; do
  STATUS=$(curl -s "https://api.adaline.ai/v1/prompts/pmt_01j8abc/evaluations/eval_01j9xkq2" \
    -H "x-api-key: $ADALINE_API_KEY" | jq -r '.status')
  echo "Status: $STATUS"
  if [[ "$STATUS" == "completed" || "$STATUS" == "failed" || "$STATUS" == "cancelled" ]]; then
    break
  fi
  sleep 5
done
```

---

## 4. Get Evaluation Results

Fetch per-row results for a completed evaluation. Each row includes grade, score, reason, cost, latency, and token count.

```
GET /prompts/{promptId}/evaluations/{evaluationId}/results
```

### Path Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `promptId` | string | yes | ID of the prompt |
| `evaluationId` | string | yes | ID of the evaluation run |

### Query Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `limit` | integer | no | Number of results per page (default: 50, max: 200) |
| `cursor` | string | no | Pagination cursor from previous response `nextCursor` |
| `grade` | string | no | Filter by grade: `pass`, `fail`, or `unknown` |
| `expand` | string | no | Pass `row` to include the full dataset row input in each result |
| `sort` | string | no | Sort field: `score` (ascending) or `-score` (descending) |

### Response (200)

```json
{
  "data": [
    {
      "id": "res_01jabc...",
      "evaluationId": "eval_01j9xkq2...",
      "rowId": "row_01j6def...",
      "evaluatorId": "ev_01jaabc...",
      "grade": "fail",
      "score": 0.2,
      "reason": "The response omitted the required citation. Expected at least one source reference.",
      "cost": 0.0018,
      "latency": 1240,
      "tokenCount": 712,
      "row": null,
      "createdAt": "2024-11-15T10:42:11Z"
    },
    {
      "id": "res_01jabd...",
      "evaluationId": "eval_01j9xkq2...",
      "rowId": "row_01j6deg...",
      "evaluatorId": "ev_01jaabc...",
      "grade": "pass",
      "score": 0.91,
      "reason": "Response is accurate, cites two sources, and stays within the requested word count.",
      "cost": 0.0021,
      "latency": 1580,
      "tokenCount": 834,
      "row": null,
      "createdAt": "2024-11-15T10:42:18Z"
    }
  ],
  "nextCursor": "cur_01jabe...",
  "hasMore": true
}
```

When `expand=row` is passed, each result includes the full dataset row:

```json
{
  "row": {
    "id": "row_01j6def...",
    "variables": {
      "topic": "climate change",
      "audience": "high school students"
    }
  }
}
```

### Result Fields

| Field | Type | Description |
|---|---|---|
| `grade` | string | `pass`, `fail`, or `unknown` |
| `score` | number | 0.0–1.0 numeric score from the evaluator |
| `reason` | string | Evaluator's explanation for the grade and score |
| `cost` | number | Cost in dollars for this row's model call |
| `latency` | number | Latency in milliseconds for this row's model call |
| `tokenCount` | number | Total tokens consumed for this row |

### curl Example — Fetch Failing Results

```bash
curl "https://api.adaline.ai/v1/prompts/pmt_01j8abc/evaluations/eval_01j9xkq2/results?grade=fail&expand=row&sort=-score&limit=50" \
  -H "x-api-key: $ADALINE_API_KEY"
```

### Pagination Example

```bash
CURSOR=""
while true; do
  URL="https://api.adaline.ai/v1/prompts/pmt_01j8abc/evaluations/eval_01j9xkq2/results?limit=200"
  if [[ -n "$CURSOR" ]]; then
    URL="${URL}&cursor=${CURSOR}"
  fi
  RESPONSE=$(curl -s "$URL" -H "x-api-key: $ADALINE_API_KEY")
  echo "$RESPONSE" | jq '.data[] | {grade, score, reason}'
  HAS_MORE=$(echo "$RESPONSE" | jq -r '.hasMore')
  if [[ "$HAS_MORE" != "true" ]]; then
    break
  fi
  CURSOR=$(echo "$RESPONSE" | jq -r '.nextCursor')
done
```

---

## 5. Cancel Evaluation

Cancel a running or queued evaluation. Rows already in-flight may still complete before the status transitions to `cancelled`.

```
POST /prompts/{promptId}/evaluations/{evaluationId}/cancel
```

### Path Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `promptId` | string | yes | ID of the prompt |
| `evaluationId` | string | yes | ID of the evaluation run |

### Response (200)

```json
{
  "id": "eval_01j9xkq2...",
  "promptId": "pmt_01j8abc...",
  "datasetId": "ds_01j7xyz...",
  "status": "cancelling",
  "progress": {
    "totalRows": 120,
    "completedRows": 74,
    "failedRows": 2,
    "percent": 63
  },
  "metrics": null,
  "createdAt": "2024-11-15T10:30:00Z",
  "updatedAt": "2024-11-15T10:41:00Z"
}
```

The status will transition from `cancelling` to `cancelled` once in-flight rows finish. Poll the Get Evaluation endpoint to confirm.

### curl Example

```bash
curl -X POST "https://api.adaline.ai/v1/prompts/pmt_01j8abc/evaluations/eval_01j9xkq2/cancel" \
  -H "x-api-key: $ADALINE_API_KEY"
```

---

## Error Responses

All endpoints return standard error envelopes:

```json
{
  "error": {
    "code": "not_found",
    "message": "Evaluation eval_01j9xkq2 not found."
  }
}
```

| HTTP Status | Code | Meaning |
|---|---|---|
| 400 | `invalid_request` | Missing required field or invalid value |
| 401 | `unauthorized` | Missing or invalid `x-api-key` |
| 404 | `not_found` | `promptId`, `datasetId`, or `evaluationId` does not exist |
| 409 | `conflict` | Cannot cancel an evaluation that is already `completed` or `cancelled` |
| 429 | `rate_limited` | Concurrent evaluation limit (5) reached; wait for a run to finish |
| 500 | `internal_error` | Adaline server error; retry with exponential backoff |
