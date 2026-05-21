# Adaline Providers and Models API Reference

Base URL: `https://api.adaline.ai/v2`

All requests require: `Authorization: Bearer $ADALINE_API_KEY`

---

## GET /providers

List configured providers.

```bash
curl "https://api.adaline.ai/v2/providers" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

Response:

```json
{
  "providers": [
    {
      "id": "provider_abc123",
      "settingId": "setting_abc123",
      "provider": "openai",
      "description": "OpenAI",
      "modelSettings": [],
      "createdAt": 1713657600000,
      "updatedAt": 1713657600000
    }
  ]
}
```

## GET /providers/{providerId}

Query params:
- `includeModels`: boolean; include available models inline when true

```bash
curl "https://api.adaline.ai/v2/providers/provider_abc123?includeModels=true" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

## GET /models

List models, optionally filtered by provider.

```bash
curl "https://api.adaline.ai/v2/models?providerId=provider_abc123" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

Response:

```json
{
  "models": [
    {
      "id": "model_abc123",
      "providerId": "provider_abc123",
      "provider": "openai",
      "model": "gpt-4o",
      "enabled": true
    }
  ]
}
```

## Field Notes

- Provider identifier field is `provider`.
- Model identifier field is `model`.
- `modelSettings` is an array of provider setting metadata, not a map of runtime values.
- Runtime prompt settings belong in prompt config `settings`.
