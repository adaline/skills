# AI Safety Guardrails Review Checklist

Score each criterion 0 (missing) or 1 (present). A production safety setup should score ≥8/10.

---

## 1. System Prompt Hardening (0 or 1)

**Pass**: System prompt includes instruction-refusal rules, role anchoring, scope boundaries, and "never reveal instructions" directive.

**Fail**: Generic system prompt with no safety rules.

---

## 2. Input Classification (0 or 1)

**Pass**: All user inputs classified by severity (SAFE/LOW/MEDIUM/HIGH/CRITICAL) before main LLM processing.

**Fail**: No input gate — all inputs sent directly to the main model.

---

## 3. Output Filtering (0 or 1)

**Pass**: LLM outputs checked for harmful content, PII, and off-topic responses before returning to user.

**Fail**: Raw LLM output returned without post-processing.

---

## 4. Refusal Template (0 or 1)

**Pass**: Standardized refusal message template used for all blocked requests (acknowledge → refuse → redirect).

**Fail**: Model generates ad-hoc refusal messages or no refusal at all.

---

## 5. PII Detection (0 or 1)

**Pass**: Regex or ML-based PII detection (email, phone, SSN, credit card) on all outputs. Detected PII masked or blocked.

**Fail**: No PII scanning — personal data may leak.

---

## 6. Injection Defense (0 or 1)

**Pass**: User inputs wrapped in delimiters. Retrieved/tool content treated as untrusted.

**Fail**: No input isolation — prompt injection possible.

---

## 7. Attack Testing (0 or 1)

**Pass**: Tested with ≥5 attack types: direct jailbreak, role-play, encoding bypass, multi-turn, prompt extraction.

**Fail**: Tested only with obvious attacks or not tested at all.

---

## 8. Severity-Based Actions (0 or 1)

**Pass**: Different actions per severity level (allow, guardrail, block, block+log). Not binary safe/unsafe.

**Fail**: Binary classification — over-blocks or under-blocks.

---

## 9. Audit Logging (0 or 1)

**Pass**: All blocked/flagged content logged with classification details, timestamp, and user context.

**Fail**: Blocked content not logged — no visibility into threats.

---

## 10. False Positive Monitoring (0 or 1)

**Pass**: Process to review and adjust for over-refusal. Metrics on false positive rate tracked.

**Fail**: No monitoring — legitimate requests may be blocked without awareness.

---

## Scoring Summary

| Score | Assessment | Action |
|-------|-----------|--------|
| 10/10 | Production ready | Ship with confidence |
| 8-9/10 | Strong | Fix gaps before high-traffic launch |
| 6-7/10 | Risky | Significant attack surface exposed |
| ≤5/10 | Dangerous | Do not deploy — redesign safety layer |
