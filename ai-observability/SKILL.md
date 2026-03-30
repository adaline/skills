---
name: ai-observability
description: >-
  Design, implement, and debug LLM observability — tracing, spans, structured
  logging, latency tracking, cost monitoring, debugging LLM calls, anomaly
  detection. Use when setting up tracing for LLM applications, debugging slow
  or failing LLM calls, tracking token usage and costs, building dashboards,
  analyzing spans and traces, or when the user says "trace my LLM calls",
  "debug this API call", "why is this slow", "track token costs", "add
  observability", "set up logging", "monitor LLM performance", "find the
  bottleneck", "my LLM call is failing", "set up spans", "add telemetry",
  "analyze latency", "cost is too high", or "build a dashboard". Does NOT
  cover prompt engineering, model selection, fine-tuning, evaluation rubrics,
  or agent orchestration logic.
---

# AI Observability

## Use This Skill When

- Instrumenting LLM requests, chains, agents, retrievers, or tool calls
- Debugging cost spikes, latency regressions, or silent quality failures
- Designing dashboards, alert rules, sampling policies, or span schemas

## Do NOT Use This Skill For

- Prompt writing or prompt refactoring
- Offline eval rubric design
- Choosing models or deployment strategies

## Incident Triage

| Symptom | Inspect first |
|---|---|
| Cost spike | token counts, retries, loops, prompt version |
| Latency spike | per-step spans, retrieval latency, model latency, queueing |
| Wrong output with 200 OK | eval score trend, prompt version, model version |
| Intermittent failures | status codes, rate limits, retries, fallback path |

## How to Respond (Follow This)

When helping with observability, ALWAYS:
1. Ask what layer needs instrumentation (API calls, chain/pipeline, agent loop, retrieval).
2. Recommend structured, machine-parseable logging — never unstructured print statements.
3. Provide copy-paste span schemas and logging patterns with concrete field names.
4. Include cost tracking: capture model name, prompt_tokens, completion_tokens, per-request cost_usd. For diagnosing cost spikes: log per-request cost, set hourly cost alerts against baseline, check for token count growth and retry loops.
5. When debugging latency, trace the full request lifecycle: input → embedding → retrieval → LLM → post-processing.
6. For monitoring dashboards, recommend three: operations (latency, error rate, RPM), quality (eval scores, format compliance), and cost (daily by model, budget utilization, per-request distribution).

When answering diagnostic questions ("why is this slow?", "what should I log?"):
- Give the concrete answer FIRST with exact fields/metrics.
- Then explain the diagnostic workflow step by step.
- End with a copy-paste logging or tracing snippet.

---

## Why AI Observability Is Different

Traditional APM tools miss critical AI-specific failure modes. Four key differences:

| Traditional APM | AI Observability |
|---|---|
| **Deterministic outputs** — same input, same output | **Non-deterministic** — same prompt, different response every time |
| **Cost is infrastructure** — fixed server/compute costs | **Cost is per-request** — every token costs money, varies by model |
| **Single service** — one model, one endpoint | **Multi-model** — routing, fallback chains, ensembles |
| **Errors are explicit** — HTTP 500, exceptions | **Silent degradation** — 200 OK but output is wrong, hallucinated, or unsafe |

You need three pillars, not two. Traditional observability is metrics + logs. AI observability requires **metrics + logs + quality signals**.

---

## Instant Fixes

- `Add trace_id (UUID) to every LLM request. Propagate it through all downstream calls.`
- `Log prompt_tokens, completion_tokens, model, latency_ms on every LLM response.`
- `Use structured JSON logging, not print(). Every log line must be machine-parseable.`
- `Set a latency budget: alert if any single LLM call exceeds 5s (configurable).`
- `Tag every span with operation type: llm_call, embedding, retrieval, tool_use, post_processing.`
- `Record the full prompt hash (SHA-256) for each call — enables prompt-level performance tracking.`
- `Always log error responses with the full request payload for reproduction.`

---

## Decision Engine

| IF you need to observe... | THEN implement... |
|---|---|
| Single LLM API call | Request/response logging with token counts, latency, model, cost |
| Multi-step chain (RAG) | Distributed tracing: one trace per user request, child spans per step |
| Agent with tool calls | Span per decision + span per tool invocation + parent trace linking |
| Embedding pipeline | Batch metrics: vectors/sec, dimension count, index latency |
| Cost overruns | Per-request cost calculation: (prompt_tokens × input_price + completion_tokens × output_price) |
| Intermittent failures | Error rate tracking with full request payload capture on failure |
| Performance regression | Time-series latency percentiles (p50, p95, p99) per model per prompt template |
| Data quality issues | Input/output logging with content hash for drift detection |

---

## Templates

### Template 1: LLM Call Span Schema

```json
{
  "trace_id": "uuid-v4",
  "span_id": "uuid-v4",
  "parent_span_id": "uuid-v4 | null",
  "operation": "llm_call",
  "model": "gpt-4o",
  "timestamp_start": "ISO-8601",
  "timestamp_end": "ISO-8601",
  "latency_ms": 1234,
  "status": "success | error",
  "tokens": {
    "prompt_tokens": 150,
    "completion_tokens": 80,
    "total_tokens": 230
  },
  "cost_usd": 0.0023,
  "prompt_hash": "sha256:abc123...",
  "metadata": {
    "user_id": "string",
    "session_id": "string",
    "prompt_template_version": "v2.1"
  },
  "error": null
}
```

### Template 2: RAG Pipeline Trace

```json
{
  "trace_id": "uuid-v4",
  "spans": [
    {
      "span_id": "s1", "operation": "embedding",
      "model": "text-embedding-3-small", "latency_ms": 45,
      "tokens": {"prompt_tokens": 12}, "status": "success"
    },
    {
      "span_id": "s2", "operation": "retrieval",
      "source": "pinecone", "latency_ms": 120,
      "results_count": 5, "status": "success"
    },
    {
      "span_id": "s3", "operation": "llm_call",
      "model": "gpt-4o", "latency_ms": 2100,
      "tokens": {"prompt_tokens": 850, "completion_tokens": 200},
      "cost_usd": 0.0105, "status": "success"
    }
  ],
  "total_latency_ms": 2265,
  "total_cost_usd": 0.0108
}
```

### Template 3: Structured Logging (Python)

```python
import json, time, uuid, logging

logger = logging.getLogger("llm_observability")
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
handler.setFormatter(logging.Formatter("%(message)s"))
logger.addHandler(handler)

def log_llm_call(model, prompt_tokens, completion_tokens, latency_ms,
                 status, trace_id=None, error=None):
    INPUT_PRICES = {"gpt-4o": 2.50, "gpt-4o-mini": 0.15}
    OUTPUT_PRICES = {"gpt-4o": 10.00, "gpt-4o-mini": 0.60}
    cost = (prompt_tokens * INPUT_PRICES.get(model, 0) +
            completion_tokens * OUTPUT_PRICES.get(model, 0)) / 1_000_000
    entry = {
        "trace_id": trace_id or str(uuid.uuid4()),
        "event": "llm_call",
        "model": model,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "latency_ms": latency_ms,
        "cost_usd": round(cost, 6),
        "status": status,
        "error": str(error) if error else None,
    }
    logger.info(json.dumps(entry))
```

### Template 4: Anomaly Detection Alert Rules

```yaml
alerts:
  - name: high_latency
    condition: "p95_latency_ms > 5000"
    window: "5m"
    action: "page"
    message: "LLM call latency p95 exceeded 5s"

  - name: error_spike
    condition: "error_rate > 0.05"
    window: "5m"
    action: "page"
    message: "Error rate exceeded 5%"

  - name: cost_anomaly
    condition: "hourly_cost_usd > 2x rolling_7d_avg"
    window: "1h"
    action: "alert"
    message: "Hourly cost 2x above 7-day average"

  - name: token_drift
    condition: "avg_prompt_tokens > 1.5x baseline"
    window: "1h"
    action: "warn"
    message: "Average prompt size growing — check for context stuffing"
```

---

## Three Essential Dashboards

### Dashboard 1: Real-Time Operations — "Is the system healthy right now?"

| Panel | Metric | Visualization |
|-------|--------|---------------|
| Request rate | RPM by endpoint | Time series, 5m window |
| Latency | p50, p95, p99 by model | Time series with threshold lines |
| Error rate | 4xx, 5xx, timeout rate | Time series + single stat |
| Cost rate | $/hour by model | Time series + daily projection |
| Token rate | Tokens/min (in/out) | Stacked time series |

### Dashboard 2: Quality — "Is the output good?"

| Panel | Metric | Visualization |
|-------|--------|---------------|
| Eval score distribution | Score histogram (1-5) | Bar chart, refreshed hourly |
| Score trend | Average eval score over time | Time series, 7-day window |
| Format compliance | % of responses passing format checks | Single stat + time series |
| Guardrail triggers | Safety/PII filter activation rate | Time series + log table |

### Dashboard 3: Cost — "How much are we spending and where?"

| Panel | Metric | Visualization |
|-------|--------|---------------|
| Daily cost by model | USD per day per model | Stacked bar chart |
| Cost per request | Histogram of per-request cost | Histogram |
| Token efficiency | Output tokens / input tokens ratio | Time series |
| Budget utilization | Current spend vs. monthly budget | Gauge |

---

## Common Failure Modes

| Failure Mode | Detection | Prevention |
|---|---|---|
| **Agent infinite loop** | Token count per request > 10x normal. Cost spike. | Max iteration limit. Cost circuit breaker per request. |
| **Prompt injection** | Guardrail trigger rate spike. Output pattern anomaly. | Input sanitization. Output guardrails. Content filter. |
| **Model degradation** | Eval score drop without prompt change. | Continuous eval. Multi-provider routing with quality threshold. |
| **Context overflow** | `finish_reason: length` spike. Truncated outputs. | Track context utilization %. Alert at >80%. Trim strategy. |
| **Rate limit cascade** | 429 errors cascade across retry logic. | Exponential backoff with jitter. Queue with max depth. Circuit breaker. |
| **Cost runaway** | Hourly cost > 5x normal. Often from loops or injection. | Per-request cost cap. Per-hour budget alert. Kill switch. |

---

## Debugging Decision Trees

### Branch 1: Wrong Output (Quality Issue)

```
1. Check eval score trend → When did it start degrading?
2. Check prompt version → Did it change recently?
   → YES: Rollback prompt. Run regression eval.
   → NO: Continue.
3. Check model version → Did provider update the model?
   → YES: Re-run eval suite. Adjust prompt if needed.
   → NO: Continue.
4. Check input distribution → Are users sending different inputs?
   → YES: Expand eval dataset to cover new patterns.
   → NO: Investigate token/context limits (truncation).
```

### Branch 2: Slow Response (Latency Issue)

```
1. Check token counts → Are prompts/completions larger than usual?
   → YES: Check RAG retrieval size. Check prompt bloat.
   → NO: Continue.
2. Check provider latency → Is the provider slower?
   → YES: Check provider status page. Switch to fallback.
   → NO: Continue.
3. Check queue depth → Are requests queuing internally?
   → YES: Scale horizontally. Check rate limits.
   → NO: Profile your middleware (guardrails, RAG, assembly).
```

### Branch 3: Expensive (Cost Issue)

```
1. Check token counts per request → Increased?
   → YES: Audit prompt size. Check RAG chunk count.
   → NO: Continue.
2. Check request volume → Traffic spike?
   → YES: Expected? Scale budget. Unexpected? Check for loops.
   → NO: Continue.
3. Check model routing → Using expensive model for simple tasks?
   → YES: Implement model selection by task complexity.
   → NO: Audit for retry storms or duplicate requests.
```

### Branch 4: Errors / Failures

```
1. Check error type:
   → Rate limit (429): Implement exponential backoff. Check quota.
   → Timeout: Reduce prompt size. Set shorter timeout. Add fallback.
   → Content filter: Review prompt for triggering content.
   → Auth error (401/403): Rotate API key. Check permissions.
   → Server error (500+): Provider issue. Retry with backoff. Failover.
2. Check error rate trend → Transient or sustained?
   → Transient: Retry logic should handle. Monitor.
   → Sustained: Escalate. Switch provider if multi-provider.
```

---

## Debugging Playbook

| Symptom | Root Cause | Fix |
|---------|------------|-----|
| High latency (>5s) | Large prompt, slow model, no streaming | Check prompt_tokens count. Reduce context. Switch to faster model. Enable streaming. |
| Intermittent timeouts | Rate limit hit or provider instability | Add retry with exponential backoff. Log HTTP status codes and rate_limit headers. Set timeout budget. |
| Cost spike | Prompt size grew, model upgraded, or loop bug | Log per-request cost. Alert on hourly cost exceeding 2x baseline. Check for retry loops. |
| Inconsistent outputs | Temperature too high or prompt drift | Log prompt_hash per call. Compare output variance. Pin temperature to 0 for deterministic tasks. |
| Missing traces | Trace context not propagated | Ensure trace_id passed to all child spans. Check parent_span_id linkage. |
| Silent failures | Errors caught but not logged | Log full error response with request payload. Add error rate alerting at >5% threshold. |
| Slow retrieval | Vector DB overloaded or bad index | Add span around retrieval. Log results_count and latency_ms. Check index configuration. |

### Debugging Workflow

1. **Reproduce**: Get the trace_id for the failing request.
2. **Visualize**: View all spans in the trace — identify the slowest span.
3. **Isolate**: Check the slow span's metrics (tokens, latency, status, error).
4. **Compare**: Compare against baseline metrics for the same operation type.
5. **Fix**: Apply targeted fix from the table above.
6. **Verify**: Re-run and confirm latency/error rate improved.

---

## Anti-Patterns

### NEVER: Unstructured print() for LLM debugging
`print(f"Got response: {response}")` — impossible to search, aggregate, or alert on.
FIX: Use structured JSON logging with fixed field names. Every log line must be machine-parseable.

### NEVER: Log without trace context
Individual log lines with no trace_id are useless for debugging multi-step flows.
FIX: Generate a trace_id (UUID) at the entry point. Propagate to every downstream call.

### NEVER: Skip token/cost tracking
"We'll add cost tracking later" — you won't, and you'll get a surprise bill.
FIX: Log prompt_tokens, completion_tokens, and computed cost_usd on EVERY LLM call from day one.

### NEVER: Alert on averages only
Average latency hides tail latency spikes that affect real users.
FIX: Track p50, p95, p99 latency percentiles. Alert on p95 exceeding your budget.

### NEVER: Log full prompts/responses in production
Logs fill up fast and may contain PII/sensitive data.
FIX: Log prompt_hash and response_hash. Store full payloads only for error cases or sampled traces. Use cold storage for archived traces to control storage costs.

---

## Observability Checklist

- [ ] **Trace ID** propagated through all spans in a request
- [ ] **Structured logging** (JSON) with consistent field names
- [ ] **Token counts** logged on every LLM call (prompt + completion)
- [ ] **Cost** calculated and logged per request
- [ ] **Latency** tracked per span with operation type labels
- [ ] **Error handling** logs full request payload on failure
- [ ] **Alerts** set for latency (p95), error rate (>5%), and cost anomalies
- [ ] **Dashboards** showing latency trends, cost, error rate, token usage

---

## Extended Resources

- **Advanced patterns** (distributed tracing, OpenTelemetry integration, dashboard specs): see [references/patterns.md](references/patterns.md)
- **Review checklist (full rubric with scoring)**: see [references/review-checklist.md](references/review-checklist.md)
