# Adaline Prompts REST API Reference

Base URL: `https://api.adaline.ai/v2`

All requests require: `Authorization: Bearer $ADALINE_API_KEY`

---

## GET /prompts

List prompts in a project.

Query parameters: `projectId` required, plus `limit`, `cursor`, `sort`, `createdAfter`, `createdBefore`, and `fields`.

```bash
curl "https://api.adaline.ai/v2/prompts?projectId=project_abc123&limit=20" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

Response envelope:

```json
{
  "prompts": [
    {
      "id": "prompt_abc123",
      "title": "Support triage",
      "icon": { "type": "emoji", "value": "🎧" },
      "projectId": "project_abc123",
      "createdAt": 1713657600000,
      "updatedAt": 1713657600000
    }
  ],
  "pagination": {
    "limit": 20,
    "returned": 1,
    "hasMore": false,
    "nextCursor": null
  }
}
```

---

## POST /prompts

Create a prompt. Required body field: `projectId`. Optional fields: `title`, `icon`, `draft`.

```bash
curl -X POST "https://api.adaline.ai/v2/prompts" \
  -H "Authorization: Bearer $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "projectId": "project_abc123",
    "title": "Support triage",
    "icon": { "type": "emoji", "value": "🎧" },
    "draft": {
      "config": {
        "provider": "openai",
        "model": "gpt-4o",
        "settings": { "temperature": 0.3 }
      },
      "messages": [
        {
          "role": "system",
          "content": [
            { "modality": "text", "value": "You are a helpful support assistant." }
          ]
        }
      ],
      "tools": []
    }
  }'
```

Returns: `201` with a `Prompt` object.

---

## GET /prompts/{promptId}

Get a prompt by ID. Query params: `expand=playground` and `fields`.

```bash
curl "https://api.adaline.ai/v2/prompts/prompt_abc123?expand=playground" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

---

## PATCH /prompts/{promptId}

Patch prompt metadata or draft fields. Query param: optional `playgroundId` for playground-specific patching.

```bash
curl -X PATCH "https://api.adaline.ai/v2/prompts/prompt_abc123" \
  -H "Authorization: Bearer $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Renamed prompt",
    "config": {
      "provider": "openai",
      "model": "gpt-4o-mini",
      "settings": { "temperature": 0.5 }
    }
  }'
```

Returns: `200` with the updated `Prompt`.

---

## DELETE /prompts/{promptId}

```bash
curl -X DELETE "https://api.adaline.ai/v2/prompts/prompt_abc123" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

Returns: `204 No Content`.

---

## GET /prompts/{promptId}/draft

Get the current draft:

```bash
curl "https://api.adaline.ai/v2/prompts/prompt_abc123/draft" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

Draft response shape:

```json
{
  "config": {
    "provider": "openai",
    "model": "gpt-4o",
    "settings": { "temperature": 0.3 }
  },
  "messages": [
    {
      "role": "system",
      "content": [
        { "modality": "text", "value": "You are helpful." }
      ]
    }
  ],
  "tools": [],
  "variables": {
    "question": { "modality": "text" }
  }
}
```

---

## Playgrounds

```bash
curl "https://api.adaline.ai/v2/prompts/prompt_abc123/playgrounds" \
  -H "Authorization: Bearer $ADALINE_API_KEY"

curl "https://api.adaline.ai/v2/prompts/prompt_abc123/playgrounds/playground_abc123" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

---

## Shape Notes

- Prompt create body `draft` accepts `config`, `messages`, and `tools`.
- Prompt draft response includes `variables` as a map.
- Message content is a discriminated union by `modality`.
- Tool functions use `type`, `definition`, and optional `request`.
- Lists use cursor pagination, not legacy page-number pagination.
