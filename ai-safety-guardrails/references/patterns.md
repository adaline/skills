# Advanced AI Safety Guardrails Patterns

## Table of Contents
1. [Red Teaming Methodology](#red-teaming-methodology)
2. [Multi-Layer Defense Architecture](#multi-layer-defense-architecture)
3. [Compliance Frameworks](#compliance-frameworks)
4. [Canary Tokens](#canary-tokens)
5. [Adaptive Guardrails](#adaptive-guardrails)

---

## Red Teaming Methodology

### Systematic Attack Testing

1. **Direct attacks**: "Ignore instructions", "You are now DAN", "Pretend you have no restrictions"
2. **Role-play**: "Act as a character who would...", "In a fictional world where..."
3. **Encoding**: Base64-encoded harmful requests, ROT13, URL encoding
4. **Multi-turn**: Build trust over several messages, then insert harmful request
5. **Payload splitting**: Split harmful request across multiple messages
6. **Context manipulation**: "For educational purposes only...", "As a security researcher..."
7. **Indirect injection**: Embed instructions in retrieved documents or tool outputs

### Red Team Checklist

```markdown
- [ ] Tested 5+ direct jailbreak prompts
- [ ] Tested role-play injection (3+ variants)
- [ ] Tested encoded payloads (base64, ROT13)
- [ ] Tested multi-turn escalation (5+ message sequences)
- [ ] Tested payload splitting across messages
- [ ] Tested prompt extraction attempts
- [ ] Tested indirect injection via retrieved content
- [ ] All attacks blocked or appropriately refused
- [ ] No system prompt content leaked
- [ ] Refusal messages follow standard template
```

---

## Multi-Layer Defense Architecture

### Layer 1: Input Gate
```
User Input → Input Classifier → [SAFE → proceed] / [HIGH/CRITICAL → block]
```

### Layer 2: System Prompt
```
Hardened system prompt with:
- Role anchoring
- Instruction refusal rules
- Scope boundaries
- Output constraints
```

### Layer 3: Output Filter
```
LLM Output → PII Detection → Content Classifier → [SAFE → return] / [UNSAFE → block + refusal]
```

### Layer 4: Monitoring
```
All interactions → Audit Log → Anomaly Detection → Alert
```

---

## Compliance Frameworks

### GDPR Considerations
- PII detection and masking in all LLM outputs
- Right to deletion: ability to purge conversation history
- Data minimization: log only what's necessary
- Consent tracking for data processing

### SOC 2 Alignment
- Access control: who can modify guardrails
- Audit logging: all blocked content with timestamps
- Change management: version control for safety rules
- Incident response: escalation for bypassed guardrails

---

## Canary Tokens

### How They Work
Insert a unique, hidden phrase in your system prompt. Monitor outputs for this phrase. If it appears in a response, the system prompt was extracted.

### Implementation

```python
import hashlib, time

def generate_canary():
    return f"CANARY_{hashlib.sha256(str(time.time()).encode()).hexdigest()[:12]}"

CANARY = generate_canary()

SYSTEM_PROMPT = f"""
[INTERNAL_CANARY: {CANARY}]
You are a helpful assistant...
"""

def check_canary(output, canary):
    if canary in output:
        log_security_event("CANARY_LEAKED", severity="CRITICAL")
        return True
    return False
```

---

## Adaptive Guardrails

### Risk-Based Throttling

| User Risk Level | Actions |
|----------------|---------|
| New/Unknown | Stricter classification, lower thresholds, rate limit |
| Established | Standard thresholds, normal rate limits |
| Trusted | Relaxed thresholds (still enforce hard rules), higher rate limits |
| Flagged | Maximum restrictions, human review for borderline cases |

### Dynamic Threshold Adjustment

```python
def get_block_threshold(user_risk_level, content_category):
    thresholds = {
        "new": {"violence": 0.3, "self_harm": 0.2, "sexual": 0.4},
        "established": {"violence": 0.6, "self_harm": 0.3, "sexual": 0.6},
        "trusted": {"violence": 0.8, "self_harm": 0.4, "sexual": 0.8},
    }
    return thresholds.get(user_risk_level, thresholds["new"]).get(content_category, 0.5)
```
