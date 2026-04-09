---
name: adaline-datasets
description: "Create and manage evaluation datasets in Adaline. Use when building test cases for prompt evaluation, importing CSV data, managing dataset columns and rows, or setting up dynamic columns."
---

# Adaline Datasets

## Concepts

Datasets in Adaline are structured tables of test cases used for prompt evaluation. Each dataset maps to a prompt through column names that match prompt variable names exactly.

Key terms:
- **Dataset** — a named table of test cases tied to a project
- **Column** — maps to a prompt variable; name must match the variable exactly
- **Row** — a single test case with values for each column
- **Dynamic column** — a column whose values are computed (by a prompt or external API) rather than entered manually
- **Column types** — `static` (manual entry), `prompt` (computed by another prompt in Adaline), `api` (fetched from an external API)

## Configuration

Set these environment variables when your Adaline credentials are available:
- `ADALINE_API_KEY` — your workspace API key (from Settings > API Keys at app.adaline.ai)
- `projectId` — your project ID (from the dashboard sidebar)

You can start integrating before you have credentials. All code examples use placeholder values — replace them with real values when ready.

There is no Adaline SDK for datasets. All operations use the REST API directly.

## Key Rule: Column Names Must Match Prompt Variables

If a prompt contains `{{user_question}}`, the dataset column name must be `user_question` (no braces, exact casing). A mismatch means the dataset row values will not populate the prompt variables during evaluation.

## Quick Triage

| Symptom | First Fix |
|---|---|
| Row values not populating prompt | Check column name matches prompt variable exactly |
| API returns 400 on row add | Verify `valuesBy=columnName` param and value format `{ "col": { "value": "..." } }` |
| More than 100 rows needed | Batch into multiple POST requests, max 100 rows each |
| Dynamic column not computing | Call POST /datasets/{id}/dynamic-columns/fetch to trigger |
| Pagination missing rows | Use `cursor` from previous response, keep `limit` consistent |

## Creating a Dataset (API Approach)

Datasets have no SDK. Use direct HTTP calls with your API key.

### Step 1: Create the dataset

```bash
curl -X POST https://api.adaline.ai/v2/datasets \
  -H "Authorization: Bearer $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "projectId": "proj_abc123",
    "title": "My Eval Dataset",
    "description": "Test cases for the support prompt"
  }'
```

### Step 2: Add columns matching prompt variables

```bash
curl -X POST https://api.adaline.ai/v2/datasets/{datasetId}/columns \
  -H "Authorization: Bearer $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "user_question",
    "type": "static"
  }'
```

### Step 3: Add rows (up to 100 per request)

```bash
curl -X POST "https://api.adaline.ai/v2/datasets/{datasetId}/rows?valuesBy=columnName" \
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

## Row Value Format

When using `valuesBy=columnName` (recommended), row values are keyed by column name:

```json
{
  "column_name": { "value": "the content" }
}
```

When using `valuesBy=columnId` (default), keys are column IDs from the dataset definition.

Always prefer `valuesBy=columnName` for readability and portability.

## Dynamic Columns

Dynamic columns compute their values automatically instead of requiring manual entry.

**Type: prompt** — another Adaline prompt generates the value for each row. Configure with:
```json
{
  "name": "expected_answer",
  "type": "prompt",
  "settings": {
    "promptId": "prompt_xyz789"
  }
}
```

**Type: api** — an external HTTP endpoint returns the value. Configure with:
```json
{
  "name": "retrieved_context",
  "type": "api",
  "settings": {
    "method": "POST",
    "url": "https://my-rag-service.com/retrieve",
    "headers": { "Authorization": "Bearer {{API_KEY}}" },
    "bodyTemplate": "{ \"query\": \"{{user_question}}\" }"
  }
}
```

Trigger computation for all rows:
```bash
curl -X POST https://api.adaline.ai/v2/datasets/{datasetId}/dynamic-columns/fetch \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

## Pagination

All list endpoints use cursor-based pagination:

```
GET /v2/datasets/{id}/rows?limit=50&cursor=<cursor>&sort=asc
```

Response includes `nextCursor`. Pass it as `cursor` in the next request. Stop when `nextCursor` is null.

## Best Practices

1. Use `valuesBy=columnName` when adding rows — more readable, survives column reordering
2. Batch row additions up to 100 rows per request to reduce API calls
3. Use CSV import via the Adaline UI for bulk data (hundreds of rows)
4. Add all columns before adding rows — avoids partial row updates
5. For dynamic columns, add static columns first, populate rows, then add and fetch dynamic columns
6. Store `datasetId` and `columnId` values — you will need them for updates and deletes

## References

See references/api.md for the full REST API reference with all 13 endpoints, request schemas, and response examples.
