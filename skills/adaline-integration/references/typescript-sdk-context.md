# Adaline TypeScript SDK Overview

Package: `@adaline/client`

Install: `npm install @adaline/client`

This is a high-level overview. For full usage examples and content type schemas, see the adaline-logs skill and adaline-deployments skill.

---

## Main Classes

### Adaline

The entry point. Instantiate once with your API key and reuse throughout your application.

```typescript
import { Adaline } from '@adaline/client';

const adaline = new Adaline({ apiKey: process.env.ADALINE_API_KEY });
```

Constructor options:

| Option | Type | Required | Description |
|--------|------|----------|-------------|
| apiKey | string | Yes | Your Adaline API key |
| baseUrl | string | No | Override the API base URL (default: https://api.adaline.ai/v2) |

### Monitor

Returned by `adaline.initMonitor()`. Handles trace and span creation, buffering, and flushing for a specific project.

```typescript
const monitor = adaline.initMonitor({ projectId: 'your-project-id' });
```

### Trace

Returned by `monitor.logTrace()`. Represents a single end-to-end request flow. Use `trace.logSpan()` to add spans to it.

### Span

Represents a single operation within a trace (one LLM call, one tool invocation, one retrieval step, etc.). Created via `trace.logSpan()` or `monitor.logSpan()`.

---

## Key Methods

### adaline.initMonitor(options)

Initialize a monitor for a project. Returns a `Monitor` instance.

```typescript
const monitor = adaline.initMonitor({ projectId: 'your-project-id' });
```

### monitor.logTrace(options)

Create a new trace. Returns a `Trace` instance. This method is **synchronous** — do not `await` it.

```typescript
const trace = monitor.logTrace({
  name: 'chat-request',
  status: 'unknown',          // TraceStatus: 'success' | 'failure' | 'aborted' | 'cancelled' | 'pending' | 'unknown'
  referenceId: 'optional-caller-id',   // for distributed tracing
  sessionId: 'optional-session-id',    // for grouping related traces
  tags: ['optional', 'tags'],
  attributes: { userId: 'u_123' },
});
```

### trace.logSpan(options)

Add a span to a trace. Returns a `Span` instance. This method is **synchronous** — do not `await` it. Call `span.end()` when the operation completes.

```typescript
import type { LogSpanContent } from '@adaline/api';

const span = trace.logSpan({
  name: 'gpt-4o-call',
  status: 'success',          // SpanStatus: 'success' | 'failure' | 'aborted' | 'cancelled' | 'unknown'
  content: {
    type: 'Model',
    input: JSON.stringify(openaiRequest),
    output: JSON.stringify(openaiResponse),
  } as LogSpanContent,
  referenceId: 'optional-span-id',
  parentReferenceId: 'optional-parent-span-id',
  tags: ['optional'],
  attributes: { modelName: 'gpt-4o' },
});
span.end(); // marks span ready for flush
```

### monitor.logSpan(options)

Add a span to a trace identified by `traceId` or `traceReferenceId`. Use this when adding spans from a different service or process than the one that created the trace. This method is **synchronous**.

```typescript
import type { LogSpanContent } from '@adaline/api';

const span = monitor.logSpan({
  traceReferenceId: requestId,   // or traceId: 'tr_abc123'
  name: 'retrieval-step',
  status: 'success',
  content: { type: 'Retrieval', input: '...', output: '...' } as LogSpanContent,
});
span.end();
```

### adaline.getLatestDeployment(options)

Fetch the latest deployed prompt for an environment at runtime. Returns the prompt messages, model config, and metadata.

```typescript
const deployment = await adaline.getLatestDeployment({
  promptId: process.env.ADALINE_PROMPT_ID,
  deploymentEnvironmentId: process.env.ADALINE_DEPLOYMENT_ENVIRONMENT_ID,
});
```

### adaline.getDeployment(options)

Fetch a specific deployment by its deployment ID.

```typescript
const deployment = await adaline.getDeployment({
  promptId: process.env.ADALINE_PROMPT_ID,
  deploymentId: 'dep_abc123',
});
```

See the adaline-deployments skill for the full response shape and how to apply variable substitution.

### monitor.flush()

Flush all buffered traces and spans to the Adaline API. Call this before process exit to avoid losing data.

```typescript
await monitor.flush();
```

In serverless environments (Lambda, Cloud Functions), call `flush()` before returning the response — do not let the function exit without flushing.

---

## Content Types

The `content.type` field on a span determines how Adaline parses and displays it. Supported values:

| Type | Use for |
|------|---------|
| Model | Standard LLM chat/completion calls |
| ModelStream | Streaming LLM calls |
| Tool | Tool/function calls made by the model |
| Retrieval | Vector search, document lookup |
| Embeddings | Embedding generation |
| Function | Custom application logic |
| Guardrail | Content moderation, safety checks |
| Other | Anything else |

Pass the raw provider request and response as JSON strings in `content.input` and `content.output`. Adaline parses these to extract token counts, model names, and prompt content.

---

## Span Nesting

Use `referenceId` and `parentReferenceId` to build span trees within a trace. All `logSpan` calls are synchronous:

```typescript
trace.logSpan({ name: 'agent-loop', referenceId: 'loop-1', status: 'unknown' }).end();
trace.logSpan({ name: 'tool-call', parentReferenceId: 'loop-1', status: 'success' }).end();
trace.logSpan({ name: 'llm-response', parentReferenceId: 'loop-1', status: 'success' }).end();
```

---

## Detailed Usage

- Logging traces and spans: see the **adaline-logs** skill
- Fetching deployed prompts: see the **adaline-deployments** skill
