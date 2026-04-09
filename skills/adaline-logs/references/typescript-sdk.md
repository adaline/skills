# Adaline Logs TypeScript SDK Reference

## Install

```bash
npm install @adaline/client
# or
pnpm add @adaline/client
# or
yarn add @adaline/client
```

## Setup

```typescript
import { Adaline } from '@adaline/client';

const adaline = new Adaline({ apiKey: process.env.ADALINE_API_KEY });
```

`Adaline` constructor options:

| Option | Type | Required | Description |
|---|---|---|---|
| apiKey | string | yes | Your Adaline API key |
| baseUrl | string | no | Override API base URL (default: https://api.adaline.ai/v2) |

---

## Monitor

### adaline.initMonitor(options)

Returns a `Monitor` instance scoped to a project.

```typescript
const monitor = adaline.initMonitor({ projectId: 'your-project-id' });
```

Options:

| Option | Type | Required | Description |
|---|---|---|---|
| projectId | string | yes | Target project ID from the Adaline dashboard |

---

## Trace

### monitor.logTrace(options)

Creates a trace and returns a `Trace` instance for adding spans. This method is **synchronous** — do not `await` it.

```typescript
const trace = monitor.logTrace({
  name: 'chat-request',
  status: 'unknown',
  referenceId: 'req_uuid_abc',
  sessionId: 'conv_xyz',
  tags: ['production', 'gpt-4o'],
  attributes: { userId: 'user_123', region: 'us-east-1' },
});
```

Options:

| Option | Type | Required | Description |
|---|---|---|---|
| name | string | yes | Human-readable trace name |
| status | 'success' \| 'failure' \| 'aborted' \| 'cancelled' \| 'pending' \| 'unknown' | no | Outcome of the trace |
| referenceId | string | no | Caller-supplied ID for distributed tracing |
| sessionId | string | no | Group related traces (e.g., conversation turns) |
| tags | string[] | no | Filterable string labels |
| attributes | Record\<string, string \| number \| boolean\> | no | Key-value metadata |

Returns: `Trace` (synchronous — not a Promise)

---

## Span

### trace.logSpan(options)

Adds a span to the trace. This method is **synchronous** — do not `await` it. Call `span.end()` when the operation is complete.

```typescript
import type { LogSpanContent } from '@adaline/api';

const span = trace.logSpan({
  name: 'gpt-4o-call',
  status: 'success',
  content: {
    type: 'Model',
    input: JSON.stringify(openaiRequest),
    output: JSON.stringify(openaiResponse),
  } as LogSpanContent,
  promptId: 'prompt_v3_abc',
  referenceId: 'span_llm_1',
  parentReferenceId: 'span_agent_loop',
  tags: ['llm', 'gpt-4o'],
  attributes: { model: 'gpt-4o', promptTokens: 150, completionTokens: 42 },
});
span.end(); // marks span ready for flush
```

Options:

| Option | Type | Required | Description |
|---|---|---|---|
| name | string | yes | Human-readable span name |
| status | 'success' \| 'failure' \| 'aborted' \| 'cancelled' \| 'unknown' | no | Outcome of this operation |
| content | LogSpanContent | no | Structured payload (see Content Types below) |
| promptId | string | no | Link to a saved prompt version in Adaline |
| referenceId | string | no | Caller-supplied span ID (use with parentReferenceId for nesting) |
| parentReferenceId | string | no | referenceId of the parent span |
| tags | string[] | no | Filterable string labels |
| attributes | Record\<string, string \| number \| boolean\> | no | Key-value metadata |

Returns: `Span` (synchronous — not a Promise)

---

## Content Types

The `content` field accepts a `LogSpanContent` object with a `type` discriminator. All `input` and `output` values are **JSON strings**. Import the type from `@adaline/api` and use `as LogSpanContent` for type safety.

```typescript
import type { LogSpanContent } from '@adaline/api';

// Model — LLM chat/completion call
content: {
  type: 'Model',
  input: JSON.stringify(providerRequest),
  output: JSON.stringify(providerResponse),
  error: 'optional error message',
} as LogSpanContent

// ModelStream — streaming LLM call
content: {
  type: 'ModelStream',
  input: JSON.stringify(providerRequest),
  output: JSON.stringify(accumulatedResponse),
}

// Tool — tool/function call made by the model
content: {
  type: 'Tool',
  input: JSON.stringify({ name: 'get_weather', arguments: { city: 'Paris' } }),
  output: JSON.stringify({ temperature: 18, condition: 'cloudy' }),
}

// Retrieval — vector search or document lookup
content: {
  type: 'Retrieval',
  input: JSON.stringify({ query: 'Paris capital', topK: 5 }),
  output: JSON.stringify(retrievalResults),
}

// Embeddings — embedding generation
content: {
  type: 'Embeddings',
  input: JSON.stringify(embeddingRequest),
  output: JSON.stringify(embeddingResponse),
}

// Function — custom application logic
content: {
  type: 'Function',
  input: JSON.stringify(functionInput),
  output: JSON.stringify(functionOutput),
}

// Guardrail — content moderation or safety check
content: {
  type: 'Guardrail',
  input: JSON.stringify({ text: userInput }),
  output: JSON.stringify({ passed: true, flags: [] }),
}

// Other — anything else
content: {
  type: 'Other',
  input: JSON.stringify(anything),
  output: JSON.stringify(anything),
}
```

---

## Flush

### monitor.flush()

Flushes any buffered spans to the Adaline API. Always call before process exit.

```typescript
await monitor.flush();
```

---

## Full Example: Wrapping an OpenAI Call

```typescript
import OpenAI from 'openai';
import { Adaline } from '@adaline/client';
import type { LogSpanContent } from '@adaline/api';

const openai = new OpenAI({ apiKey: process.env.OPENAI_API_KEY });
const adaline = new Adaline({ apiKey: process.env.ADALINE_API_KEY });
const monitor = adaline.initMonitor({ projectId: process.env.ADALINE_PROJECT_ID! });

async function chatWithObservability(
  userMessage: string,
  sessionId: string,
): Promise<string> {
  // Build the OpenAI request
  const openaiRequest = {
    model: 'gpt-4o',
    messages: [
      { role: 'system', content: 'You are a helpful assistant.' },
      { role: 'user', content: userMessage },
    ],
    temperature: 0.7,
  };

  // logTrace is synchronous — no await
  const trace = monitor.logTrace({
    name: 'chat-request',
    status: 'unknown',
    sessionId,
    tags: ['chat', 'gpt-4o'],
    attributes: { userId: sessionId },
  });

  let openaiResponse: OpenAI.Chat.ChatCompletion;
  let spanStatus: 'success' | 'failure' = 'success';
  let errorMessage: string | undefined;

  try {
    openaiResponse = await openai.chat.completions.create(openaiRequest);
  } catch (err) {
    spanStatus = 'failure';
    errorMessage = err instanceof Error ? err.message : String(err);
    throw err;
  } finally {
    // logSpan is synchronous — no await
    const span = trace.logSpan({
      name: 'gpt-4o-completion',
      status: spanStatus,
      content: {
        type: 'Model',
        input: JSON.stringify(openaiRequest),
        output: openaiResponse! ? JSON.stringify(openaiResponse) : undefined,
        error: errorMessage,
      } as LogSpanContent,
      attributes: {
        model: 'gpt-4o',
        promptTokens: openaiResponse!?.usage?.prompt_tokens ?? 0,
        completionTokens: openaiResponse!?.usage?.completion_tokens ?? 0,
      },
    });
    span.end();

    trace.update({ status: spanStatus });
    trace.end();

    await monitor.flush(); // flush IS async
  }

  return openaiResponse!.choices[0].message.content ?? '';
}

// Usage
const reply = await chatWithObservability('What is the capital of France?', 'conv_001');
console.log(reply);
```

---

## Full Example: RAG Pipeline with Nested Spans

```typescript
import { Adaline } from '@adaline/client';
import type { LogSpanContent } from '@adaline/api';

const adaline = new Adaline({ apiKey: process.env.ADALINE_API_KEY });
const monitor = adaline.initMonitor({ projectId: process.env.ADALINE_PROJECT_ID! });

async function ragQuery(query: string): Promise<string> {
  // logTrace is synchronous — no await
  const trace = monitor.logTrace({
    name: 'rag-query',
    status: 'unknown',
    referenceId: `rag-${Date.now()}`,
  });

  try {
    // Embedding span — logSpan is synchronous — no await
    const embedding = await generateEmbedding(query);
    const embedSpan = trace.logSpan({
      name: 'embed-query',
      status: 'success',
      content: {
        type: 'Embeddings',
        input: JSON.stringify({ model: 'text-embedding-3-small', input: query }),
        output: JSON.stringify({ dimensions: embedding.length }),
      } as LogSpanContent,
    });
    embedSpan.end();

    // Retrieval span
    const docs = await vectorSearch(embedding, 5);
    const retrievalSpan = trace.logSpan({
      name: 'vector-search',
      status: 'success',
      content: {
        type: 'Retrieval',
        input: JSON.stringify({ topK: 5 }),
        output: JSON.stringify(docs),
      } as LogSpanContent,
    });
    retrievalSpan.end();

    // LLM generation span
    const answer = await generateAnswer(query, docs);
    const llmSpan = trace.logSpan({
      name: 'generate-answer',
      status: 'success',
      content: {
        type: 'Model',
        input: JSON.stringify({ model: 'gpt-4o', messages: buildMessages(query, docs) }),
        output: JSON.stringify(answer),
      } as LogSpanContent,
    });
    llmSpan.end();

    trace.update({ status: 'success' });
    trace.end();

    return answer.choices[0].message.content ?? '';
  } catch (err) {
    trace.update({ status: 'failure' });
    trace.end();
    throw err;
  } finally {
    await monitor.flush(); // flush IS async
  }
}
```

---

## TypeScript Types

```typescript
import type { LogSpanContent } from '@adaline/api';

// Trace status includes "pending"; span status does not
type TraceStatus = 'success' | 'failure' | 'aborted' | 'cancelled' | 'pending' | 'unknown';
type SpanStatus  = 'success' | 'failure' | 'aborted' | 'cancelled' | 'unknown';

type ContentType =
  | 'Model'
  | 'ModelStream'
  | 'Tool'
  | 'Retrieval'
  | 'Embeddings'
  | 'Function'
  | 'Guardrail'
  | 'Other';

// Use LogSpanContent from @adaline/api for the content field
// interface LogSpanContent {
//   type: ContentType;
//   input?: string;    // JSON-stringified input
//   output?: string;   // JSON-stringified output
//   error?: string;    // Error message on failure
// }

interface LogTraceOptions {
  name: string;
  status?: TraceStatus;
  referenceId?: string;
  sessionId?: string;
  tags?: string[];
  attributes?: Record<string, string | number | boolean>;
}

interface LogSpanOptions {
  name: string;
  status?: SpanStatus;
  content?: LogSpanContent;
  promptId?: string;
  referenceId?: string;
  parentReferenceId?: string;
  tags?: string[];
  attributes?: Record<string, string | number | boolean>;
}

// monitor.logTrace() — SYNCHRONOUS, returns Trace
// trace.logSpan()   — SYNCHRONOUS, returns Span
// span.logSpan()    — SYNCHRONOUS, returns Span (for nesting)
// trace.update()    — SYNCHRONOUS, returns Trace (this)
// trace.end()       — SYNCHRONOUS, marks trace + child spans ready for flush
// span.end()        — SYNCHRONOUS, marks span ready for flush
// monitor.flush()   — ASYNC (await it), sends buffered data to API
// monitor.stop()    — SYNCHRONOUS, stops auto-flush timer
```
