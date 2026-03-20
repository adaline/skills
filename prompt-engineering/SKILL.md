---
name: prompt-engineering
description: >-
  Write, review, debug, and refactor LLM prompts — system prompts, user prompts,
  few-shot examples, chain-of-thought, structured output prompts. Use when
  writing a new prompt from scratch, improving an existing prompt, fixing
  hallucination or inconsistent outputs, diagnosing why the model ignores
  instructions, adding few-shot examples, structuring prompts for reliable
  JSON/XML output, or when the user says "my prompt doesn't work", "outputs
  are inconsistent", "the model hallucinates", "help me write a prompt",
  "review this prompt", "make this prompt more reliable", "the LLM isn't
  following instructions", "the output is too verbose", "it keeps making
  things up", or "I need a system prompt for". Does NOT cover model selection,
  fine-tuning, RAG pipeline design, evaluation frameworks, or agent/tool
  orchestration.
---

# Prompt Engineering

## How to Respond (Follow This)

When helping with prompts, ALWAYS:
1. Explain the problem using specific terminology: output format, role definition, edge case handling, grounding constraint, numbered rules, few-shot examples, negative constraints.
2. Provide a concrete improved prompt (not just advice).
3. Use a numbered list of what you changed and why — be explicit about each technique applied.
4. For debugging: name the symptom, identify the root cause, then give the exact constraint to add as a copy-paste string. Use precise phrasing:
   - Restating input → `Do not restate the input. Begin with the first word of your answer. No preamble.`
   - Verbose → `Maximum N sentences. Return only the [X].`
   - Hallucination → `Only use provided context. If not found, say UNKNOWN.`
   - Format drift → `Return JSON only. Schema: { ... }` — repeat schema twice.
5. For writing: structure the prompt with Role → Task → Output Format (exact schema) → Rules (numbered, ≤7) → Edge Cases.

---

## Use This Skill When

- Writing a new system prompt or task prompt from scratch
- Refactoring a prompt that is inconsistent, verbose, or hallucination-prone
- Adding few-shot examples, output schemas, or edge-case handling

## Do NOT Use This Skill For

- Choosing eval strategies or release gates
- Runtime telemetry, tracing, or dashboards
- Agent tool orchestration beyond the prompt text itself

## Quick Triage

| Symptom | First Fix |
|---|---|
| Output is inconsistent | Add exact output schema and explicit constraints |
| Model ignores instructions | Move rules earlier and number them |
| Output is too verbose | Add hard length and structure limits |
| Model hallucinates facts | Add grounding rule and explicit unknown behavior |
| Edge cases fail | Add 1-2 boundary examples and empty-state behavior |

---

## Variable Templating

Use double-brace syntax for template variables. Every variable should be self-documenting.

**Rules:**
- `{{variable_name}}` — descriptive, snake_case
- Always validate content length before injection — context windows are finite
- Provide default values for optional variables
- Document expected format inline: `{{date_range: YYYY-MM-DD to YYYY-MM-DD}}`

**Good:**
```
Analyze {{company_name}}'s quarterly earnings for {{fiscal_quarter}}.
Focus on: {{focus_areas: comma-separated list of metrics}}.
Compare against {{competitor_names: up to 3 competitor names}}.
```

**Bad:**
```
Analyze {{x}}'s earnings for {{q}}.
Focus on: {{f}}.
```

---

## Specificity Hierarchy

Vague prompts produce vague outputs. Use the highest specificity level the task allows.

| Level | Example | Quality |
|-------|---------|---------|
| **Vague** | "Summarize this" | Unpredictable length, focus, format |
| **Directional** | "Summarize this article in bullet points" | Better, but no constraints on count, length, focus |
| **Specific** | "Summarize in 5 bullets, each under 15 words, focusing on financial impact" | Consistent, evaluatable |
| **Optimal** | "Summarize in 3 bullets, each under 20 words, starting with a verb, capturing one action item. Omit background." | Maximally constrained, production-ready |

**Rules:**
- Every prompt should be Level 3 (Specific) or Level 4 (Optimal) for production
- If you can't specify constraints, you don't understand the task well enough yet
- Constraints make evaluation possible — "is each bullet under 20 words?" is testable; "is it a good summary?" is not

---

## Instant Fixes (Apply First — 60 Seconds Each)

### 1. Add Output Format Specification (Force JSON)

BEFORE:
```
Analyze this customer feedback and tell me what's wrong.
```

AFTER:
```
Analyze this customer feedback. Return JSON only. No markdown, no prose, no explanation.
Exact JSON schema:
{
  "sentiment": "positive" | "negative" | "mixed",
  "issues": ["string, max 15 words each"],
  "severity": 1-5,
  "suggested_action": "one sentence"
}
```

To force consistent JSON output: (1) say "Return JSON only" at the start and end, (2) include the exact schema with field types, (3) add "No markdown, no prose, no extra text." Repeat the format instruction twice — once early, once at the end.

### 2. Replace Vague Instructions with Constraints

BEFORE: `Write a good summary`

AFTER: `Write a 2-3 sentence summary. Sentence 1: the core finding. Sentence 2: the supporting evidence. Sentence 3 (optional): the business implication.`

### 3. Add Role + Expertise Scope

BEFORE: `Review this code`

AFTER: `You are a senior security engineer. Review this code for: SQL injection, XSS, auth bypass, secrets exposure. Ignore style issues. Flag only security risks.`

### 4. Add Negative Constraints

BEFORE: `Explain quantum computing`

AFTER: `Explain quantum computing to a software engineer. Do NOT use analogies involving cats. Do NOT say "it's like a coin flip." Use computational terminology the reader already knows.`

### 5. Pin Ambiguous Terms

BEFORE: `Make it better`

AFTER: `Improve readability: (1) break paragraphs longer than 3 sentences, (2) replace jargon with plain English, (3) add one concrete example per abstract claim.`

---

## Few-Shot (First Resort for Classification)

**Use few-shot when:** The task is "classify into categories" or "pick one of N options." Models follow 2-3 examples more reliably than long prose instructions. Always include at least one edge case (ambiguous, empty, or boundary input) alongside happy-path examples.

**How many:** 2-5 examples. Use 3-5 for hard classification tasks. Every example set must include at least 1 edge case — models overfit to happy-path examples and fail on ambiguous inputs.

**Template:**
```
Classify each ticket into exactly one category: billing, technical, account, other.

Examples:
Input: "I was charged twice" → billing
Input: "API returns 500 on POST" → technical
Input: "" (empty) → other
Input: "Can't remember if login works" → account (ambiguous — classify by closest match)

Now classify:
Input: "{user_input}" →
```

**Sentiment classifier example:** Include positive, negative, and at least one ambiguous case. For empty inputs, return null or uncertain.

---

## Grounding / Anti-Hallucination (When Facts Matter)

**Hard rules:** (1) Only use information from the provided context or documentation. (2) If unsure or not in context → say UNKNOWN or "Information not found in provided context." (3) Never invent facts, citations, or numbers. Do NOT infer or assume values not explicitly stated.

**For extraction:** Set missing fields to null. Quote the source text for each extracted value.

**Copy-paste constraint for RAG/QA:**
```
Answer ONLY from the text below. If the answer is not in the text, respond exactly:
"Not found in provided context."
Do NOT infer, assume, or add information from outside the text.
If you are uncertain, say you don't know.
```

---

## Full Prompt Transformation (End-to-End)

BEFORE (score: 2/10 — vague, no output format, no constraints):
```
You are a helpful assistant. Look at this code and find problems.
Try to be thorough and let me know what you find. Thanks!
```

AFTER (score: 9/10 — scoped role, structured output format, numbered constraints, edge cases):
```
You are a senior backend engineer reviewing Python code for production readiness.

## Task
Identify defects that would cause bugs, security vulnerabilities, or performance issues in production.

## Output Format
Return a JSON array. Each item:
{
  "line": int,
  "severity": "critical" | "warning",
  "category": "bug" | "security" | "performance" | "reliability",
  "issue": "string, max 20 words",
  "fix": "string, max 30 words"
}

## Rules
1. Only flag issues that would impact production behavior — ignore style, naming, formatting
2. Severity "critical" = will cause data loss, security breach, or crash
3. Severity "warning" = degraded performance or reliability risk
4. If no issues found, return an empty array []

## Edge Cases
- If the code is incomplete or has syntax errors: flag them as critical, then review what's parseable
- If the language is not Python: return [{"error": "Expected Python code"}]
```

What changed: role scoping, explicit output format with JSON schema, numbered rules (≤7), negative constraint ("ignore style"), edge case handling, empty-state behavior.

---

## Decision Engine

| IF you need... | THEN use... | Key mechanic |
|---|---|---|
| Consistent structured output | **Output schema** | Define exact JSON/XML schema in prompt |
| Step-by-step reasoning | **Chain-of-thought** | "Think step by step. Show reasoning before answer." |
| High accuracy on classification | **Few-shot** | 3-5 labeled examples covering edge cases |
| Complex multi-step task | **Task decomposition** | Break into numbered sequential subtasks |
| Avoiding hallucination | **Grounded generation** | "Only use info from the provided context. Say 'not found' if uncertain." |
| Matching a style/tone | **Exemplar prompting** | Provide 2+ examples of desired output |
| Reliable instruction following | **Structured prompt** | XML tags or markdown headers to separate sections |
| Handling edge cases | **Boundary specification** | Explicitly state behavior for empty/malformed/ambiguous input |

---

## Multi-Turn Conversation Design

Multi-turn prompts require explicit state management. Set the conversation frame in the first message.

**Rules:**
- First message sets the entire frame — role, constraints, output format, conversation scope and boundaries. Don't defer to later turns.
- Set conversation boundaries explicitly: "This conversation is about [SCOPE]. If the user asks about unrelated topics, redirect to [SCOPE]."
- For long conversations (>10 turns), inject a memory summary every 5-8 turns:

```
[Conversation Summary So Far]
- User wants X
- We agreed on Y
- Outstanding question: Z
[Continue from here]
```

- Each assistant turn should reference prior context — prevents drift.
- If the user goes off-topic, redirect: "That's outside our current scope. Let's get back to [TOPIC]."

---

## Copy-Paste Templates

### Template 1: Universal System Prompt

```
You are a [ROLE] with expertise in [DOMAIN].

## Task
[ONE SENTENCE: what you do]

## Input
You will receive [DESCRIPTION].

## Output Format
[EXACT SCHEMA — JSON, markdown table, etc.]

## Rules
1. [HIGHEST PRIORITY constraint]
2. [SECOND constraint]
3. [THIRD constraint]

## Edge Cases
- If input is empty: [BEHAVIOR]
- If input is ambiguous: [BEHAVIOR]
- If you are uncertain: [BEHAVIOR]
```

### Template 2: Entity/Classification with Confidence

For entity extraction or classification where you need confidence scores:

```
Return JSON array. Each item: { "entity": "string", "type": "string", "confidence": 0.0-1.0 }
```

For meeting note summaries: one paragraph summary + bullet list of action items + next steps.

### Template 3: Extraction with Grounding

```
Extract [TARGET_INFO] from the document below.

Rules:
- ONLY extract information explicitly stated in the document
- If a field is not mentioned, set it to null
- Do NOT infer or assume values
- Quote the exact source text for each extraction

Document:
---
{document}
---

Return JSON:
{
  "field_1": {"value": "string | null", "source_quote": "string | null"},
  "field_2": {"value": "string | null", "source_quote": "string | null"}
}
```

### Template 3: Iterative Refinement (Self-Critique)

```
Complete [TASK] using the following process:

Step 1 — Draft: produce your initial [OUTPUT].
Step 2 — Critique: list 3 specific weaknesses in your draft.
Step 3 — Revise: fix every weakness. Produce the final version.

Return ONLY the final revised version.
```

---

## Anti-Patterns (Hard Rules)

### NEVER: "Be helpful and accurate"
Every LLM already optimizes for this. Zero information added.
FIX: Replace with specific behavioral constraints and numbered rules.

### NEVER: 10+ unstructured instructions in prose
Models degrade past ~7 rules. Prose buries priority.
FIX: Numbered list, ≤7 rules, ranked by priority. Most important rule first AND last.

### NEVER: "Use your best judgment"
Judgment varies per call → inconsistent results.
FIX: Define the decision criteria explicitly with constraints.

BEFORE: `Use your best judgment on tone.`
AFTER: `Tone: professional. No contractions. No exclamation marks. No emojis. Third person.`

### NEVER: Few-shot with only happy-path examples
Models overfit to the easy cases.
FIX: Include at least one edge case example (empty input, ambiguous case, boundary value).

### NEVER: Instructions buried in paragraphs
Models parse structure better than narrative.

BEFORE:
```
I want you to analyze the text and find any issues. You should also suggest fixes for each issue. Make sure to categorize them by severity. Oh and also format it as a table.
```

AFTER:
```
Analyze the text below.

1. Find all issues
2. Categorize each: critical | warning | info
3. Suggest a fix for each

Return as markdown table:
| # | Issue | Severity | Fix |
|---|-------|----------|-----|
```

### NEVER: "Don't hallucinate"
This instruction ironically does not work.
FIX: `Only cite information from the provided context. If the answer is not in the context, respond: "Information not found in provided context."`

### NEVER: Prefix responses with pleasantries
"Sure!", "Great question!", "I'd be happy to help!" — wastes tokens.
FIX: `Start your response with the first word of the actual answer. No preamble.`

---

## Debugging Playbook

| Symptom | Root Cause | Fix |
|---------|------------|-----|
| Inconsistent output format | No output schema | Add explicit JSON/markdown schema with field types |
| Hallucinating facts | No grounding constraint | Add: "Only use info from the provided context. Say 'I don't know' if uncertain." |
| Ignoring instructions | Too many rules or buried in prose | Reduce to ≤7 numbered rules. Most important rule first AND last. |
| Verbose/rambling output | No length constraint | Add: "Maximum N sentences" or "Return only the [X]." Constrain paragraph length. |
| Wrong tone or style | Vague tone instruction | Provide 2 exemplars of desired output. Add negative constraints. |
| Missing edge cases | Only happy-path examples | Add edge-case few-shot examples: empty input, ambiguous case. |
| Repeats the question back | Unclear task boundary | Add: "Do not restate the input. Begin directly with the first word of your answer." |
| Refusal / over-caution | Ambiguous safety boundary | Narrow scope. Add: "This is for [legitimate purpose]. Data is [synthetic]." |
| Partial extraction | Incomplete output spec | List every field explicitly. Add: "Extract ALL instances, not just the first." |
| Same answer every time | Over-constrained or low temperature | Reduce constraints. If using API: raise temperature to 0.7–1.0. |

### Debugging Workflow

1. **Reproduce**: Run the prompt 3–5 times. Consistent or intermittent failure?
2. **Isolate**: Remove prompt sections one at a time. Which removal fixes/breaks it?
3. **Diagnose**: Match symptom to the table above.
4. **Fix**: Apply the targeted fix. Test 3–5 times again.
5. **Validate**: Confirm fix didn't break other behaviors.

---

## Prompt Review Checklist

Before shipping any prompt, verify:

- [ ] **Output format** specified (JSON schema, markdown structure, or explicit format)
- [ ] **Role** defined (who the model is, expertise scope)
- [ ] **Task** is one clear sentence
- [ ] **Constraints** numbered, ≤7, priority-ordered
- [ ] **Edge cases** handled (empty input, ambiguous, malformed)
- [ ] **Negative constraints** present (what NOT to do)
- [ ] **Examples** included if task is non-trivial (≥2, including 1 edge case)
- [ ] **Grounding** specified if factual accuracy matters
- [ ] **Length** constrained if verbosity is a risk
- [ ] **Tested** 5 times — are ≥4/5 outputs acceptable?

---

## Extended Resources

- **Advanced patterns** (multi-turn, tool-use, guardrails, meta-prompts): see [references/patterns.md](references/patterns.md)
- **Review checklist (full rubric with scoring)**: see [references/review-checklist.md](references/review-checklist.md)
