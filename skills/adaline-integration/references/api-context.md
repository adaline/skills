# Adaline API Endpoint Reference

Base URL: `https://api.adaline.ai/v2`

Authentication: `Authorization: Bearer <ADALINE_API_KEY>`

All 39 endpoints are grouped by resource below. The skill column indicates which skill contains the full request/response schema for that endpoint.

---

## Logs (adaline-logs skill)

| Method | Path | Description |
|--------|------|-------------|
| POST | /v2/logs/trace | Create a trace, optionally with inline spans |
| PATCH | /v2/logs/trace | Update a trace (add attributes, feedback, tags) |
| POST | /v2/logs/span | Add a span to an existing trace |

---

## Deployments (adaline-deployments skill)

| Method | Path | Description |
|--------|------|-------------|
| GET | /v2/deployments | Fetch a deployed prompt by promptId and optional deploymentId or deploymentEnvironmentId |
| POST | /v2/deployments | Create a new deployment for a prompt version |

---

## Prompts (adaline-prompts skill)

| Method | Path | Description |
|--------|------|-------------|
| GET | /v2/prompts | List prompts in a project |
| POST | /v2/prompts | Create a new prompt |
| GET | /v2/prompts/{promptId} | Get a prompt by ID |
| PATCH | /v2/prompts/{promptId} | Update prompt metadata |
| DELETE | /v2/prompts/{promptId} | Delete a prompt |
| GET | /v2/prompts/{promptId}/versions | List versions of a prompt |
| POST | /v2/prompts/{promptId}/versions | Create a new prompt version |
| GET | /v2/prompts/{promptId}/versions/{versionId} | Get a specific version |
| PATCH | /v2/prompts/{promptId}/versions/{versionId} | Update a version |

---

## Datasets (adaline-datasets skill)

| Method | Path | Description |
|--------|------|-------------|
| GET | /v2/datasets | List datasets in a project |
| POST | /v2/datasets | Create a new dataset |
| GET | /v2/datasets/{datasetId} | Get a dataset by ID |
| PATCH | /v2/datasets/{datasetId} | Update dataset metadata |
| DELETE | /v2/datasets/{datasetId} | Delete a dataset |
| POST | /v2/datasets/{datasetId}/columns | Add columns to a dataset |
| GET | /v2/datasets/{datasetId}/rows | List rows (supports pagination via cursor and limit) |
| POST | /v2/datasets/{datasetId}/rows | Add rows to a dataset (max 100 per request) |
| DELETE | /v2/datasets/{datasetId}/rows/{rowId} | Delete a row |
| POST | /v2/datasets/{datasetId}/dynamic-columns/fetch | Trigger computation of dynamic columns |

---

## Evaluators (adaline-evaluators skill)

| Method | Path | Description |
|--------|------|-------------|
| GET | /v2/prompts/{promptId}/evaluators | List evaluators for a prompt |
| POST | /v2/prompts/{promptId}/evaluators | Create an evaluator for a prompt |
| GET | /v2/prompts/{promptId}/evaluators/{evaluatorId} | Get an evaluator by ID |
| PATCH | /v2/prompts/{promptId}/evaluators/{evaluatorId} | Update an evaluator |
| DELETE | /v2/prompts/{promptId}/evaluators/{evaluatorId} | Delete an evaluator |

---

## Evaluations (adaline-evaluations skill)

| Method | Path | Description |
|--------|------|-------------|
| GET | /v2/prompts/{promptId}/evaluations | List evaluations for a prompt |
| POST | /v2/prompts/{promptId}/evaluations | Start a new evaluation run |
| GET | /v2/prompts/{promptId}/evaluations/{evaluationId} | Get evaluation status and summary |
| GET | /v2/prompts/{promptId}/evaluations/{evaluationId}/results | Get per-row evaluation results |
| POST | /v2/prompts/{promptId}/evaluations/{evaluationId}/cancel | Cancel a running evaluation |

---

## Providers (adaline-providers skill)

| Method | Path | Description |
|--------|------|-------------|
| GET | /v2/providers | List all configured LLM providers in the workspace |
| GET | /v2/providers/{providerId} | Get a specific provider by ID |
| GET | /v2/models | List all available models across all providers |
| GET | /v2/models?providerId={id} | List models for a specific provider |

---

## Endpoint Count Summary

| Resource | Endpoints |
|----------|-----------|
| Logs | 3 |
| Deployments | 2 |
| Prompts | 9 |
| Datasets | 10 |
| Evaluators | 5 |
| Evaluations | 5 |
| Providers | 4 |
| **Total** | **38** |
