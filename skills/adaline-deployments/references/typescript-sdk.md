# Adaline Deployments TypeScript SDK Reference

Package: `@adaline/client`

Install: `npm install @adaline/client @adaline/api`

## Setup

```typescript
import { Adaline } from '@adaline/client';
import type { Deployment, MessageContent } from '@adaline/api';

const adaline = new Adaline(); // reads ADALINE_API_KEY and ADALINE_BASE_URL
```

Constructor option for custom hosts is `baseURL`.

## Methods

```typescript
await adaline.getLatestDeployment({
  promptId: 'prompt_abc123',
  deploymentEnvironmentId: 'environment_abc123',
}): Promise<Deployment>

await adaline.getDeployment({
  promptId: 'prompt_abc123',
  deploymentId: 'deploy_xyz789',
}): Promise<Deployment>
```

`getLatestDeployment` calls the same REST endpoint as `GET /deployments?promptId=...&deploymentId=latest&deploymentEnvironmentId=...`.

## Deployment Shape

```typescript
interface Deployment {
  id: string;
  createdAt: number;
  updatedAt: number;
  projectId: string;
  promptId: string;
  deploymentEnvironmentId: string;
  prompt: {
    config: {
      providerName?: string;
      providerId?: string;
      model?: string;
      settings?: Record<string, unknown>;
    };
    messages: Array<{ role: string; content: MessageContent[] }>;
    tools: Array<unknown>;
    variables: Array<{ name?: string; modality: string }>;
  };
}
```

## Complete Inference Example

```typescript
import OpenAI from 'openai';
import { Adaline } from '@adaline/client';
import type { MessageContent } from '@adaline/api';

const adaline = new Adaline();
const openai = new OpenAI();

function substituteText(content: MessageContent, variables: Record<string, string>): MessageContent {
  if (content.modality !== 'text') return content;
  return {
    ...content,
    value: content.value.replace(/\{\{(\w+)\}\}/g, (_, key) => variables[key] ?? `{{${key}}}`),
  };
}

function toOpenAIMessage(message: { role: string; content: MessageContent[] }, variables: Record<string, string>) {
  const text = message.content
    .map((content) => substituteText(content, variables))
    .filter((content) => content.modality === 'text')
    .map((content) => content.value)
    .join('\n');

  return {
    role: message.role as 'system' | 'user' | 'assistant',
    content: text,
  };
}

export async function runWithDeployedPrompt(variables: Record<string, string>) {
  const deployment = await adaline.getLatestDeployment({
    promptId: process.env.ADALINE_PROMPT_ID!,
    deploymentEnvironmentId: process.env.ADALINE_DEPLOYMENT_ENVIRONMENT_ID!,
  });

  const messages = deployment.prompt.messages.map((message) => toOpenAIMessage(message, variables));

  const response = await openai.chat.completions.create({
    model: deployment.prompt.config.model ?? 'gpt-4o',
    messages,
    ...deployment.prompt.config.settings,
  });

  return response.choices[0]?.message?.content ?? '';
}
```

## Caching Pattern

```typescript
let cached: Deployment | undefined;
let fetchedAt = 0;

export async function getDeployment(ttlMs = 60_000) {
  if (!cached || Date.now() - fetchedAt > ttlMs) {
    cached = await adaline.getLatestDeployment({
      promptId: process.env.ADALINE_PROMPT_ID!,
      deploymentEnvironmentId: process.env.ADALINE_DEPLOYMENT_ENVIRONMENT_ID!,
    });
    fetchedAt = Date.now();
  }
  return cached;
}
```
