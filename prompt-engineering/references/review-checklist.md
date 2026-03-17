# Prompt Review Checklist — Full Rubric

Score each criterion 0 (missing) or 1 (present). A production prompt should score ≥8/10.

---

## 1. Output Format (0 or 1)

**Pass**: The prompt specifies the exact output structure (JSON schema, markdown template, CSV columns, etc.) with field names and types.

**Fail**: Output format is vague ("return a summary") or absent.

GOOD:
```
Return JSON:
{
  "category": "bug" | "feature" | "question",
  "priority": 1-5,
  "summary": "string, max 20 words"
}
```

BAD:
```
Tell me what category this is and how important it is.
```

---

## 2. Role Definition (0 or 1)

**Pass**: The prompt defines who the model is, with a scoped expertise area.

**Fail**: No role, or role is generic ("you are a helpful assistant").

GOOD: `You are a database performance engineer specializing in PostgreSQL query optimization.`

BAD: `You are a helpful AI assistant.`

---

## 3. Task Clarity (0 or 1)

**Pass**: The task is stated in one clear sentence. A reader knows exactly what to produce.

**Fail**: Task is spread across multiple paragraphs, or is ambiguous.

GOOD: `Classify each support ticket into exactly one category and assign a severity score.`

BAD: `Look at these tickets and help me understand them and maybe sort them somehow.`

---

## 4. Constraint Quality (0 or 1)

**Pass**: Constraints are in a numbered list, ≤7 items, ordered by priority.

**Fail**: Constraints are in prose, >7 items, or have no clear priority.

GOOD:
```
Rules:
1. Use only information from the provided document
2. Maximum 3 sentences per response
3. Cite the paragraph number for each claim
```

BAD:
```
Make sure you're accurate and also try to keep things concise
and always cite your sources if possible and be professional.
```

---

## 5. Edge Case Handling (0 or 1)

**Pass**: The prompt explicitly states what to do for empty input, ambiguous input, and out-of-scope requests.

**Fail**: No edge case handling — model will improvise (badly).

GOOD:
```
Edge cases:
- If input is empty: return {"error": "no input provided"}
- If input language is not English: return {"error": "unsupported language", "detected": "[lang]"}
- If uncertain about classification: use category "unknown" and set confidence < 0.5
```

BAD: *(no mention of edge cases)*

---

## 6. Negative Constraints (0 or 1)

**Pass**: The prompt explicitly states what NOT to do (at least 1 negative constraint).

**Fail**: Only positive instructions — model may drift into unwanted behaviors.

GOOD: `Do NOT include code examples. Do NOT apologize. Do NOT restate the question.`

BAD: *(only "do" instructions, no "don't" instructions)*

---

## 7. Examples (0 or 1)

**Pass**: ≥2 input/output examples provided, including at least 1 edge case.

**Fail**: No examples, or only happy-path examples.

Note: Skip this criterion for extremely simple tasks where the output format alone is sufficient.

---

## 8. Grounding (0 or 1)

**Pass**: If the task requires factual accuracy, the prompt includes grounding instructions ("only use provided context", "cite sources", "say I don't know if unsure").

**Fail**: Task requires facts but prompt allows unconstrained generation.

Note: Skip this criterion for creative/generative tasks where grounding isn't relevant.

GOOD: `Answer ONLY using the provided documentation. If the answer is not in the docs, say: "Not covered in the provided documentation."`

BAD: `Answer the user's question about our product.` *(no grounding — will hallucinate)*

---

## 9. Length Control (0 or 1)

**Pass**: Output length is constrained (word count, sentence count, or "return only X").

**Fail**: No length guidance — model defaults to verbose.

GOOD: `Return a summary in exactly 2 sentences.`

BAD: `Summarize this.` *(could be 1 sentence or 10 paragraphs)*

---

## 10. Empirical Testing (0 or 1)

**Pass**: You've run the prompt ≥5 times and ≥4/5 outputs are acceptable.

**Fail**: Prompt is untested or has <80% acceptable rate.

### Testing Protocol

1. Run the prompt 5 times with the same input
2. Run with 3 different representative inputs
3. Run with 1 adversarial / edge-case input
4. Score: acceptable outputs / total runs
5. Target: ≥80% pass rate on all input types

---

## Scoring Summary

| Score | Assessment | Action |
|-------|-----------|--------|
| 10/10 | Production ready | Ship it |
| 8-9/10 | Strong | Fix missing items, likely safe to ship |
| 6-7/10 | Needs work | Significant risk of inconsistent outputs |
| 4-5/10 | Weak | Will produce unreliable outputs |
| ≤3/10 | Draft quality | Rewrite from a template |

---

## Quick Fixes by Missing Criterion

| Missing | 30-Second Fix |
|---------|---------------|
| Output format | Append a JSON schema or markdown template |
| Role | Prepend `You are a [specific role] specializing in [domain].` |
| Task clarity | Rewrite as one imperative sentence |
| Constraints | Convert prose to numbered list, cut to ≤7 |
| Edge cases | Add 3 lines: empty, ambiguous, out-of-scope |
| Negative constraints | Add 1-2 "Do NOT..." lines |
| Examples | Add 2 input→output pairs + 1 edge case |
| Grounding | Add "Only use provided context. Say 'I don't know' if unsure." |
| Length control | Add "Maximum N sentences" or "Return only the [X]" |
| Testing | Run 5x. If <4 pass, iterate on weakest criterion |
