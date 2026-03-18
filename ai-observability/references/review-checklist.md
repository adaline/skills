# AI Observability Review Checklist

Score each criterion 0 (missing) or 1 (present). A production observability setup should score ≥8/10.

---

## 1. Trace Context (0 or 1)

**Pass**: Every request generates a trace_id. All child operations (LLM calls, retrievals, tool invocations) are linked as child spans with parent_span_id.

**Fail**: No trace context, or spans are disconnected.

---

## 2. Structured Logging (0 or 1)

**Pass**: All logs are JSON with consistent field names. No unstructured print statements.

**Fail**: Logs use print() or inconsistent formats.

---

## 3. Token Tracking (0 or 1)

**Pass**: prompt_tokens and completion_tokens logged on every LLM call.

**Fail**: Token usage not captured or only captured on some calls.

---

## 4. Cost Calculation (0 or 1)

**Pass**: Per-request cost computed using model-specific pricing and logged.

**Fail**: No cost tracking, or cost computed only in aggregate.

---

## 5. Latency Measurement (0 or 1)

**Pass**: Wall-clock latency (latency_ms) measured per span. Operation type labeled on each span.

**Fail**: No per-span latency, or latency only at the request level.

---

## 6. Error Handling (0 or 1)

**Pass**: Errors logged with full request payload for reproduction. Error rate tracked.

**Fail**: Errors silently swallowed or logged without context.

---

## 7. Alerting (0 or 1)

**Pass**: Alerts configured for latency spikes (p95), error rate thresholds, and cost anomalies.

**Fail**: No alerting, or alerts only on averages.

---

## 8. PII Protection (0 or 1)

**Pass**: Full prompts/responses not logged in production. Only hashes or sampled traces stored.

**Fail**: Full prompt/response text logged for all requests.

---

## 9. Dashboard (0 or 1)

**Pass**: Dashboard exists with latency, token usage, cost, and error rate panels.

**Fail**: No dashboard, or only raw log access.

---

## 10. Span Granularity (0 or 1)

**Pass**: Separate spans for each operation type (llm_call, embedding, retrieval, tool_use, post_processing).

**Fail**: All operations in a single span or no operation type labels.

---

## Scoring Summary

| Score | Assessment | Action |
|-------|-----------|--------|
| 10/10 | Production ready | Ship it |
| 8-9/10 | Strong | Fix gaps, likely safe |
| 6-7/10 | Needs work | Blind spots in debugging |
| ≤5/10 | Weak | Cannot effectively debug production issues |
