# Adaline Providers API Reference

Base URL: `https://api.adaline.ai/v2`

All requests require the header: `Authorization: Bearer $ADALINE_API_KEY`

---

## GET /providers

List all AI providers configured in the Adaline workspace.

### Request

No query parameters.

```bash
curl -X GET "https://api.adaline.ai/v2/providers" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

### Response

```json
{
  "providers": [
    {
      "id": "prov_abc123",
      "settingId": "set_xyz789",
      "name": "openai",
      "description": "OpenAI GPT models",
      "modelSettings": {
        "temperature": { "enabled": true },
        "maxTokens": { "enabled": true }
      }
    },
    {
      "id": "prov_def456",
      "settingId": "set_uvw012",
      "name": "anthropic",
      "description": "Anthropic Claude models",
      "modelSettings": {
        "temperature": { "enabled": true },
        "maxTokens": { "enabled": true }
      }
    },
    {
      "id": "prov_ghi789",
      "settingId": "set_rst345",
      "name": "google",
      "description": "Google Gemini models",
      "modelSettings": {
        "temperature": { "enabled": true },
        "maxTokens": { "enabled": true }
      }
    }
  ]
}
```

### Response Schema

| Field | Type | Description |
|---|---|---|
| providers | array | List of configured provider objects |
| providers[].id | string | Unique provider ID (use this in other API calls) |
| providers[].settingId | string | ID of the underlying credential/configuration record |
| providers[].name | string | Provider identifier (e.g., openai, anthropic, google) |
| providers[].description | string | Human-readable description of the provider |
| providers[].modelSettings | object | Map of parameter names to enablement flags |
| providers[].modelSettings[param].enabled | boolean | Whether the provider supports this parameter |

### Status Codes

| Code | Meaning |
|---|---|
| 200 | Success |
| 401 | Invalid or missing API key |
| 500 | Server error |

---

## GET /providers/{id}

Get details for a single configured provider by ID.

### Path Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| id | string | Yes | The provider ID (from GET /providers) |

### Request

```bash
curl -X GET "https://api.adaline.ai/v2/providers/prov_abc123" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

### Response

```json
{
  "id": "prov_abc123",
  "settingId": "set_xyz789",
  "name": "openai",
  "description": "OpenAI GPT models",
  "modelSettings": {
    "temperature": { "enabled": true },
    "maxTokens": { "enabled": true }
  }
}
```

### Response Schema

| Field | Type | Description |
|---|---|---|
| id | string | Unique provider ID |
| settingId | string | ID of the underlying credential/configuration record |
| name | string | Provider identifier (e.g., openai, anthropic, google) |
| description | string | Human-readable description of the provider |
| modelSettings | object | Map of parameter names to enablement flags |
| modelSettings[param].enabled | boolean | Whether the provider supports this parameter |

### Status Codes

| Code | Meaning |
|---|---|
| 200 | Success |
| 401 | Invalid or missing API key |
| 404 | Provider not found |
| 500 | Server error |

---

## GET /models

List available models, optionally filtered by provider.

### Query Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| providerId | string | No | Filter models to a specific provider ID |

### Request

```bash
# All models across all configured providers
curl -X GET "https://api.adaline.ai/v2/models" \
  -H "Authorization: Bearer $ADALINE_API_KEY"

# Models for a specific provider
curl -X GET "https://api.adaline.ai/v2/models?providerId=prov_abc123" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

### Response

```json
{
  "models": [
    {
      "id": "mdl_111aaa",
      "providerId": "prov_abc123",
      "provider": "openai",
      "name": "gpt-4o",
      "enabled": true
    },
    {
      "id": "mdl_222bbb",
      "providerId": "prov_abc123",
      "provider": "openai",
      "name": "gpt-4o-mini",
      "enabled": true
    },
    {
      "id": "mdl_333ccc",
      "providerId": "prov_def456",
      "provider": "anthropic",
      "name": "claude-3-7-sonnet-20250219",
      "enabled": true
    },
    {
      "id": "mdl_444ddd",
      "providerId": "prov_def456",
      "provider": "anthropic",
      "name": "claude-3-5-haiku-20241022",
      "enabled": false
    }
  ]
}
```

### Response Schema

| Field | Type | Description |
|---|---|---|
| models | array | List of model objects |
| models[].id | string | Unique model ID |
| models[].providerId | string | ID of the provider this model belongs to |
| models[].provider | string | Provider name (e.g., openai, anthropic, google) |
| models[].name | string | Model identifier used in API calls (e.g., gpt-4o) |
| models[].enabled | boolean | Whether this model is available for use |

### Status Codes

| Code | Meaning |
|---|---|
| 200 | Success |
| 401 | Invalid or missing API key |
| 404 | Provider not found (when providerId is specified) |
| 500 | Server error |

---

## Supported Provider Names

| name value | Service |
|---|---|
| openai | OpenAI |
| anthropic | Anthropic |
| google | Google AI (Gemini) |
| xai | xAI (Grok) |
| azure | Azure OpenAI Service |
| bedrock | AWS Bedrock |
| vertex | Google Vertex AI |
| groq | Groq |
| open-router | OpenRouter |
| togetherai | Together AI |
| custom | Custom or self-hosted endpoint |

---

## Common modelSettings Parameters

| Parameter | Description |
|---|---|
| temperature | Controls output randomness (0.0–2.0) |
| maxTokens | Maximum number of tokens in the response |

When `enabled` is `false` for a parameter, omit that parameter from prompt configuration — the provider does not support it and supplying it may cause errors.
