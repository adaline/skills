# Adaline Deployments REST API Reference

Base URL: `https://api.adaline.ai`

All requests require:
```
Authorization: Bearer $ADALINE_API_KEY
```

---

## GET /v2/deployments

Fetch a deployment by ID or fetch the latest deployment for an environment.

### Query Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `promptId` | string | Yes | The ID of the prompt |
| `deploymentId` | string | Yes | A specific deployment ID, or `"latest"` / `"current"` to fetch the most recent one |
| `deploymentEnvironmentId` | string | When `deploymentId=latest` | The environment to fetch from (dev, staging, prod) |

### Fetch Latest Deployment for an Environment

```bash
curl -X GET \
  "https://api.adaline.ai/v2/deployments?promptId=pmt_abc123&deploymentId=latest&deploymentEnvironmentId=env_xyz789" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

### Fetch a Specific Deployment by ID

```bash
curl -X GET \
  "https://api.adaline.ai/v2/deployments?promptId=pmt_abc123&deploymentId=dep_def456" \
  -H "Authorization: Bearer $ADALINE_API_KEY"
```

### Response

```json
{
  "id": "dep_def456",
  "createdAt": "2024-11-15T10:30:00Z",
  "promptId": "pmt_abc123",
  "deploymentEnvironmentId": "env_xyz789",
  "prompt": {
    "config": {
      "provider": "openai",
      "model": "gpt-4o",
      "temperature": 0.7,
      "maxTokens": 1024,
      "topP": 1.0,
      "frequencyPenalty": 0.0,
      "presencePenalty": 0.0
    },
    "messages": [
      {
        "role": "system",
        "content": "You are a helpful assistant. The user's name is {{userName}}."
      },
      {
        "role": "user",
        "content": "{{userMessage}}"
      }
    ],
    "variables": [
      {
        "name": "userName",
        "type": "string",
        "description": "The name of the user"
      },
      {
        "name": "userMessage",
        "type": "string",
        "description": "The user's message"
      }
    ],
    "tools": [
      {
        "name": "search",
        "description": "Search the web for information",
        "parameters": {
          "type": "object",
          "properties": {
            "query": { "type": "string" }
          },
          "required": ["query"]
        }
      }
    ]
  }
}
```

### Response Fields

| Field | Type | Description |
|---|---|---|
| `id` | string | Unique deployment ID |
| `createdAt` | string | ISO 8601 timestamp of when this deployment was created |
| `promptId` | string | The prompt this deployment belongs to |
| `deploymentEnvironmentId` | string | The environment this deployment targets |
| `prompt.config.provider` | string | LLM provider (e.g. `"openai"`, `"anthropic"`, `"google"`) |
| `prompt.config.model` | string | Model name (e.g. `"gpt-4o"`, `"claude-3-5-sonnet-20241022"`) |
| `prompt.config.temperature` | number | Sampling temperature |
| `prompt.config.maxTokens` | number | Maximum tokens to generate |
| `prompt.messages` | array | Array of message objects with `role` and `content` |
| `prompt.variables` | array | Variable definitions used in message templates |
| `prompt.tools` | array | Tool/function definitions available to the model |

### Error Responses

| Status | Meaning |
|---|---|
| `400` | Missing required query parameters |
| `401` | Invalid or missing API key |
| `404` | Prompt or deployment not found |
| `429` | Rate limit exceeded |

---

## Webhook Payload

When a new deployment is created, Adaline sends a POST request to your registered webhook URL.

### Headers

```
Content-Type: application/json
X-Adaline-Signature: sha256=<hmac-hex-digest>
```

### Payload

```json
{
  "event": "create-deployment",
  "timestamp": "2024-11-15T10:30:00Z",
  "data": {
    "deploymentId": "dep_def456",
    "promptId": "pmt_abc123",
    "deploymentEnvironmentId": "env_xyz789"
  }
}
```

### HMAC-SHA256 Signature Verification

Adaline signs every webhook payload using HMAC-SHA256 with your webhook secret. Always verify this signature before processing the event.

```typescript
import crypto from 'crypto';
import { IncomingMessage, ServerResponse } from 'http';

function verifyWebhookSignature(
  rawBody: Buffer,
  signatureHeader: string,
  webhookSecret: string
): boolean {
  // signatureHeader format: "sha256=<hex>"
  const providedSignature = signatureHeader.replace('sha256=', '');

  const expectedSignature = crypto
    .createHmac('sha256', webhookSecret)
    .update(rawBody)          // use raw bytes, NOT parsed JSON
    .digest('hex');

  return crypto.timingSafeEqual(
    Buffer.from(providedSignature),
    Buffer.from(expectedSignature)
  );
}

// Express.js handler example
app.post('/webhooks/adaline', express.raw({ type: 'application/json' }), (req, res) => {
  const signature = req.headers['x-adaline-signature'] as string;
  if (!verifyWebhookSignature(req.body, signature, process.env.ADALINE_WEBHOOK_SECRET!)) {
    return res.status(401).json({ error: 'Invalid signature' });
  }

  const event = JSON.parse(req.body.toString());
  if (event.event === 'create-deployment') {
    // Invalidate your deployment cache for this prompt + environment
    invalidateCache(event.data.promptId, event.data.deploymentEnvironmentId);
  }

  res.status(200).json({ received: true });
});
```

Python equivalent:

```python
import hashlib
import hmac

def verify_webhook_signature(raw_body: bytes, signature_header: str, webhook_secret: str) -> bool:
    provided_signature = signature_header.replace("sha256=", "")
    expected_signature = hmac.new(
        webhook_secret.encode(),
        raw_body,           # use raw bytes, NOT decoded string
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(provided_signature, expected_signature)
```
