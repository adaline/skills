---
name: prompt-deployment
description: >-
  Design and manage prompt deployment pipelines — versioning, rollout strategies,
  A/B testing, rollback procedures, prompt registries, migration between models,
  configuration management. Use when versioning prompts, deploying prompt changes,
  setting up A/B tests for prompts, planning rollbacks, managing prompt configs,
  migrating prompts between models, or when the user says "deploy this prompt",
  "version my prompts", "A/B test prompts", "rollback prompt", "prompt
  registry", "prompt migration", "canary deployment", "feature flag prompts",
  "manage prompt versions", "prompt rollout", "compare prompt versions",
  "prompt config management", or "gradual rollout". Does NOT cover prompt
  writing/engineering, model evaluation, observability, safety guardrails,
  or agent orchestration.
---

# Prompt Deployment

## How to Respond (Follow This)

When helping with prompt deployment, ALWAYS:
1. Ask what deployment stage they're at (first deploy, iterating, migrating models, scaling).
2. Recommend a version control strategy FIRST — every prompt change must be versioned.
3. Provide copy-paste config schemas, rollout plans, or registry patterns — not just advice.
4. Include rollback procedures — every deployment plan must have a rollback step.
5. For A/B testing, specify traffic split, success metrics, and minimum sample size.

When answering diagnostic questions ("how do I roll back?", "my new prompt is worse"):
- Give the concrete rollback or comparison procedure FIRST.
- Explain what metrics to check (latency, quality scores, error rate, cost).
- End with a copy-paste config, deployment script, or checklist.

---

## Instant Fixes

- `Version every prompt with semantic versioning: v1.0.0 (major.minor.patch).`
- `Store prompts as config files (YAML/JSON), not hardcoded strings in application code.`
- `Tag every LLM call with the prompt version — enables per-version performance tracking.`
- `Always deploy behind a feature flag — never deploy a prompt change directly to 100% traffic.`
- `Keep the last 3 prompt versions ready for instant rollback.`
- `Run eval suite BEFORE deploying any prompt change — never deploy without test results.`
- `Log prompt version + model name + performance metrics together for comparison.`

---

## Decision Engine

| IF your situation is... | THEN use... |
|---|---|
| First production deploy | Canary rollout: 5% → 25% → 50% → 100% with metrics gates |
| Iterating on existing prompt | A/B test: split traffic, compare metrics, promote winner |
| Migrating to a new model | Shadow mode: run both models, compare outputs, switch when parity confirmed |
| Emergency fix | Hotfix with instant rollback to last known-good version |
| Multiple environments | Promotion pipeline: dev → staging → production with approval gates |
| Comparing prompt variants | A/B test with statistical significance threshold before promotion |
| Managing many prompts | Prompt registry: centralized store with versioning, metadata, and access control |
| Gradual feature rollout | Feature flag: deploy prompt, enable for internal → beta → GA |

---

## Templates

### Template 1: Prompt Version Config

```yaml
prompt:
  name: "customer_support_v1"
  version: "2.1.0"
  model: "gpt-4o"
  template: |
    You are a customer support agent for {company}.
    Help the user with their issue. Be concise and professional.
    If you cannot resolve the issue, escalate to a human agent.
  parameters:
    temperature: 0.3
    max_tokens: 500
  metadata:
    author: "team-ai"
    created: "2025-03-15"
    changelog: "Added escalation rule for unresolved issues"
    eval_score: 0.92
    approved_by: "tech-lead"
```

### Template 2: A/B Test Plan

```yaml
ab_test:
  name: "support_prompt_v2_test"
  start_date: "2025-03-20"
  variants:
    control:
      prompt_version: "2.0.0"
      traffic_percentage: 50
    treatment:
      prompt_version: "2.1.0"
      traffic_percentage: 50
  success_metrics:
    primary: "customer_satisfaction_score"
    secondary: ["resolution_rate", "response_latency_ms", "cost_per_request"]
    guardrail: "error_rate < 0.02"
  minimum_sample_size: 1000
  duration_days: 7
  decision_criteria: |
    Promote treatment if:
    - primary metric improves by >= 5% (statistically significant, p < 0.05)
    - no guardrail metric violated
    - secondary metrics do not regress by > 2%
  rollback_trigger: |
    Immediately roll back if:
    - error_rate > 0.05
    - customer_satisfaction_score drops > 10%
    - latency p95 increases > 50%
```

### Template 3: Rollback Procedure

```yaml
rollback:
  trigger_conditions:
    - "error_rate > 5%"
    - "quality_score drops > 10%"
    - "latency p95 > 2x baseline"
    - "cost per request > 1.5x baseline"
  steps:
    1: "Detect anomaly (automated alert or manual observation)"
    2: "Confirm regression is prompt-related (not infra)"
    3: "Switch traffic to last known-good version (instant via feature flag)"
    4: "Verify rollback metrics return to baseline"
    5: "Post-mortem: document what went wrong and why"
    6: "Fix prompt, re-run eval suite, re-deploy via normal pipeline"
  last_known_good: "v2.0.0"
  rollback_command: |
    # Feature flag rollback (instant)
    feature_flags.set("support_prompt_version", "2.0.0")
    # Or config update
    prompt_registry.activate("customer_support", version="2.0.0")
```

### Template 4: Prompt Registry Schema

```json
{
  "registry": {
    "customer_support": {
      "active_version": "2.1.0",
      "versions": {
        "2.1.0": {
          "template": "...",
          "model": "gpt-4o",
          "eval_score": 0.92,
          "deployed_at": "2025-03-20T10:00:00Z",
          "status": "active"
        },
        "2.0.0": {
          "template": "...",
          "model": "gpt-4o",
          "eval_score": 0.88,
          "deployed_at": "2025-03-01T10:00:00Z",
          "status": "rollback_ready"
        },
        "1.0.0": {
          "template": "...",
          "model": "gpt-3.5-turbo",
          "eval_score": 0.75,
          "deployed_at": "2025-01-15T10:00:00Z",
          "status": "archived"
        }
      }
    }
  }
}
```

### Template 5: Canary Deployment Plan

```yaml
canary:
  prompt_version: "2.1.0"
  stages:
    - name: "canary"
      traffic: 5
      duration: "2h"
      gate: "error_rate < 0.02 AND latency_p95 < 3s"
    - name: "early_adopters"
      traffic: 25
      duration: "24h"
      gate: "quality_score >= 0.85 AND cost_delta < 10%"
    - name: "half_traffic"
      traffic: 50
      duration: "48h"
      gate: "all metrics stable, no regressions"
    - name: "full_rollout"
      traffic: 100
      gate: "final approval from tech lead"
  rollback_at_any_stage: true
  monitoring: ["latency_p95", "error_rate", "quality_score", "cost_per_request"]
```

---

## Debugging Playbook

| Symptom | Root Cause | Fix |
|---------|------------|-----|
| New prompt performs worse | Insufficient eval before deploy | Run full eval suite. Compare against previous version. Rollback if regressed. |
| Can't reproduce production issue | Prompt version not tagged on requests | Tag every request with prompt_version. Query logs by version. |
| Rollback doesn't fix the problem | Issue is infra/model, not prompt | Check model version and API status. Compare with same prompt on different model. |
| A/B test results inconclusive | Insufficient sample size or too short | Run for minimum 1000 samples per variant. Extend duration. Check statistical significance. |
| Cost spike after deployment | New prompt uses more tokens or different model | Compare token usage per version. Check model pricing changes. Add cost guardrails. |
| Different behavior across environments | Prompt config not synced | Use a single prompt registry as source of truth. Deploy via pipeline, not manual copy. |
| Feature flag conflicts | Multiple flags controlling same prompt | One flag per prompt dimension. Document flag dependencies. Clean up old flags. |

### Debugging Workflow

1. **Identify**: Which prompt version is in production? Check feature flag or registry.
2. **Compare**: Pull metrics for current vs previous version (quality, latency, cost, errors).
3. **Isolate**: Is the issue prompt-specific or infra-related? Test same prompt locally.
4. **Rollback**: If prompt-related, switch to last known-good version immediately.
5. **Fix**: Iterate on prompt locally, run eval suite, confirm improvement.
6. **Redeploy**: Follow normal canary/A/B pipeline.

---

## Anti-Patterns

### NEVER: Hardcode prompts as strings in application code
Changing prompts requires code deploys. No version tracking. No rollback.
FIX: Store prompts in config files or a registry. Deploy prompt changes independently.

### NEVER: Deploy prompt changes to 100% traffic immediately
High risk — no safety net. If the new prompt is worse, all users are affected.
FIX: Use canary deployment (5% → 25% → 100%) or A/B test with traffic split.

### NEVER: Skip eval before deploying
"It looks good" is not evidence. Production regressions are expensive.
FIX: Run eval suite. Compare scores against previous version. Deploy only if improved.

### NEVER: Deploy without a rollback plan
When things go wrong (and they will), you need instant recovery.
FIX: Keep last 3 versions ready. Use feature flags for instant rollback.

### NEVER: A/B test without statistical significance
Early results are noise. Premature decisions waste good prompts or ship bad ones.
FIX: Define minimum sample size and significance threshold (p < 0.05) before starting.

---

## Deployment Checklist

- [ ] **Prompt versioned** with semantic versioning (major.minor.patch)
- [ ] **Stored as config** (YAML/JSON), not hardcoded in code
- [ ] **Eval suite** run — new version scores >= previous version
- [ ] **Feature flag** or canary configured — not deploying to 100% immediately
- [ ] **Rollback procedure** documented with last known-good version identified
- [ ] **Metrics tagged** with prompt version for per-version tracking
- [ ] **A/B test plan** includes success metrics, sample size, and decision criteria
- [ ] **Approval** obtained from tech lead before full rollout

---

## Extended Resources

- **Advanced patterns** (multi-region deployment, prompt migration playbooks, registry design): see [references/patterns.md](references/patterns.md)
- **Review checklist (full rubric with scoring)**: see [references/review-checklist.md](references/review-checklist.md)
