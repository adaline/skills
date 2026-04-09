# Adaline TypeScript SDK Reference

## Installation

```bash
npm install @adaline/client
```

## Setup

```typescript
import { Adaline } from '@adaline/client';

const adaline = new Adaline({
  apiKey: process.env.ADALINE_API_KEY, // required
});
```

## adaline.getLatestDeployment()

Fetches the latest deployment for an environment.

### Signature

```typescript
adaline.getLatestDeployment(options: GetLatestDeploymentOptions): Promise<Deployment>
```

### Parameters

```typescript
interface GetLatestDeploymentOptions {
  promptId: string;                  // required: the prompt to fetch
  deploymentEnvironmentId: string;   // required: which environment to fetch from
}
```

---

## adaline.getDeployment()

Fetches a specific deployment by its deployment ID.

### Signature

```typescript
adaline.getDeployment(options: GetDeploymentOptions): Promise<Deployment>
```

### Parameters

```typescript
interface GetDeploymentOptions {
  promptId: string;      // required: the prompt to fetch
  deploymentId: string;  // required: specific deployment ID to fetch
}
```

### Return Type

```typescript
interface Deployment {
  id: string;
  createdAt: string;
  promptId: string;
  deploymentEnvironmentId: string;
  prompt: {
    config: {
      provider: string;
      model: string;
      temperature?: number;
      maxTokens?: number;
      topP?: number;
      frequencyPenalty?: number;
      presencePenalty?: number;
    };
    messages: Array<{
      role: 'system' | 'user' | 'assistant';
      content: string;
    }>;
    variables: Array<{
      name: string;
      type: string;
      description?: string;
    }>;
    tools: Array<{
      name: string;
      description: string;
      parameters: Record<string, unknown>;
    }>;
  };
}
```

## Usage Examples

### Fetch and Cache at Startup

```typescript
import { Adaline } from '@adaline/client';

const adaline = new Adaline({ apiKey: process.env.ADALINE_API_KEY });

let cachedDeployment: Deployment | null = null;

async function getDeploymentConfig() {
  if (!cachedDeployment) {
    cachedDeployment = await adaline.getLatestDeployment({
      promptId: process.env.PROMPT_ID!,
      deploymentEnvironmentId: process.env.DEPLOYMENT_ENV_ID!,
    });
  }
  return cachedDeployment;
}
```

### Fetch Deployment and Use Config to Make an LLM Call

```typescript
import { Adaline } from '@adaline/client';
import OpenAI from 'openai';

const adaline = new Adaline({ apiKey: process.env.ADALINE_API_KEY });
const openai = new OpenAI({ apiKey: process.env.OPENAI_API_KEY });

async function runWithDeployedPrompt(variables: Record<string, string>) {
  // 1. Fetch the latest deployed prompt config for an environment
  const deployment = await adaline.getLatestDeployment({
    promptId: process.env.PROMPT_ID!,
    deploymentEnvironmentId: process.env.DEPLOYMENT_ENV_ID!,
  });

  const { config, messages } = deployment.prompt;

  // 2. Substitute variables into message templates
  const resolvedMessages = messages.map((msg) => ({
    role: msg.role,
    content: msg.content.replace(
      /\{\{(\w+)\}\}/g,
      (_, key) => variables[key] ?? `{{${key}}}`
    ),
  }));

  // 3. Call the LLM using the deployment's model config
  const response = await openai.chat.completions.create({
    model: config.model,
    messages: resolvedMessages,
    temperature: config.temperature,
    max_tokens: config.maxTokens,
    tools: deployment.prompt.tools.length > 0
      ? deployment.prompt.tools.map((t) => ({
          type: 'function' as const,
          function: {
            name: t.name,
            description: t.description,
            parameters: t.parameters,
          },
        }))
      : undefined,
  });

  return response.choices[0].message;
}

// Usage
const result = await runWithDeployedPrompt({
  userName: 'Alice',
  userMessage: 'What is the weather today?',
});
console.log(result.content);
```

### Invalidate Cache on Webhook

```typescript
import crypto from 'crypto';
import express from 'express';

const app = express();

// Expose a mutable reference so the webhook handler can replace it
let deploymentCache: Deployment | null = null;

app.post('/webhooks/adaline', express.raw({ type: 'application/json' }), async (req, res) => {
  const signature = req.headers['x-adaline-signature'] as string;
  const expected = crypto
    .createHmac('sha256', process.env.ADALINE_WEBHOOK_SECRET!)
    .update(req.body)
    .digest('hex');

  if (!crypto.timingSafeEqual(Buffer.from(signature.replace('sha256=', '')), Buffer.from(expected))) {
    return res.status(401).json({ error: 'Invalid signature' });
  }

  const event = JSON.parse(req.body.toString());
  if (event.event === 'create-deployment') {
    deploymentCache = null; // force re-fetch on next request
  }

  res.status(200).json({ received: true });
});
```

### Fetch a Specific Deployment by ID

```typescript
const deployment = await adaline.getDeployment({
  promptId: 'pmt_abc123',
  deploymentId: 'dep_def456', // pin to a specific version by ID
});
```
