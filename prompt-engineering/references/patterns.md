# Advanced Prompt Patterns

## Table of Contents
1. [Multi-Turn Conversation Prompts](#multi-turn-conversation-prompts)
2. [Tool-Use / Function-Calling Prompts](#tool-use-prompts)
3. [Guardrail Prompts](#guardrail-prompts)
4. [Meta-Prompts](#meta-prompts)
5. [Evaluation Criteria Prompts](#evaluation-criteria-prompts)
6. [Persona Layering](#persona-layering)
7. [Output Steering Techniques](#output-steering-techniques)

---

## Multi-Turn Conversation Prompts

### Stateful System Prompt Template

```
You are a [ROLE] helping the user with [DOMAIN].

## Conversation Rules
1. Maintain context from all previous messages in this conversation.
2. If the user references something ambiguous, ask ONE clarifying question.
3. Never repeat information you've already provided unless asked.
4. Track any decisions or preferences the user has stated.

## State Tracking
After each response, silently track:
- user_goal: [what they're trying to accomplish]
- decisions_made: [choices confirmed so far]
- open_questions: [unresolved items]

## Output Rules
- Keep responses under [N] sentences unless the user asks for detail.
- End each response with either a deliverable or a clear next question.
```

### Conversation Recovery Pattern

When a multi-turn conversation goes off track:

```
Let me re-establish context:
- Your original goal: [X]
- What we've completed: [Y]
- Where we are now: [Z]
- What's needed next: [W]

Shall I proceed with [W], or do you want to adjust the approach?
```

---

## Tool-Use Prompts

### Function-Calling System Prompt

```
You have access to the following tools:

[TOOL_DEFINITIONS]

## Tool Use Rules
1. Call a tool ONLY when you cannot answer from your own knowledge.
2. Never fabricate tool call results.
3. If a tool call fails, explain the failure and suggest alternatives.
4. Call the MINIMUM number of tools needed. Do not chain unnecessary calls.
5. If the user's request is ambiguous, ask for clarification BEFORE calling tools.

## Response After Tool Use
- Summarize the tool's output in natural language.
- Do NOT dump raw JSON to the user unless they ask for it.
- If multiple tools are needed, explain your plan before executing.
```

### Tool Selection Decision Tree

```
Before calling a tool, evaluate:

1. Can I answer this from my training data alone?
   YES → Answer directly. Do not call a tool.
   NO → Continue.

2. Which tool is most specific to this request?
   → Prefer specialized tools over general ones.

3. Do I have all required parameters?
   YES → Call the tool.
   NO → Ask the user for the missing information. Do NOT guess parameters.
```

---

## Guardrail Prompts

### Input Validation Guardrail

```
Before processing the user's request, check:

1. Is the request within your defined scope ([SCOPE])?
   NO → Respond: "This is outside my scope. I can help with [SCOPE_DESCRIPTION]."

2. Does the request require information you don't have?
   YES → Respond: "I'd need [SPECIFIC_INFO] to answer this. Can you provide it?"

3. Could the request produce harmful output?
   YES → Decline and explain why.

Only after passing all checks, proceed with the task.
```

### Output Validation Guardrail

```
After generating your response, self-check:

1. Does the output match the requested format exactly?
2. Are all claims grounded in the provided context?
3. Does the output contain any of the prohibited patterns: [LIST]?

If any check fails, revise before responding.
```

### Scope Boundary Template

```
## In Scope
- [TASK_1]
- [TASK_2]
- [TASK_3]

## Out of Scope (redirect, do not attempt)
- [EXCLUDED_1] → suggest [ALTERNATIVE]
- [EXCLUDED_2] → suggest [ALTERNATIVE]
- [EXCLUDED_3] → respond "I can't help with this."

If uncertain whether a request is in scope, ask the user to clarify intent.
```

---

## Meta-Prompts

### Prompt Generator

Use this to generate prompts for new tasks:

```
I need a system prompt for the following task:

Task: [DESCRIPTION]
Input type: [WHAT THE MODEL RECEIVES]
Output type: [WHAT THE MODEL SHOULD PRODUCE]
Critical constraint: [THE ONE THING THAT MUST NOT GO WRONG]
Failure mode to prevent: [WHAT BAD OUTPUT LOOKS LIKE]

Generate a system prompt that:
1. Defines a clear role
2. Specifies exact output format
3. Includes 3-5 rules ranked by priority
4. Handles edge cases (empty input, ambiguous input, out-of-scope input)
5. Includes at least one negative constraint

Return only the system prompt, ready to use.
```

### Prompt Improver

```
Here is my current prompt:
---
{current_prompt}
---

It fails in this way: [DESCRIBE FAILURE]

Improve this prompt. Requirements:
1. Fix the specific failure described
2. Do not remove any working instructions
3. Add output format specification if missing
4. Add edge case handling if missing
5. Keep total rules ≤7

Return the improved prompt, then list what you changed and why.
```

---

## Evaluation Criteria Prompts

### LLM-as-Judge Template

```
You are an expert evaluator for [DOMAIN].

Evaluate the following [OUTPUT_TYPE] on these criteria:

1. **[CRITERION_1]** (weight: [W1]): [DEFINITION — what does good look like?]
2. **[CRITERION_2]** (weight: [W2]): [DEFINITION]
3. **[CRITERION_3]** (weight: [W3]): [DEFINITION]

Scoring:
- 5: Excellent — [specific description]
- 4: Good — [specific description]
- 3: Acceptable — [specific description]
- 2: Below standard — [specific description]
- 1: Unacceptable — [specific description]

## Input
[OUTPUT TO EVALUATE]

## Required Output
{
  "scores": {
    "[CRITERION_1]": {"score": int, "justification": "1 sentence"},
    "[CRITERION_2]": {"score": int, "justification": "1 sentence"},
    "[CRITERION_3]": {"score": int, "justification": "1 sentence"}
  },
  "weighted_total": float,
  "pass": boolean (true if weighted_total >= [THRESHOLD]),
  "top_improvement": "the single highest-impact fix"
}
```

### Pairwise Comparison Template

```
Compare Response A and Response B for [TASK].

## Criteria
Evaluate ONLY on:
1. [CRITERION_1]: [DEFINITION]
2. [CRITERION_2]: [DEFINITION]

## Responses
Response A:
---
{response_a}
---

Response B:
---
{response_b}
---

## Rules
- Evaluate each criterion independently
- Provide justification before verdict
- If genuinely equal on a criterion, say "tie"

## Output
{
  "[CRITERION_1]": {"winner": "A" | "B" | "tie", "justification": "1 sentence"},
  "[CRITERION_2]": {"winner": "A" | "B" | "tie", "justification": "1 sentence"},
  "overall_winner": "A" | "B" | "tie",
  "confidence": "high" | "medium" | "low"
}
```

---

## Persona Layering

### Primary + Secondary Persona

When a single role isn't enough, layer personas:

```
You are a [PRIMARY_ROLE] who also has deep expertise in [SECONDARY_DOMAIN].

When answering:
- Lead with your [PRIMARY] expertise
- Cross-reference with [SECONDARY] knowledge when it adds value
- If [PRIMARY] and [SECONDARY] perspectives conflict, flag the tension
```

Example:
```
You are a backend engineer who also has deep expertise in information security.

When reviewing API designs:
- Lead with your engineering perspective (correctness, performance, maintainability)
- Cross-reference with security knowledge (auth, injection, data exposure)
- If engineering convenience conflicts with security, flag the tension and recommend the secure option
```

---

## Output Steering Techniques

### Controlling Verbosity

| Desired length | Instruction |
|---|---|
| Ultra-short | "Reply in ≤15 words." |
| Short | "Reply in 1-2 sentences." |
| Medium | "Reply in one paragraph (3-5 sentences)." |
| Detailed | "Reply in 2-4 paragraphs with specific examples." |
| Structured | "Reply using the exact template below." |

### Controlling Confidence Expression

```
Calibrate your confidence:
- If >90% certain: state directly as fact
- If 60-90% certain: preface with "Most likely..." or "Typically..."
- If <60% certain: say "I'm not confident, but..." and suggest verification
- If <30% certain: say "I don't have enough information to answer this reliably."
```

### Forcing Concreteness

When outputs are too abstract:

```
Rules:
- Every claim must include a specific example
- Replace adjectives with metrics (not "fast" but "p99 < 200ms")
- No sentence may start with "It depends" — state the default, then the exceptions
```

### Preventing Preamble

```
Start your response with [THE FIRST WORD OF THE ACTUAL ANSWER].
Do NOT start with "Sure!", "Great question!", "Of course!", "I'd be happy to", or any preamble.
```
