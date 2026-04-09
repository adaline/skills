# Adaline Prompts REST API Reference

Base URL: `https://api.adaline.ai/v2`

All requests require the header:
```
Authorization: Bearer <ADALINE_API_KEY>
```

---

## GET /prompts

List prompts in a project with pagination.

### Query Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| projectId | string | yes | The project to list prompts from |
| page | integer | no | Page number, starting at 1 (default: 1) |
| pageSize | integer | no | Results per page, max 100 (default: 20) |

### Example Request

```bash
curl -X GET "https://api.adaline.ai/v2/prompts?projectId=proj_abc123&page=1&pageSize=20" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

### Response

```json
{
  "data": [
    {
      "id": "prm_abc123",
      "title": "Customer Support Bot",
      "icon": "🤖",
      "createdAt": "2024-01-15T10:00:00.000Z",
      "updatedAt": "2024-01-16T14:30:00.000Z"
    },
    {
      "id": "prm_def456",
      "title": "Summarizer",
      "icon": "📝",
      "createdAt": "2024-01-10T08:00:00.000Z",
      "updatedAt": "2024-01-10T08:00:00.000Z"
    }
  ],
  "pagination": {
    "page": 1,
    "pageSize": 20,
    "total": 2,
    "totalPages": 1
  }
}
```

### Status Codes

| Code | Meaning |
|---|---|
| 200 | Success |
| 401 | Invalid or missing API key |
| 403 | API key does not have access to this project |
| 422 | Missing required `projectId` parameter |

---

## POST /prompts

Create a new prompt, optionally with an initial draft.

### Request Body

| Field | Type | Required | Description |
|---|---|---|---|
| projectId | string | yes | Project to create the prompt in |
| title | string | yes | Display name for the prompt |
| icon | string | no | Emoji icon for the prompt |
| draft | object | no | Initial draft content (config, messages, tools, variables) |

### Draft Object Schema

```json
{
  "config": {
    "provider": "openai",
    "model": "gpt-4o",
    "settings": {
      "temperature": 0.7,
      "maxTokens": 1024,
      "topP": 1.0,
      "frequencyPenalty": 0,
      "presencePenalty": 0
    }
  },
  "messages": [
    {
      "role": "system",
      "content": [{ "modality": "text", "value": "You are a helpful assistant." }]
    }
  ],
  "tools": [],
  "variables": []
}
```

### Example Request

```bash
curl -X POST "https://api.adaline.ai/v2/prompts" \
  -H "Authorization: Bearer $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "projectId": "proj_abc123",
    "title": "Customer Support Bot",
    "icon": "🤖",
    "draft": {
      "config": {
        "provider": "openai",
        "model": "gpt-4o",
        "settings": {
          "temperature": 0.5,
          "maxTokens": 2048
        }
      },
      "messages": [
        {
          "role": "system",
          "content": [{ "modality": "text", "value": "You are a customer support agent for {{company}}." }]
        },
        {
          "role": "user",
          "content": [{ "modality": "text", "value": "{{user_message}}" }]
        }
      ],
      "tools": [
        {
          "name": "lookup_order",
          "description": "Look up an order by order ID",
          "parameters": {
            "type": "object",
            "properties": {
              "order_id": { "type": "string", "description": "The order ID to look up" }
            },
            "required": ["order_id"]
          }
        }
      ],
      "variables": [
        { "name": "company", "modality": "text" },
        { "name": "user_message", "modality": "text" }
      ]
    }
  }'
```

### Response

```json
{
  "id": "prm_xyz789",
  "title": "Customer Support Bot",
  "icon": "🤖",
  "projectId": "proj_abc123",
  "createdAt": "2024-01-15T10:00:00.000Z",
  "updatedAt": "2024-01-15T10:00:00.000Z",
  "draft": {
    "config": {
      "provider": "openai",
      "model": "gpt-4o",
      "settings": {
        "temperature": 0.5,
        "maxTokens": 2048,
        "topP": 1.0,
        "frequencyPenalty": 0,
        "presencePenalty": 0
      }
    },
    "messages": [
      {
        "role": "system",
        "content": [{ "modality": "text", "value": "You are a customer support agent for {{company}}." }]
      },
      {
        "role": "user",
        "content": [{ "modality": "text", "value": "{{user_message}}" }]
      }
    ],
    "tools": [
      {
        "name": "lookup_order",
        "description": "Look up an order by order ID",
        "parameters": {
          "type": "object",
          "properties": {
            "order_id": { "type": "string", "description": "The order ID to look up" }
          },
          "required": ["order_id"]
        }
      }
    ],
    "variables": [
      { "name": "company", "modality": "text" },
      { "name": "user_message", "modality": "text" }
    ]
  }
}
```

### Status Codes

| Code | Meaning |
|---|---|
| 201 | Prompt created |
| 401 | Invalid or missing API key |
| 403 | API key does not have access to this project |
| 422 | Validation error — check message content format and required fields |

---

## GET /prompts/{id}

Get a prompt by ID. Optionally expand additional data.

### Path Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| id | string | yes | Prompt ID |

### Query Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| expand | string | no | Pass `playground` to include playground run history |

### Example Request

```bash
# Basic
curl -X GET "https://api.adaline.ai/v2/prompts/prm_xyz789" \
  -H "Authorization: Bearer $ADALINE_API_KEY"

# With playground data
curl -X GET "https://api.adaline.ai/v2/prompts/prm_xyz789?expand=playground" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

### Response

```json
{
  "id": "prm_xyz789",
  "title": "Customer Support Bot",
  "icon": "🤖",
  "projectId": "proj_abc123",
  "createdAt": "2024-01-15T10:00:00.000Z",
  "updatedAt": "2024-01-16T14:30:00.000Z"
}
```

### Status Codes

| Code | Meaning |
|---|---|
| 200 | Success |
| 401 | Invalid or missing API key |
| 403 | API key does not have access to this prompt |
| 404 | Prompt not found |

---

## PATCH /prompts/{id}

Update a prompt's title, icon, or draft content. Only fields included in the request body are updated.

### Path Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| id | string | yes | Prompt ID |

### Request Body

All fields are optional. Include only the fields you want to update.

| Field | Type | Description |
|---|---|---|
| title | string | New display name |
| icon | string | New emoji icon |
| draft | object | Updated draft (config, messages, tools, variables) |

### Example Request

```bash
# Update title only
curl -X PATCH "https://api.adaline.ai/v2/prompts/prm_xyz789" \
  -H "Authorization: Bearer $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"title": "Support Agent v2"}'

# Update draft config and messages
curl -X PATCH "https://api.adaline.ai/v2/prompts/prm_xyz789" \
  -H "Authorization: Bearer $ADALINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "draft": {
      "config": {
        "provider": "anthropic",
        "model": "claude-3-5-sonnet-20241022",
        "settings": {
          "temperature": 0.3,
          "maxTokens": 4096
        }
      },
      "messages": [
        {
          "role": "system",
          "content": [{ "modality": "text", "value": "You are an expert support agent for {{company}}. Be concise." }]
        },
        {
          "role": "user",
          "content": [{ "modality": "text", "value": "{{user_message}}" }]
        }
      ],
      "variables": [
        { "name": "company", "modality": "text" },
        { "name": "user_message", "modality": "text" }
      ]
    }
  }'
```

### Response

Returns the updated prompt object with the same shape as GET /prompts/{id}.

### Status Codes

| Code | Meaning |
|---|---|
| 200 | Success |
| 401 | Invalid or missing API key |
| 403 | API key does not have access to this prompt |
| 404 | Prompt not found |
| 422 | Validation error — check message content format |

---

## DELETE /prompts/{id}

Delete a prompt permanently. This action cannot be undone.

### Path Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| id | string | yes | Prompt ID |

### Example Request

```bash
curl -X DELETE "https://api.adaline.ai/v2/prompts/prm_xyz789" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

### Response

Returns `204 No Content` with an empty body on success.

### Status Codes

| Code | Meaning |
|---|---|
| 204 | Prompt deleted |
| 401 | Invalid or missing API key |
| 403 | API key does not have access to this prompt |
| 404 | Prompt not found |

---

## GET /prompts/{id}/draft

Get the full draft for a prompt, including config, messages, tools, and variables.

### Path Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| id | string | yes | Prompt ID |

### Example Request

```bash
curl -X GET "https://api.adaline.ai/v2/prompts/prm_xyz789/draft" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

### Response

```json
{
  "config": {
    "provider": "openai",
    "model": "gpt-4o",
    "settings": {
      "temperature": 0.5,
      "maxTokens": 2048,
      "topP": 1.0,
      "frequencyPenalty": 0,
      "presencePenalty": 0
    }
  },
  "messages": [
    {
      "role": "system",
      "content": [{ "modality": "text", "value": "You are a customer support agent for {{company}}." }]
    },
    {
      "role": "user",
      "content": [{ "modality": "text", "value": "{{user_message}}" }]
    }
  ],
  "tools": [
    {
      "name": "lookup_order",
      "description": "Look up an order by order ID",
      "parameters": {
        "type": "object",
        "properties": {
          "order_id": { "type": "string", "description": "The order ID to look up" }
        },
        "required": ["order_id"]
      }
    }
  ],
  "variables": [
    { "name": "company", "modality": "text" },
    { "name": "user_message", "modality": "text" }
  ]
}
```

### Status Codes

| Code | Meaning |
|---|---|
| 200 | Success |
| 401 | Invalid or missing API key |
| 403 | API key does not have access to this prompt |
| 404 | Prompt not found |

---

## Config Settings Reference

The `config.settings` object accepts the following fields:

| Field | Type | Description | Example values |
|---|---|---|---|
| temperature | float | Sampling temperature controlling randomness | 0.0 to 2.0 |
| maxTokens | integer | Maximum tokens in the completion | 256, 1024, 4096 |
| topP | float | Nucleus sampling probability threshold | 0.0 to 1.0 |
| frequencyPenalty | float | Penalize tokens based on frequency in output | -2.0 to 2.0 |
| presencePenalty | float | Penalize tokens already present in output | -2.0 to 2.0 |
| stop | string[] | Stop sequences that end generation | ["\\n\\n", "END"] |

Not all providers support all settings. Unsupported settings are silently ignored.

## Supported Providers and Models

Pass these values in `config.provider` and `config.model`:

| Provider value | Example models |
|---|---|
| `openai` | `gpt-4o`, `gpt-4o-mini`, `gpt-4-turbo`, `o1`, `o3-mini` |
| `anthropic` | `claude-3-5-sonnet-20241022`, `claude-3-5-haiku-20241022`, `claude-3-opus-20240229` |
| `google` | `gemini-2.0-flash`, `gemini-1.5-pro`, `gemini-1.5-flash` |
| `groq` | `llama-3.3-70b-versatile`, `mixtral-8x7b-32768` |

## Error Response Format

All errors return a JSON body with this shape:

```json
{
  "error": {
    "code": "validation_error",
    "message": "messages[0].content must be an array",
    "details": [
      {
        "field": "messages[0].content",
        "issue": "Expected array, received string"
      }
    ]
  }
}
```
