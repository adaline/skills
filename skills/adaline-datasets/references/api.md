# Adaline Datasets REST API Reference

Base URL: `https://api.adaline.ai/v2`

All requests require: `Authorization: Bearer $ADALINE_API_KEY`

---

## Dataset Endpoints

| Method | Path | Description |
|---|---|---|
| GET | /datasets | List datasets |
| POST | /datasets | Create dataset |
| GET | /datasets/{datasetId} | Get dataset |
| PATCH | /datasets/{datasetId} | Update dataset metadata |
| DELETE | /datasets/{datasetId} | Delete dataset |

List query params: `projectId`, `sort`, `createdAfter`, `createdBefore`, `limit`, `cursor`.

Create body:

```json
{
  "projectId": "project_abc123",
  "title": "Support eval set",
  "icon": { "type": "emoji", "value": "📚" },
  "description": "Representative support questions"
}
```

List response uses `{ "datasets": [...], "pagination": { ... } }`.

---

## Column Endpoints

| Method | Path | Description |
|---|---|---|
| POST | /datasets/{datasetId}/columns | Add columns |
| PATCH | /datasets/{datasetId}/columns/{columnId} | Update a column |
| DELETE | /datasets/{datasetId}/columns/{columnId} | Delete a column |

Add columns body:

```json
{
  "columns": [
    { "name": "question", "type": "static" },
    {
      "name": "draft_answer",
      "type": "prompt",
      "settings": { "promptId": "prompt_abc123" }
    },
    {
      "name": "retrieved_context",
      "type": "api",
      "settings": {
        "method": "POST",
        "url": "https://example.com/retrieve",
        "headers": { "Authorization": "Bearer token" },
        "bodyTemplate": "{ \"query\": \"{{question}}\" }"
      }
    }
  ]
}
```

Column types: `static`, `prompt`, `api`.

---

## Row Endpoints

| Method | Path | Description |
|---|---|---|
| GET | /datasets/{datasetId}/rows | List rows |
| POST | /datasets/{datasetId}/rows | Add rows |
| PATCH | /datasets/{datasetId}/rows/{rowId} | Patch one row |
| DELETE | /datasets/{datasetId}/rows/{rowId} | Delete one row |

Row list query params: `columns`, `sort`, `createdAfter`, `createdBefore`, `limit`, `cursor`.

Add/patch query param: `valuesBy=columnId` or `valuesBy=columnName`.

Add rows body:

```json
{
  "rows": [
    {
      "values": {
        "question": { "value": "How do I reset my password?" },
        "expected_answer": { "value": "Send the reset link." }
      }
    }
  ]
}
```

Patch row body is a single row shape:

```json
{
  "values": {
    "expected_answer": { "value": "Send the reset email link." }
  }
}
```

The server infers cell modality from the column type. `DatasetCellInput` is `{ "value": any | null }`.

---

## Dynamic Columns

`POST /datasets/{datasetId}/dynamic-columns/fetch`

```json
{
  "columnIds": ["column_abc123"],
  "datasetRowIds": ["row_abc123"],
  "runMode": "all"
}
```

Response:

```json
{
  "datasetId": "dataset_abc123",
  "runMode": "all",
  "columnRuns": [
    {
      "columnId": "column_abc123",
      "runMode": "all",
      "totalRowsInDataset": 100,
      "processedRowsCount": 100,
      "successfulCount": 98,
      "failedCount": 2
    }
  ]
}
```

---

## Common Pitfalls

- Do not send a bare column object; use `{ "columns": [...] }`.
- Use `datasetRowIds`; the shorter legacy row-id key is not accepted.
- Do not expect `data` / `nextCursor`; current list responses use resource-specific arrays plus `pagination`.
