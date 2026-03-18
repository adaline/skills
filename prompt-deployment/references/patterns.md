# Advanced Prompt Deployment Patterns

## Table of Contents
1. [Multi-Region Deployment](#multi-region-deployment)
2. [Prompt Migration Playbooks](#prompt-migration-playbooks)
3. [Registry Architecture](#registry-architecture)
4. [Continuous Prompt Integration](#continuous-prompt-integration)
5. [Cost-Aware Deployment](#cost-aware-deployment)

---

## Multi-Region Deployment

### When to Use
When serving global users with region-specific models or latency requirements.

### Strategy

```yaml
regions:
  us-east:
    model: "gpt-4o"
    prompt_version: "2.1.0"
    fallback_model: "gpt-4o-mini"
  eu-west:
    model: "gpt-4o"
    prompt_version: "2.1.0"
    data_residency: "EU-only"
  ap-south:
    model: "gpt-4o-mini"
    prompt_version: "2.1.0-lite"
    reason: "cost optimization for high-volume region"
```

### Key Considerations
- Prompt templates may need localization (language, units, cultural context).
- Model availability varies by region — plan fallbacks.
- Deploy to one region first (canary region), then roll out globally.

---

## Prompt Migration Playbooks

### Model Upgrade Migration

```
Step 1: Run current eval suite on new model with existing prompt
Step 2: If scores match (±5%), deploy with shadow mode
Step 3: If scores diverge, adapt prompt for new model:
  - New models often need less explicit instruction
  - New models may handle longer context better
  - Some formatting patterns change (JSON mode, tool use)
Step 4: Run eval again on adapted prompt
Step 5: Deploy via canary: 5% → 25% → 100%
Step 6: Decommission old model after 2 weeks stable
```

### Provider Migration (e.g., OpenAI → Anthropic)

```
Step 1: Identify prompt patterns that are provider-specific:
  - System prompt format
  - JSON mode / structured output syntax
  - Tool calling format
  - Token limits and pricing
Step 2: Adapt prompt for target provider
Step 3: Run eval suite on both providers
Step 4: Shadow deploy: run both, compare outputs
Step 5: Gradual cutover via feature flag
Step 6: Keep original provider as fallback for 30 days
```

---

## Registry Architecture

### Simple File-Based Registry

```
prompts/
  customer_support/
    v1.0.0.yaml
    v2.0.0.yaml
    v2.1.0.yaml
    active.yaml  → symlink to v2.1.0.yaml
  code_review/
    v1.0.0.yaml
    active.yaml  → symlink to v1.0.0.yaml
```

### API-Based Registry

```python
class PromptRegistry:
    def __init__(self, storage_backend):
        self.storage = storage_backend

    def get_active(self, prompt_name):
        """Get the currently active prompt version."""
        return self.storage.get_active(prompt_name)

    def activate(self, prompt_name, version):
        """Activate a specific version (instant rollback)."""
        self.storage.set_active(prompt_name, version)

    def list_versions(self, prompt_name):
        """List all versions with metadata."""
        return self.storage.list_versions(prompt_name)

    def create_version(self, prompt_name, template, metadata):
        """Create a new version (does not activate)."""
        version = self._next_version(prompt_name)
        self.storage.save(prompt_name, version, template, metadata)
        return version
```

---

## Continuous Prompt Integration

### CI/CD Pipeline for Prompts

```yaml
pipeline:
  stages:
    - name: "lint"
      steps:
        - "Validate prompt YAML syntax"
        - "Check version number incremented"
        - "Verify changelog entry exists"

    - name: "test"
      steps:
        - "Run eval suite against new prompt"
        - "Compare scores against active version"
        - "Block if any metric regresses > 5%"

    - name: "review"
      steps:
        - "Auto-generate diff between old and new prompt"
        - "Require tech lead approval"

    - name: "deploy"
      steps:
        - "Deploy to staging"
        - "Run integration tests"
        - "Canary deploy to production (5%)"
        - "Monitor for 2 hours"
        - "Promote to 100% if metrics pass"
```

---

## Cost-Aware Deployment

### Cost Comparison Before Deploy

```python
def compare_cost(old_version_metrics, new_version_metrics, daily_volume):
    old_cost_per_req = old_version_metrics["avg_cost_usd"]
    new_cost_per_req = new_version_metrics["avg_cost_usd"]
    daily_delta = (new_cost_per_req - old_cost_per_req) * daily_volume
    monthly_delta = daily_delta * 30
    return {
        "old_cost_per_req": old_cost_per_req,
        "new_cost_per_req": new_cost_per_req,
        "daily_cost_delta": daily_delta,
        "monthly_cost_delta": monthly_delta,
        "recommendation": "deploy" if monthly_delta < 100 else "review_cost_impact"
    }
```

### Cost Guardrails

```yaml
cost_guardrails:
  max_cost_increase_percentage: 20
  max_monthly_cost_delta_usd: 500
  alert_on_token_increase: 30
  action_on_breach: "block_deployment"
```
