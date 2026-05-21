# Adaline Logs TypeScript SDK Reference

Install: `npm install @adaline/client @adaline/api`

## Setup

```typescript
import { Adaline } from '@adaline/client';
import type { LogSpanContent } from '@adaline/api';

const adaline = new Adaline(); // reads ADALINE_API_KEY
const monitor = adaline.initMonitor({ projectId: process.env.ADALINE_PROJECT_ID! });
```

## Trace and Span Lifecycle

`monitor.logTrace`, `trace.logSpan`, `span.logSpan`, `trace.end`, and `span.end` are synchronous local-buffer operations. `monitor.flush()` is async and sends ready entries to the API.

```typescript
const trace = monitor.logTrace({
  name: 'chat-request',
  status: 'unknown',
  sessionId: 'thread-123',
  referenceId: 'request-123',
  tags: ['production'],
  attributes: { userId: 'user_42' },
});

const span = trace.logSpan({
  name: 'llm-call',
  status: 'unknown',
  referenceId: 'span-123',
});

span.update({
  status: 'success',
  content: {
    type: 'Model',
    provider: 'openai',
    model: 'gpt-4o',
    input: JSON.stringify(openaiRequest),
    output: JSON.stringify(openaiResponse),
  } as LogSpanContent,
});
span.end();

trace.update({ status: 'success' });
trace.end();

await monitor.flush();
monitor.stop();
```

## Nested Spans

```typescript
const parent = trace.logSpan({ name: 'agent-loop', referenceId: 'loop-1' });
const child = parent.logSpan({ name: 'tool-call' });
child.end();
parent.end();
```

## Content Types

```typescript
const modelContent: LogSpanContent = {
  type: 'Model',
  provider: 'openai',
  model: 'gpt-4o',
  input: JSON.stringify(request),
  output: JSON.stringify(response),
};

const retrievalContent: LogSpanContent = {
  type: 'Retrieval',
  input: JSON.stringify({ query: 'refund policy' }),
  output: JSON.stringify({ documents: [] }),
};
```

Supported content `type` values: `Model`, `ModelStream`, `Tool`, `Retrieval`, `Embeddings`, `Function`, `Guardrail`, `Other`.

## Distributed Spans

For spans emitted by a different process, use raw REST `POST /logs/span` or the escape hatch `adaline.logsApi.createLogSpan(...)` with `traceReferenceId`.

## Flush

```typescript
await monitor.flush();
monitor.stop();
```

Always flush before serverless return or process shutdown.
