# Adaline Datasets REST API Reference

Base URL: `https://api.adaline.ai/v2`

All requests require: `Authorization: Bearer $ADALINE_API_KEY`

All request and response bodies are JSON unless noted.

---

## Datasets

### GET /datasets

List datasets for a project.

**Query parameters**

| Parameter | Type | Required | Description |
|---|---|---|---|
| projectId | string | yes | Filter datasets by project |
| limit | integer | no | Max results per page (default: 20, max: 100) |
| cursor | string | no | Pagination cursor from previous response |
| sort | string | no | `asc` or `desc` by creation date (default: `desc`) |

**Example**

```bash
curl "https://api.adaline.ai/v2/datasets?projectId=proj_abc123&limit=20" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

**Response**

```json
{
  "data": [
    {
      "id": "ds_001",
      "projectId": "proj_abc123",
      "title": "Support Eval Dataset",
      "description": "Test cases for support prompt",
      "rowCount": 42,
      "createdAt": "2024-01-15T10:00:00Z",
      "updatedAt": "2024-01-15T12:00:00Z"
    }
  ],
  "nextCursor": "cursor_xyz",
  "hasMore": true
}
```

---

### POST /datasets

Create a new dataset.

**Request body**

| Field | Type | Required | Description |
|---|---|---|---|
| projectId | string | yes | Project to create dataset in |
| title | string | yes | Dataset name |
| description | string | no | Optional description |

**Example**

```bash
curl -X POST https://api.adaline.ai/v2/datasets \
  -H "Authorization: Bearer $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "projectId": "proj_abc123",
    "title": "Support Eval Dataset",
    "description": "Test cases for the support prompt v2"
  }'
```

**Response**

```json
{
  "id": "ds_001",
  "projectId": "proj_abc123",
  "title": "Support Eval Dataset",
  "description": "Test cases for the support prompt v2",
  "rowCount": 0,
  "columns": [],
  "createdAt": "2024-01-15T10:00:00Z",
  "updatedAt": "2024-01-15T10:00:00Z"
}
```

---

### GET /datasets/{id}

Get a single dataset with its column definitions.

**Path parameters**

| Parameter | Description |
|---|---|
| id | Dataset ID |

**Example**

```bash
curl https://api.adaline.ai/v2/datasets/ds_001 \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

**Response**

```json
{
  "id": "ds_001",
  "projectId": "proj_abc123",
  "title": "Support Eval Dataset",
  "description": "Test cases for the support prompt v2",
  "rowCount": 42,
  "columns": [
    {
      "id": "col_001",
      "name": "user_question",
      "type": "static",
      "settings": {}
    },
    {
      "id": "col_002",
      "name": "expected_answer",
      "type": "prompt",
      "settings": { "promptId": "prompt_xyz789" }
    }
  ],
  "createdAt": "2024-01-15T10:00:00Z",
  "updatedAt": "2024-01-15T12:00:00Z"
}
```

---

### PATCH /datasets/{id}

Update a dataset's title or description.

**Path parameters**

| Parameter | Description |
|---|---|
| id | Dataset ID |

**Request body**

| Field | Type | Required | Description |
|---|---|---|---|
| title | string | no | New title |
| description | string | no | New description |

**Example**

```bash
curl -X PATCH https://api.adaline.ai/v2/datasets/ds_001 \
  -H "Authorization: Bearer $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Support Eval Dataset v2",
    "description": "Updated test cases"
  }'
```

**Response**: Updated dataset object (same schema as GET /datasets/{id}).

---

### DELETE /datasets/{id}

Delete a dataset and all its columns and rows.

**Example**

```bash
curl -X DELETE https://api.adaline.ai/v2/datasets/ds_001 \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

**Response**: `204 No Content`

---

## Columns

### POST /datasets/{id}/columns

Add a column to a dataset. Column name must match the prompt variable name exactly (no braces).

**Path parameters**

| Parameter | Description |
|---|---|
| id | Dataset ID |

**Request body**

| Field | Type | Required | Description |
|---|---|---|---|
| name | string | yes | Column name; must match prompt variable |
| type | string | yes | `static`, `prompt`, or `api` |
| settings | object | no | Required for `prompt` and `api` types |

Settings for type `prompt`:
```json
{ "promptId": "prompt_xyz789" }
```

Settings for type `api`:
```json
{
  "method": "GET" | "POST" | "PUT",
  "url": "https://example.com/endpoint",
  "headers": { "key": "value" },
  "bodyTemplate": "{ \"query\": \"{{column_name}}\" }"
}
```

**Example — static column**

```bash
curl -X POST https://api.adaline.ai/v2/datasets/ds_001/columns \
  -H "Authorization: Bearer $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "user_question",
    "type": "static"
  }'
```

**Example — api dynamic column**

```bash
curl -X POST https://api.adaline.ai/v2/datasets/ds_001/columns \
  -H "Authorization: Bearer $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "retrieved_context",
    "type": "api",
    "settings": {
      "method": "POST",
      "url": "https://my-rag-service.com/retrieve",
      "headers": { "Authorization": "Bearer secret" },
      "bodyTemplate": "{ \"query\": \"{{user_question}}\" }"
    }
  }'
```

**Response**

```json
{
  "id": "col_003",
  "name": "retrieved_context",
  "type": "api",
  "settings": {
    "method": "POST",
    "url": "https://my-rag-service.com/retrieve",
    "headers": { "Authorization": "Bearer secret" },
    "bodyTemplate": "{ \"query\": \"{{user_question}}\" }"
  }
}
```

---

### PATCH /datasets/{id}/columns/{colId}

Update a column's name, type, or settings.

**Path parameters**

| Parameter | Description |
|---|---|
| id | Dataset ID |
| colId | Column ID |

**Example**

```bash
curl -X PATCH https://api.adaline.ai/v2/datasets/ds_001/columns/col_001 \
  -H "Authorization: Bearer $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "customer_question"
  }'
```

**Response**: Updated column object.

---

### DELETE /datasets/{id}/columns/{colId}

Delete a column and its values from all rows.

**Example**

```bash
curl -X DELETE https://api.adaline.ai/v2/datasets/ds_001/columns/col_001 \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

**Response**: `204 No Content`

---

## Rows

### GET /datasets/{id}/rows

Get rows with their values.

**Query parameters**

| Parameter | Type | Required | Description |
|---|---|---|---|
| limit | integer | no | Max rows per page (default: 50, max: 100) |
| cursor | string | no | Pagination cursor |
| sort | string | no | `asc` or `desc` by creation date |
| columns | string | no | Comma-separated column IDs to include (default: all) |

**Example**

```bash
curl "https://api.adaline.ai/v2/datasets/ds_001/rows?limit=50&sort=asc" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

**Response**

```json
{
  "data": [
    {
      "id": "row_001",
      "values": {
        "col_001": { "value": "How do I reset my password?" },
        "col_002": { "value": "Go to Settings > Security > Reset Password." }
      },
      "createdAt": "2024-01-15T10:05:00Z"
    }
  ],
  "nextCursor": "cursor_abc",
  "hasMore": false
}
```

---

### POST /datasets/{id}/rows

Add rows to a dataset. Maximum 100 rows per request.

**Query parameters**

| Parameter | Type | Required | Description |
|---|---|---|---|
| valuesBy | string | no | `columnName` or `columnId` (default: `columnId`) |

**Path parameters**

| Parameter | Description |
|---|---|
| id | Dataset ID |

**Request body**

```json
{
  "rows": [
    {
      "values": {
        "user_question": { "value": "How do I reset my password?" }
      }
    }
  ]
}
```

Use `valuesBy=columnName` to key values by column name instead of column ID.

**Example**

```bash
curl -X POST "https://api.adaline.ai/v2/datasets/ds_001/rows?valuesBy=columnName" \
  -H "Authorization: Bearer $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "rows": [
      {
        "values": {
          "user_question": { "value": "How do I reset my password?" }
        }
      },
      {
        "values": {
          "user_question": { "value": "Where is my order?" }
        }
      }
    ]
  }'
```

**Response**

```json
{
  "created": 2,
  "rows": [
    {
      "id": "row_001",
      "values": {
        "col_001": { "value": "How do I reset my password?" }
      },
      "createdAt": "2024-01-15T10:05:00Z"
    },
    {
      "id": "row_002",
      "values": {
        "col_001": { "value": "Where is my order?" }
      },
      "createdAt": "2024-01-15T10:05:01Z"
    }
  ]
}
```

---

### PATCH /datasets/{id}/rows/{rowId}

Update values in a single row.

**Path parameters**

| Parameter | Description |
|---|---|
| id | Dataset ID |
| rowId | Row ID |

**Example** (update by column ID)

```bash
curl -X PATCH https://api.adaline.ai/v2/datasets/ds_001/rows/row_001 \
  -H "Authorization: Bearer $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "values": {
      "col_001": { "value": "How do I change my password?" }
    }
  }'
```

**Response**: Updated row object.

---

### DELETE /datasets/{id}/rows/{rowId}

Delete a single row.

**Example**

```bash
curl -X DELETE https://api.adaline.ai/v2/datasets/ds_001/rows/row_001 \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

**Response**: `204 No Content`

---

## Dynamic Columns

### POST /datasets/{id}/dynamic-columns/fetch

Trigger computation of all dynamic columns (`prompt` or `api` type) for all rows. This is an async operation — the API returns immediately and computation runs in the background.

**Path parameters**

| Parameter | Description |
|---|---|
| id | Dataset ID |

**Example**

```bash
curl -X POST https://api.adaline.ai/v2/datasets/ds_001/dynamic-columns/fetch \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

**Response**

```json
{
  "jobId": "job_abc123",
  "status": "queued",
  "datasetId": "ds_001"
}
```

Poll the dataset rows after a delay to check if values have been populated. There is no webhook; use the GET /rows endpoint to verify completion.

---

## Error Responses

All errors follow a consistent shape:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Column name must match a prompt variable",
    "details": {}
  }
}
```

Common error codes:

| Code | HTTP Status | Cause |
|---|---|---|
| UNAUTHORIZED | 401 | Missing or invalid API key |
| NOT_FOUND | 404 | Dataset, column, or row ID does not exist |
| VALIDATION_ERROR | 400 | Invalid request body or query params |
| ROW_LIMIT_EXCEEDED | 400 | More than 100 rows in a single POST /rows request |
| RATE_LIMITED | 429 | Too many requests; back off and retry |
