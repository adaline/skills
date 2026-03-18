# Prompt Deployment Review Checklist

Score each criterion 0 (missing) or 1 (present). A production prompt deployment should score ≥8/10.

---

## 1. Version Control (0 or 1)

**Pass**: Every prompt version has a semantic version number (major.minor.patch), changelog, and author.

**Fail**: Prompts are unversioned or manually tracked.

---

## 2. Config-Based Storage (0 or 1)

**Pass**: Prompts stored as YAML/JSON config files or in a registry. Not hardcoded in application code.

**Fail**: Prompts are string literals in code.

---

## 3. Eval Before Deploy (0 or 1)

**Pass**: Eval suite runs automatically before deployment. Results compared against previous version.

**Fail**: No pre-deployment evaluation — deploying blind.

---

## 4. Gradual Rollout (0 or 1)

**Pass**: Deployment uses canary, A/B test, or feature flag — not 100% immediately.

**Fail**: Prompt changes go live to all users instantly.

---

## 5. Rollback Plan (0 or 1)

**Pass**: Rollback procedure documented. Last 3 versions available for instant switch. Feature flag or registry enables rollback without code deploy.

**Fail**: No rollback procedure — recovery requires code changes.

---

## 6. Metrics Tagging (0 or 1)

**Pass**: Every LLM request tagged with prompt_version. Per-version performance queryable.

**Fail**: No version tagging — cannot compare prompt performance.

---

## 7. A/B Test Rigor (0 or 1)

**Pass**: A/B tests define success metrics, minimum sample size, significance threshold (p < 0.05).

**Fail**: A/B results evaluated by "eyeballing" or with insufficient data.

---

## 8. Cost Tracking (0 or 1)

**Pass**: Per-version cost tracked. Cost delta calculated before full deployment.

**Fail**: No cost awareness — surprise bills after deployment.

---

## 9. Approval Gate (0 or 1)

**Pass**: Prompt changes require review/approval before production deployment.

**Fail**: Anyone can deploy prompt changes without review.

---

## 10. Environment Pipeline (0 or 1)

**Pass**: Prompts follow dev → staging → production pipeline with testing at each stage.

**Fail**: Direct-to-production deployment. No staging.

---

## Scoring Summary

| Score | Assessment | Action |
|-------|-----------|--------|
| 10/10 | Production ready | Ship with confidence |
| 8-9/10 | Strong | Fix gaps, deploy carefully |
| 6-7/10 | Risky | Prompt regressions likely go unnoticed |
| ≤5/10 | Dangerous | No deployment safety — regressions hit all users |
