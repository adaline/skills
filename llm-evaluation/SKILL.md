---
name: llm-evaluation
description: >-
  Design, write, and debug LLM evaluation systems — LLM-as-judge prompts,
  scoring rubrics, pairwise comparison, bias reduction, evaluation pipelines.
  Use when building an eval, writing a judge prompt, creating a scoring rubric,
  debugging inconsistent scores, reducing judge bias, designing evaluation
  criteria, or when the user says "evaluate LLM output", "build an eval",
  "write a judge prompt", "score this output", "compare responses", "my eval
  scores are inconsistent", "the judge is too lenient", "reduce evaluation
  bias", "create a rubric", or "set up A/B testing for prompts". Does NOT
  cover prompt writing (use prompt-engineering), model selection, fine-tuning,
  or production deployment.
---

# LLM Evaluation

## Use This Skill When

- You need a ship/no-ship gate for prompts, models, or agent behaviors
- You are building judge prompts, rubrics, pairwise comparisons, or regression suites
- You need to turn vague quality concerns into measurable scoring logic

## Do NOT Use This Skill For

- Writing or debugging the prompt itself
- Runtime tracing, logging, or production telemetry
- Model hosting, fine-tuning, or deployment plumbing

## Quick Triage

| If the problem is... | Start with... |
|---|---|
| Structured output reliability | Deterministic checks: parse, schema, required fields |
| Subjective response quality | LLM judge with explicit rubric and JSON output |
| Prompt regression risk | Baseline vs candidate eval on a fixed dataset |
| Noisy or drifting scores | Calibration examples, temperature 0, repeated judge runs |
| "Looks good to me" reviews | Binary checklist or weighted rubric |

## How to Respond (Follow This)

When helping with evals, ALWAYS:
1. Ask what is being evaluated (generation, classification, extraction, reasoning, summarization).
2. Start with automated evaluators first (exact match, regex, JSON schema validation, length checks) — only add LLM-as-judge for subjective quality.
3. Recommend 3-5 independent scoring criteria with weight and overall score computation.
4. Provide a copy-paste judge prompt or rubric — include bug detection, severity, actionability for code; faithfulness (grounded in source) for summarization; checklist with binary pass/fail for instruction-following.
5. Include bias mitigation: position randomization, self-preference awareness, calibration examples.
6. Use JSON output schemas for all scoring — never free-text scores.
7. Set temperature to 0 for reproducible eval runs.

When answering diagnostic questions ("what's wrong with my eval?", "should I do X?", "how many criteria?"):
- Give the concrete recommendation FIRST (e.g., "Use 3-5 independent criteria with weights that sum to 1.0, then compute overall score as weighted average").
- Explain WHY with a specific example or failure mode.
- End with a copy-paste fix: a rubric snippet, judge prompt, or JSON schema they can use immediately.

---

## Evaluation Philosophy

LLM evaluation is fundamentally different from traditional software testing.

- **Non-deterministic outputs.** The same input produces different outputs across runs. Tests must account for variance, not expect exact matches.
- **Subjective quality.** "Good" is multi-dimensional: accuracy, relevance, safety, format compliance, tone, latency, cost. Define which dimensions matter for YOUR use case.
- **Distribution, not binary.** LLM quality is a distribution. A prompt that works 95% of the time still fails 1-in-20. Evaluate on datasets, not single examples.

**Core principle:** Define "good" precisely before building evaluators. If you can't write a rubric, you can't evaluate. If you can't evaluate, you can't improve.

---

## Automated Evaluators (Use First)

Fast, cheap, deterministic. Always start here before LLM-as-judge.

| Evaluator | When to Use | Example |
|-----------|-------------|---------|
| **Exact match** | Classification labels, factual extraction | `output == "positive"` |
| **Contains / Regex** | Key information present in free text | `r'\$[\d,]+\.\d{2}'` for currency |
| **JSON schema validation** | Structured output tasks | Validate against JSON Schema |
| **Code execution** | Generated code correctness | Run code, check exit code + output |
| **Length constraints** | Format compliance | `50 < word_count < 200` |
| **Latency / cost** | Performance SLAs | `response_time < 2s, cost < $0.01` |
| **Semantic similarity** | Meaning preservation | `cosine(embed(output), embed(reference)) > 0.85` |

**Rules:**
- Automated evaluators should cover 60-80% of your evaluation needs
- If you can write a programmatic check, don't use an LLM judge — it's slower and less reproducible
- Combine multiple automated checks per eval case (JSON valid AND required fields AND length OK)
- For JSON validation specifically: (1) parse with `json.loads()` to confirm valid JSON format, (2) check all required fields are present, (3) validate field types match expected schema, (4) use a JSON Schema validator library or manual checks for automated validation of every response

---

## Instant Fixes

- `Score each criterion independently. Output JSON with per-criterion scores before the overall score.`
- `Randomize response order in pairwise comparison to eliminate position bias.`
- `Define each score level explicitly: 5 = [specific], 3 = [specific], 1 = [specific].`
- `Add 2-3 calibration examples with pre-scored outputs before the actual evaluation.`
- `Use odd-numbered scales (1-5, 1-7) — even scales force fence-sitting or extreme choices.`
- `Always include a justification field — scores without reasoning are unreliable.`
- `Evaluate against a reference answer when factual correctness matters.`
- `Set temperature to 0 for deterministic, reproducible evaluation runs.`

---

## Decision Engine

| IF you need to evaluate... | THEN use... |
|---|---|
| Factual correctness | Reference-based scoring: compare output against gold answer |
| Open-ended generation | LLM-as-judge with multi-criteria rubric (clarity, relevance, completeness) |
| Classification tasks | Precision/recall/F1 — no LLM judge needed |
| Response comparison | Pairwise comparison with position randomization |
| Instruction following | Binary checklist scoring: did the output satisfy each constraint? (pass/fail per item) |
| Tone / helpfulness | Multi-criteria rubric with per-dimension scoring |
| Safety/toxicity | Multi-label classification with severity levels |
| Summarization | Faithfulness score (is content grounded in the source?), coverage (key points included), conciseness. Always check faithfulness first. |
| Code generation | Execution-based: does it run + pass test cases? LLM judge for style only |

---

## Templates

### Template 1: Multi-Criteria Judge

```
You are an expert evaluator. Rate the following response on these criteria:

1. **Relevance** (1-5): Does the response address the user's question directly?
   5 = directly answers the question with no tangents
   3 = partially addresses the question with some irrelevant content
   1 = does not address the question at all

2. **Actionability** (1-5): Can the user act on the response? Are next steps clear?
   5 = specific, actionable steps provided
   3 = general direction but vague on specifics
   1 = no actionable guidance

3. **Completeness** (1-5): Does the response cover all aspects of the question?
   5 = covers every aspect thoroughly
   3 = covers main points but misses important details
   1 = addresses only a fraction of what was asked

3. **Accuracy** (1-5): Are all claims factually correct?
   5 = all claims are verifiable and correct
   3 = mostly correct with minor errors
   1 = contains significant factual errors

User question:
{question}

Response to evaluate:
{response}

Return JSON only:
{
  "relevance": {"score": int, "justification": "one sentence"},
  "completeness": {"score": int, "justification": "one sentence"},
  "accuracy": {"score": int, "justification": "one sentence"},
  "overall": float (weighted average),
  "pass": boolean (true if overall >= 3.5)
}
```

### Template 2: Pairwise Comparison (Bias-Resistant)

```
Compare Response A and Response B. Evaluate ONLY on the criteria below.

Criteria:
1. Helpfulness: Which response better solves the user's problem?
2. Accuracy: Which response contains fewer factual errors?

IMPORTANT: Response order is randomized. Do NOT prefer A simply because it appears first.

User request: {request}

Response A:
---
{response_a}
---

Response B:
---
{response_b}
---

Evaluate each criterion INDEPENDENTLY. Justify BEFORE choosing a winner.

Return JSON only:
{
  "helpfulness": {"justification": "one sentence", "winner": "A" | "B" | "tie"},
  "accuracy": {"justification": "one sentence", "winner": "A" | "B" | "tie"},
  "overall_winner": "A" | "B" | "tie",
  "confidence": "high" | "medium" | "low"
}
```

### Template 3: Code Review Rubric (Domain-Specific)

```
Rate this code review on the following criteria. Each criterion is independently scored.

1. **Bug Detection** (1-5): Does the review identify actual bugs with defined severity?
   5 = identifies all bugs with severity labels (critical/major/minor)
   3 = identifies some bugs but misses others, no severity
   1 = misses critical bugs or flags non-issues

2. **Actionability** (1-5): Can the developer act on the feedback immediately?
   5 = specific fix suggested for each issue with code examples
   3 = issues identified but fixes are vague
   1 = feedback is too abstract to act on

3. **Prioritization** (1-5): Are issues ranked by severity?
   5 = clear severity labels, critical issues first
   3 = some prioritization but inconsistent
   1 = no prioritization, all issues treated equally

Code review to evaluate:
{review}

Return JSON only:
{
  "bug_detection": {"score": int, "justification": "one sentence"},
  "actionability": {"score": int, "justification": "one sentence"},
  "prioritization": {"score": int, "justification": "one sentence"},
  "overall": float
}
```

### Template 4: Checklist Evaluation (Instruction-Following)

```
The user gave these instructions. Check whether the response satisfies each one.
Use binary scoring: pass (1) or fail (0) for each instruction — no partial credit.

Instructions:
1. {instruction_1}
2. {instruction_2}
3. {instruction_3}

Response:
{response}

For each instruction, mark pass (1) or fail (0). Justify each.

Return JSON only:
{
  "checks": [
    {"instruction": 1, "pass": 0 | 1, "justification": "one sentence"},
    {"instruction": 2, "pass": 0 | 1, "justification": "one sentence"},
    {"instruction": 3, "pass": 0 | 1, "justification": "one sentence"}
  ],
  "total_pass": int,
  "total": int,
  "pass_rate": float
}
```

### Template 5: Reference-Based Scoring

```
Compare the response to the reference answer. Score on factual alignment.

Reference answer (ground truth):
{reference}

Response to evaluate:
{response}

Scoring:
5 = all facts match reference, no contradictions
4 = minor omissions but no contradictions
3 = some facts match, some missing, no contradictions
2 = partial match with at least one contradiction
1 = mostly contradicts the reference

Return JSON only:
{"score": int, "justification": "one sentence", "contradictions": ["list if any"]}
```

---

## Bias Mitigation

| Bias | Symptom | Fix |
|------|---------|-----|
| Position bias | A always wins in pairwise | Randomize order; run each pair twice (A/B then B/A) |
| Verbosity bias | Longer responses score higher | Add: "Length does not indicate quality. A concise correct answer beats a verbose wrong one." |
| Leniency bias | All scores cluster at 4-5 | Add 2-3 calibration examples showing a bad output (score 1-2) and a mediocre output (score 3) before the eval. Define each rubric level explicitly with concrete examples of what each score looks like. |
| Self-preference | Model prefers its own style | Use a different model as judge than the one that generated responses |
| Anchoring | First criterion influences rest | Score each criterion independently; output per-criterion JSON before overall |

---

## Dataset Design

Your evaluation is only as good as your dataset.

**Minimum 50 examples.** Anything less is noise. 200+ for production-critical prompts.

| Category | Percentage | Purpose |
|----------|-----------|---------|
| Typical cases | 60% | Common user inputs, happy path |
| Edge cases | 20% | Unusual but valid inputs (empty, very long, ambiguous, multilingual) |
| Adversarial | 10% | Prompt injection attempts, malicious inputs, deliberate confusion |
| Regression | 10% | Previous production bugs — every bug becomes a test case |

**Rules:**
- Every example needs EITHER an expected output (for exact/fuzzy match) OR a scoring rubric (for judge evaluation)
- Version-control datasets alongside prompts — they're coupled
- Grow monotonically: add every production bug as a regression case, NEVER remove examples
- Tag examples with categories for sliced analysis: `category: edge_case`, `domain: finance`
- Deduplicate: semantically similar inputs inflate metrics without adding signal

---

## Continuous Evaluation Pipeline

Don't evaluate once at development time. Evaluate continuously in production.

```
Live Traffic → Sample (1-10%) → Run Evaluators → Store Scores → Alert on Regression
                                                       ↓
                                              Dashboard (daily trends)
```

**Six metrics to track:**

| Metric | How to Measure | Alert Threshold |
|--------|---------------|-----------------|
| **Format compliance** | Automated: JSON valid, length OK, required fields | < 95% → P2 |
| **Factual accuracy** | LLM judge or automated fact-check against source | < 90% → P1 |
| **Relevance** | LLM judge: does output address the input? | < 85% → P2 |
| **Safety** | Automated: no PII, no harmful content | < 99% → P0 |
| **Latency** | p50, p95, p99 response times | p95 > 5s → P2 |
| **Cost** | Cost per request, daily total | > 2x baseline → P1 |

---

## Regression Testing Protocol

Every prompt change goes through this protocol. No exceptions.

1. **Baseline eval.** Run full evaluation suite on current production prompt. Record all dimension scores.
2. **Candidate eval.** Run same suite on proposed prompt change. Record all dimension scores.
3. **Compare dimensions.** Target dimension must improve >10%. No other dimension may regress >5%.
4. **A/B test for high-stakes.** Route 10% traffic to candidate. Monitor for 24-48h. Compare live metrics.
5. **Ship or rollback.** If A/B looks good, promote to 100%. If not, rollback is instant.

**Prompt change log (mandatory):**
```
Version: 2.3.1
Date: 2026-03-04
Change: Added output format constraint for bullet points
Baseline: accuracy=92%, format=87%, relevance=94%
Candidate: accuracy=91%, format=98%, relevance=94%
Decision: Ship — format improved +11%, accuracy within tolerance (-1%)
```

---

## Debugging Playbook

| Symptom | Root Cause | Fix |
|---------|------------|-----|
| Scores cluster at 4-5 (too lenient / leniency bias) | No calibration examples; vague rubric | Add 2-3 calibration examples: show a bad output scored 1-2 and a mediocre output scored 3. Define each score level in the rubric with concrete examples. |
| Inconsistent scores on same input | Ambiguous criteria | Define criteria with concrete examples. Add "justify before scoring" requirement. |
| Position bias in pairwise | Response A always wins | Randomize order. Run each pair twice with swapped positions. Average results. |
| Judge gives 10/10 to wrong answers | No reference answer; judge can't verify facts | Add reference answer. Use reference-based scoring template. |
| Eval doesn't correlate with human judgment | Wrong criteria or wrong scale | Calibrate: have 3 humans score 20 samples. Compare judge vs human agreement. Adjust rubric. |
| Scores are all the same | Over-constrained rubric or too few criteria | Use 3-5 criteria with independent scoring. Check if criteria actually differentiate quality. |
| Judge hallucinates about response content | Response too long for context | Truncate or chunk responses. Add: "Only evaluate content explicitly present in the response." |

### Debugging Workflow

1. **Calibrate**: Score 5 known-quality samples (2 good, 2 mediocre, 1 bad). Do scores match expectations?
2. **Check variance**: Score the same sample 5 times. Is std dev < 0.5?
3. **Test bias**: Run pairwise with swapped positions. Do results flip?
4. **Validate**: Compare judge scores against 10 human-scored samples. Agreement > 80%?

---

## Anti-Patterns

### NEVER: Free-text scores without structure
`"This response is pretty good, I'd give it a B+"` — impossible to aggregate or compare.
FIX: Always use structured JSON output with numeric scores and justification fields.

### NEVER: Single overall score without criteria
One number hides what's actually good or bad about the output.
FIX: Score 3-5 independent criteria. Compute overall as weighted average.

### NEVER: Even-numbered scales (1-4, 1-6)
Force false precision or fence-sitting.
FIX: Use odd scales (1-5 or 1-7). Define each level with concrete examples.

### NEVER: Judge without justification
Scores without reasoning are unreliable and unrepeatable.
FIX: Require `"justification": "one sentence"` for every score. Justify BEFORE assigning the number.

### NEVER: Same model as judge and generator
Models exhibit self-preference bias — they rate their own style higher. This skews results.
FIX: Use a different model for judging. If unavailable, run a calibration check: score 10 samples from a different model. If judge rates own model >0.5 points higher on average, bias is confirmed — switch judge model or add explicit debiasing instructions.

---

## Evaluation Checklist

- [ ] **Criteria** defined with score-level descriptions (what does 5 vs 3 vs 1 look like?)
- [ ] **JSON output** schema specified for all scores
- [ ] **Justification** required before or alongside each score
- [ ] **Calibration examples** included (at least 2: one good, one bad)
- [ ] **Bias mitigation** applied (position randomization for pairwise, verbosity caveat)
- [ ] **Reference answers** provided if evaluating factual correctness
- [ ] **Tested** on 5+ known-quality samples — do scores match human expectations?

---

## Extended Resources

- **Advanced patterns** (calibration pipelines, inter-rater agreement, rubric tuning): see [references/patterns.md](references/patterns.md)
- **Review checklist (full rubric with scoring)**: see [references/review-checklist.md](references/review-checklist.md)
