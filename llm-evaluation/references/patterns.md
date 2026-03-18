# Advanced LLM Evaluation Patterns

## Table of Contents
1. [Calibration Pipelines](#calibration-pipelines)
2. [Inter-Rater Agreement](#inter-rater-agreement)
3. [Multi-Judge Ensembles](#multi-judge-ensembles)
4. [Evaluation-Driven Development](#evaluation-driven-development)
5. [Domain-Specific Rubrics](#domain-specific-rubrics)

---

## Calibration Pipelines

### Step-by-Step Calibration

1. Select 10-20 representative outputs spanning quality spectrum.
2. Have 2-3 humans score them independently using your rubric.
3. Compute inter-rater agreement (Cohen's kappa or Krippendorff's alpha).
4. If agreement < 0.7: refine rubric definitions until agreement improves.
5. Use agreed-upon scores as calibration examples in your judge prompt.

### Calibration Example Template

```
Before evaluating, review these calibrated examples:

Example 1 (Score: 5/5 — Excellent):
Question: "What causes rain?"
Response: "Rain forms when water vapor in the atmosphere condenses into droplets..."
Why 5: Directly answers the question, scientifically accurate, concise.

Example 2 (Score: 2/5 — Below standard):
Question: "What causes rain?"
Response: "Rain is water that falls from the sky. It happens a lot in some places."
Why 2: Technically not wrong but doesn't explain the mechanism. Vague.

Now evaluate the following with the same standards:
```

---

## Inter-Rater Agreement

### When to Measure
- Before deploying any automated eval to production.
- After changing rubric definitions.
- When judge scores don't match intuition.

### How to Measure

```python
from sklearn.metrics import cohen_kappa_score

human_scores = [5, 3, 4, 2, 5, 3, 4, 1, 5, 4]
judge_scores = [5, 4, 4, 2, 5, 3, 3, 1, 4, 4]

kappa = cohen_kappa_score(human_scores, judge_scores)
# kappa > 0.8: excellent agreement
# kappa 0.6-0.8: good agreement
# kappa < 0.6: rubric needs refinement
```

---

## Multi-Judge Ensembles

### When to Use
- High-stakes evaluations where single-judge error is costly.
- When individual judge variance is high (std dev > 1.0 on a 1-5 scale).

### Pattern: Majority Vote (Classification)

```
Run 3 independent judges on same input.
Final label = majority vote.
If all 3 disagree: flag for human review.
```

### Pattern: Score Averaging (Numeric)

```
Run 3 judges. Discard any outlier (> 2 std dev from mean).
Final score = average of remaining scores.
If std dev > 1.0: flag for human review.
```

---

## Evaluation-Driven Development

### Workflow

1. Define evaluation criteria BEFORE writing the prompt.
2. Create 10 test cases with expected quality levels.
3. Write the prompt.
4. Run eval. If avg < target, iterate on prompt.
5. Lock the eval. Ship the prompt.

### Key Rule
Never change the eval to make the prompt pass. Change the prompt to pass the eval. If the eval is genuinely wrong, recalibrate with humans first.

---

## Domain-Specific Rubrics

### Customer Support

```
1. Resolution (1-5): Does the response resolve the customer's issue?
   5 = fully resolves with clear next steps
   3 = partially addresses but customer needs follow-up
   1 = does not address the issue at all

2. Tone (1-5): Is the response professional and empathetic?
   5 = warm, professional, acknowledges frustration
   3 = professional but robotic
   1 = rude, dismissive, or inappropriate

3. Accuracy (1-5): Is the information provided correct?
   5 = all information verified and correct
   3 = mostly correct with minor gaps
   1 = provides incorrect information
```

### Code Review

```
1. Bug Detection (1-5): Does the review identify actual bugs?
   5 = identifies all bugs with correct explanations
   3 = identifies some bugs, misses others
   1 = misses critical bugs or flags non-issues

2. Actionability (1-5): Can the developer act on the feedback?
   5 = specific fix suggested for each issue
   3 = issues identified but fixes are vague
   1 = feedback is too abstract to act on

3. Prioritization (1-5): Are issues ranked by severity?
   5 = clear severity labels, critical issues first
   3 = some prioritization but inconsistent
   1 = no prioritization, all issues treated equally
```

### Summarization

```
1. Faithfulness (1-5): Is the summary grounded in the source?
   5 = every claim traceable to source, no additions
   3 = mostly faithful with minor unsupported claims
   1 = contains fabricated information

2. Coverage (1-5): Does the summary capture key points?
   5 = all key points included
   3 = main point captured, secondary points missing
   1 = misses the main point entirely

3. Conciseness (1-5): Is the summary appropriately brief?
   5 = no redundancy, every sentence adds value
   3 = some redundancy but acceptable length
   1 = excessively verbose or repetitive
```
