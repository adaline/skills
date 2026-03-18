# Advanced AI Observability Patterns

## Table of Contents
1. [OpenTelemetry Integration](#opentelemetry-integration)
2. [Distributed Tracing for Agents](#distributed-tracing-for-agents)
3. [Cost Attribution](#cost-attribution)
4. [Dashboard Specifications](#dashboard-specifications)
5. [Sampling Strategies](#sampling-strategies)

---

## OpenTelemetry Integration

### Semantic Conventions for LLM Spans

```python
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider

tracer = trace.get_tracer("llm-app")

def traced_llm_call(model, messages, **kwargs):
    with tracer.start_as_current_span("llm.call") as span:
        span.set_attribute("llm.model", model)
        span.set_attribute("llm.request.type", "chat")
        span.set_attribute("llm.request.max_tokens", kwargs.get("max_tokens", 0))
        span.set_attribute("llm.request.temperature", kwargs.get("temperature", 1.0))

        start = time.time()
        response = client.chat.completions.create(model=model, messages=messages, **kwargs)
        latency_ms = (time.time() - start) * 1000

        span.set_attribute("llm.response.model", response.model)
        span.set_attribute("llm.usage.prompt_tokens", response.usage.prompt_tokens)
        span.set_attribute("llm.usage.completion_tokens", response.usage.completion_tokens)
        span.set_attribute("llm.latency_ms", latency_ms)
        span.set_attribute("llm.response.finish_reason", response.choices[0].finish_reason)

        return response
```

### Recommended Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `llm.model` | string | Model identifier |
| `llm.usage.prompt_tokens` | int | Input token count |
| `llm.usage.completion_tokens` | int | Output token count |
| `llm.latency_ms` | float | Wall-clock time for the call |
| `llm.cost_usd` | float | Computed cost |
| `llm.request.temperature` | float | Sampling temperature |
| `llm.response.finish_reason` | string | stop, length, tool_calls |
| `llm.prompt_hash` | string | SHA-256 of the prompt |

---

## Distributed Tracing for Agents

### Agent Loop Trace Structure

```
Trace: user_request_abc123
├─ Span: agent.plan (latency: 50ms)
├─ Span: agent.step_1
│  ├─ Span: tool.search (latency: 200ms)
│  └─ Span: llm.call (latency: 1500ms, tokens: 300+80)
├─ Span: agent.step_2
│  ├─ Span: tool.calculator (latency: 5ms)
│  └─ Span: llm.call (latency: 800ms, tokens: 200+50)
└─ Span: agent.synthesize (latency: 1200ms, tokens: 500+150)
```

### Key Metrics per Agent Run
- Total spans count
- Total LLM calls count
- Total tool calls count
- Total latency and per-step breakdown
- Total tokens and cost
- Number of retries/loops

---

## Cost Attribution

### Per-Model Pricing Table (Keep Updated)

```python
MODEL_PRICING = {
    "gpt-4o": {"input": 2.50, "output": 10.00},
    "gpt-4o-mini": {"input": 0.15, "output": 0.60},
    "gpt-4-turbo": {"input": 10.00, "output": 30.00},
    "claude-3-5-sonnet": {"input": 3.00, "output": 15.00},
    "claude-3-haiku": {"input": 0.25, "output": 1.25},
}

def compute_cost(model, prompt_tokens, completion_tokens):
    prices = MODEL_PRICING.get(model, {"input": 0, "output": 0})
    return (prompt_tokens * prices["input"] + completion_tokens * prices["output"]) / 1_000_000
```

### Cost Attribution Dimensions
- Per user
- Per feature/endpoint
- Per prompt template version
- Per model

---

## Dashboard Specifications

### Essential Panels

1. **Latency**: p50, p95, p99 over time (line chart)
2. **Token Usage**: prompt vs completion tokens over time (stacked bar)
3. **Cost**: hourly/daily cost by model (stacked area)
4. **Error Rate**: errors/total by error type (line chart)
5. **Throughput**: requests per second (line chart)

### Recommended Filters
- Model
- Prompt template version
- User segment
- Time range

---

## Sampling Strategies

### When to Sample
- High-volume production (>1000 req/s): sample 10% of traces.
- Error cases: always capture 100%.
- Slow requests (>p95): always capture 100%.
- Debug mode: capture 100% temporarily.

### Head vs Tail Sampling
- **Head sampling**: Decide at trace start (simpler, but misses interesting traces).
- **Tail sampling**: Decide after trace completes (captures errors/slow traces, but requires buffering).

Recommendation: Use tail sampling in production — capture all errors and slow traces, sample 10% of normal traces.
