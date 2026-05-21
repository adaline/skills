# Adaline Deployments REST API Reference

Base URL: `https://api.adaline.ai/v2`

All requests require: `Authorization: Bearer $ADALINE_API_KEY`

---

## GET /deployments

Fetch a deployed prompt snapshot.

### Query Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `promptId` | string | yes | Prompt whose deployment should be fetched |
| `deploymentId` | string | yes | Concrete deployment ID, or `latest` / `current` |
| `deploymentEnvironmentId` | string | for latest/current | Environment used to resolve the current deployment |

### Examples

```bash
curl "https://api.adaline.ai/v2/deployments?promptId=prompt_abc123&deploymentId=latest&deploymentEnvironmentId=environment_abc123" \
  -H "Authorization: Bearer $ADALINE_API_KEY"

curl "https://api.adaline.ai/v2/deployments?promptId=prompt_abc123&deploymentId=deploy_xyz789" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

### Response Shape

```json
{
  "id": "deploy_xyz789",
  "createdAt": 1713657600000,
  "updatedAt": 1713657600000,
  "createdByUserId": "user_abc123",
  "updatedByUserId": "user_abc123",
  "projectId": "project_abc123",
  "promptId": "prompt_abc123",
  "deploymentEnvironmentId": "environment_abc123",
  "prompt": {
    "config": {
      "providerName": "openai",
      "providerId": "provider_abc123",
      "model": "gpt-4o",
      "settings": {
        "temperature": 0.3,
        "maxTokens": 1024
      }
    },
    "messages": [
      {
        "role": "system",
        "content": [
          { "modality": "text", "value": "You are a helpful support assistant." }
        ]
      },
      {
        "role": "user",
        "content": [
          { "modality": "text", "value": "Reply to {{question}}" }
        ]
      }
    ],
    "tools": [],
    "variables": [
      { "name": "question", "modality": "text" }
    ]
  }
}
```

### Important Shape Notes

- Timestamps are Unix milliseconds.
- Prompt message `content` is an array of typed content objects, not a plain string.
- Deployment config settings are nested under `prompt.config.settings`.
- Provider name is `prompt.config.providerName` on a deployment snapshot.
- Tool definitions use the current tool function schema: `{ "type": "function", "definition": { ... }, "request": ... }`.

### Error Responses

| Status | Meaning |
|---|---|
| `400` | Missing or invalid query parameters |
| `401` | Invalid or missing API key |
| `404` | Prompt, deployment, or environment not found |
| `500` / `503` | Server error; retry with exponential backoff |

### No Public Create Endpoint

The current v2 OpenAPI exposes deployment retrieval only. Do not generate examples that create deployments through the public API; deployment creation/promotion happens through the Platform UI and internal product workflows.
