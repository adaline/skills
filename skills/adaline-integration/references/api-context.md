# Adaline v2 API Endpoint Reference

Base URL: `https://api.adaline.ai/v2`

Authentication: `Authorization: Bearer <ADALINE_API_KEY>`

The current public API has 44 operations. Paths below are shown relative to the v2 base URL. Cursor pagination uses `limit`, `cursor`, and a `pagination` object with `hasMore` and `nextCursor`.

---

## Deployments (adaline-deployments skill)

| Method | Path | Description |
|--------|------|-------------|
| GET | /deployments | Fetch a deployed prompt snapshot by `promptId` and `deploymentId`; use `deploymentId=latest` with `deploymentEnvironmentId` for environment lookup |

There is no public deployment-creation operation in the current v2 OpenAPI. Create and promote deployments in the Adaline Platform UI, then fetch them from application code.

---

## Prompts (adaline-prompts skill)

| Method | Path | Description |
|--------|------|-------------|
| GET | /prompts | List prompts in a project |
| POST | /prompts | Create a prompt |
| GET | /prompts/{promptId} | Get a prompt by ID |
| PATCH | /prompts/{promptId} | Update prompt metadata, config, messages, tools, or playground draft data |
| DELETE | /prompts/{promptId} | Delete a prompt |
| GET | /prompts/{promptId}/draft | Get the current prompt draft |
| GET | /prompts/{promptId}/playgrounds | List playgrounds for a prompt |
| GET | /prompts/{promptId}/playgrounds/{playgroundId} | Get one playground |

List query params: `projectId` required, plus `limit`, `cursor`, `sort`, `createdAfter`, `createdBefore`, and `fields`.

---

## Datasets (adaline-datasets skill)

| Method | Path | Description |
|--------|------|-------------|
| GET | /datasets | List datasets in a project |
| POST | /datasets | Create a dataset |
| GET | /datasets/{datasetId} | Get a dataset by ID |
| PATCH | /datasets/{datasetId} | Update dataset metadata |
| DELETE | /datasets/{datasetId} | Delete a dataset |
| POST | /datasets/{datasetId}/columns | Add one or more columns |
| PATCH | /datasets/{datasetId}/columns/{columnId} | Update a column |
| DELETE | /datasets/{datasetId}/columns/{columnId} | Delete a column |
| GET | /datasets/{datasetId}/rows | List rows |
| POST | /datasets/{datasetId}/rows | Add rows |
| PATCH | /datasets/{datasetId}/rows/{rowId} | Patch a row |
| DELETE | /datasets/{datasetId}/rows/{rowId} | Delete a row |
| POST | /datasets/{datasetId}/dynamic-columns/fetch | Trigger dynamic column computation |

Rows can be addressed with `valuesBy=columnId` or `valuesBy=columnName`.

---

## Evaluators (adaline-evaluators skill)

| Method | Path | Description |
|--------|------|-------------|
| GET | /prompts/{promptId}/evaluators | List evaluators attached to a prompt |
| POST | /prompts/{promptId}/evaluators | Create an evaluator |
| GET | /prompts/{promptId}/evaluators/{evaluatorId} | Get an evaluator |
| PATCH | /prompts/{promptId}/evaluators/{evaluatorId} | Update an evaluator |
| DELETE | /prompts/{promptId}/evaluators/{evaluatorId} | Delete an evaluator |

Evaluator config is discriminated by `config.type`: `llm-as-a-judge`, `javascript`, `text-matcher`, `cost`, `latency`, or `response-length`.

---

## Evaluations (adaline-evaluations skill)

| Method | Path | Description |
|--------|------|-------------|
| GET | /prompts/{promptId}/evaluations | List evaluation runs |
| POST | /prompts/{promptId}/evaluations | Create an evaluation run |
| GET | /prompts/{promptId}/evaluations/{evaluationId} | Get evaluation status, progress, and metrics |
| GET | /prompts/{promptId}/evaluations/{evaluationId}/results | List per-row results |
| POST | /prompts/{promptId}/evaluations/{evaluationId}/cancel | Cancel a running evaluation |

Create body uses singular `evaluatorId` and optional `datasetId`. The response uses `runId`; pass that value as `{evaluationId}` for follow-up status and results calls.

---

## Logs (adaline-logs skill)

| Method | Path | Description |
|--------|------|-------------|
| POST | /logs/trace | Create a trace, optionally with inline spans |
| PATCH | /logs/trace | Update a trace by `traceId` or `referenceId` |
| POST | /logs/span | Add a span to a trace |
| POST | /logs/traces | Search traces with typed filters |
| POST | /logs/spans | Search spans with typed filters |
| GET | /logs | List lightweight trace metadata |

Trace status values include `success`, `failure`, `aborted`, `cancelled`, `pending`, and `unknown`. Span status values exclude `pending`.

---

## Projects, Providers, and Models

| Method | Path | Description |
|--------|------|-------------|
| GET | /projects | List projects |
| GET | /projects/{projectId} | Get a project |
| PATCH | /projects/{projectId} | Update project title or icon |
| GET | /providers | List configured LLM providers |
| GET | /providers/{providerId} | Get a provider, optionally with `includeModels=true` |
| GET | /models | List models, optionally filtered by `providerId` |

Provider objects use `provider` for the provider identifier. Model objects use `model` for the model identifier.

---

## Endpoint Count Summary

| Resource | Operations |
|----------|------------|
| Deployments | 1 |
| Prompts and playgrounds | 8 |
| Datasets | 13 |
| Evaluators | 5 |
| Evaluations | 5 |
| Logs | 6 |
| Projects | 3 |
| Providers | 2 |
| Models | 1 |
| **Total** | **44** |

This count is derived from the current v2 OpenAPI spec.
