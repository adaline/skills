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

## Instant Fixes (Apply First — 60 Seconds Each)

### 1. Add Output Format Specification

BEFORE:
```
Analyze this customer feedback and tell me what's wrong.
```

AFTER:
```
Analyze this customer feedback. Return JSON:
{
  "sentiment": "positive" | "negative" | "mixed",
  "issues": ["string, max 15 words each"],
  "severity": 1-5,
  "suggested_action": "one sentence"
}
```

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

## Full Prompt Transformation (End-to-End)

BEFORE (score: 2/10 — vague, no format, no constraints):
```
You are a helpful assistant. Look at this code and find problems.
Try to be thorough and let me know what you find. Thanks!
```

AFTER (score: 9/10 — scoped role, structured output, constraints, edge cases):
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

Changes applied: role scoping, output schema, numbered rules (3), negative constraint ("ignore style"), edge case handling, explicit empty-state behavior. This takes 60 seconds and transforms output quality.

---

## Prompt Architecture Decision Engine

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

### Combining Patterns

- **Classification + confidence** → Few-shot + output schema (add confidence field)
- **Analysis + recommendations** → CoT + output schema
- **Creative + consistent** → Exemplar + negative constraints
- **Extraction + validation** → Grounded generation + output schema + source quotes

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

### Template 2: Few-Shot Classification

```
Classify each [ITEM] into exactly one category: [CAT_A], [CAT_B], [CAT_C].

Examples:

Input: "[EXAMPLE_1]"
Category: [CAT_A]
Reason: [ONE SENTENCE]

Input: "[EXAMPLE_2]"
Category: [CAT_B]
Reason: [ONE SENTENCE]

Input: "[EDGE_CASE_EXAMPLE]"
Category: [CAT_C]
Reason: [ONE SENTENCE]

Now classify:
Input: "{user_input}"
Category:
Reason:
```

### Template 3: Chain-of-Thought Analysis

```
Analyze the following [ITEM].

Think step by step:
1. Identify [ASPECT_1]
2. Evaluate [ASPECT_2]
3. Check for [ASPECT_3]
4. Synthesize into [OUTPUT]

Show your reasoning for each step, then give the final answer.

## Output Format
[EXACT STRUCTURE]
```

### Template 4: Extraction with Grounding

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

### Template 5: Code Generation with Guardrails

```
Write [LANGUAGE] code that [TASK].

Requirements:
- [REQUIREMENT_1]
- [REQUIREMENT_2]

Constraints:
- Do NOT use [LIBRARY/PATTERN to avoid]
- Handle [ERROR_CASE] by [BEHAVIOR]
- Target [RUNTIME/VERSION]

Input: [DESCRIBE]
Output: [DESCRIBE]
On failure: [DESCRIBE]

Return only the code. No explanations unless a design decision is non-obvious.
```

### Template 6: Iterative Refinement (Self-Critique)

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
FIX: Replace with specific behavioral constraints.

### NEVER: 10+ unstructured instructions in prose
Models degrade past ~7 rules. Prose buries priority.
FIX: Numbered list, ≤7 rules, ranked by priority. Most important rule first AND last.

### NEVER: "Use your best judgment"
Judgment varies per call → inconsistent results.
FIX: Define the decision criteria explicitly.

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

### NEVER: Rely on implicit context between calls
Models are stateless per call unless you provide history.
FIX: Re-state critical context in every prompt. Include: who the user is, what was decided, what's already done.

### NEVER: Prefix responses with pleasantries
"Sure!", "Great question!", "I'd be happy to help!" — wastes tokens and feels robotic.
FIX: Add to system prompt: `Start your response with the first word of the actual answer. No preamble, no pleasantries.`

---

## Debugging Playbook

| Symptom | Root Cause | Fix |
|---------|------------|-----|
| Inconsistent output format | No output schema | Add explicit JSON/markdown schema with field types |
| Hallucinating facts | No grounding constraint | Add: "Only use info from the provided context. Say 'I don't know' if uncertain." |
| Ignoring instructions | Too many rules or buried in prose | Reduce to ≤7 rules. Numbered list. Most important rule first AND last. |
| Verbose/rambling output | No length constraint | Add: "Maximum N sentences" or "Return only the [X]." |
| Wrong tone or style | Vague tone instruction | Provide 2 exemplars of desired output. Add negative constraints. |
| Missing edge cases | Only happy-path examples | Add edge-case few-shot examples: empty input, ambiguous case. |
| Repeats the question back | Unclear task boundary | Add: "Do not restate the input. Begin directly with [the answer]." |
| Refusal / over-caution | Ambiguous safety boundary | Narrow scope. Add: "This is for [legitimate purpose]. Data is [synthetic]." |
| Partial extraction | Incomplete output spec | List every field explicitly. Add: "Extract ALL instances, not just the first." |
| Same answer every time | Over-constrained or low temperature | Reduce constraints. If using API: raise temperature to 0.7–1.0. |

### Debugging Workflow

1. **Reproduce**: Run the prompt 3–5 times. Consistent or intermittent failure?
2. **Isolate**: Remove prompt sections one at a time. Which removal fixes/breaks it?
3. **Diagnose**: Match symptom to table above.
4. **Fix**: Apply the targeted fix. Test 3–5 times again.
5. **Validate**: Confirm fix didn't break other behaviors.

---

## Prompt Review Checklist (Quick Version)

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

Expanded checklist with scoring: see [references/review-checklist.md](references/review-checklist.md).

---

## Prompt Refactoring Workflow

When asked to improve an existing prompt:

1. **Score** against the review checklist (count passing items out of 10)
2. **Identify the #1 failure mode** — what's the worst output this prompt produces?
3. **Apply highest-impact fix first** (priority order below)
4. **Test** before vs after with 3–5 runs
5. **Iterate** on secondary issues

### Fix Priority (highest impact first)

1. Add output format specification
2. Add grounding constraints
3. Restructure from prose to numbered rules
4. Add edge case handling
5. Add few-shot examples
6. Add negative constraints
7. Remove ambiguous language

---

## Extended Resources

- **Advanced patterns** (multi-turn, tool-use, guardrails, meta-prompts): see [references/patterns.md](references/patterns.md)
- **Review checklist (full rubric with scoring)**: see [references/review-checklist.md](references/review-checklist.md)
