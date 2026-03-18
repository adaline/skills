# LLM Evaluation Review Checklist

Score each criterion 0 (missing) or 1 (present). A production eval should score ≥8/10.

---

## 1. Criteria Defined (0 or 1)

**Pass**: Each evaluation criterion has a name, scale, and score-level definitions (what does 5 vs 3 vs 1 look like?).

**Fail**: Criteria are vague ("quality", "goodness") or undefined.

---

## 2. JSON Output Schema (0 or 1)

**Pass**: Judge prompt specifies exact JSON schema with field names and types.

**Fail**: Judge outputs free-text ratings or unstructured scores.

---

## 3. Justification Required (0 or 1)

**Pass**: Every score includes a justification field. Justification comes before or alongside the score.

**Fail**: Scores without reasoning — unreliable and unrepeatable.

---

## 4. Calibration Examples (0 or 1)

**Pass**: At least 2 calibration examples included (one good, one bad) with pre-assigned scores and explanations.

**Fail**: No calibration — judge has no anchor for score levels.

---

## 5. Bias Mitigation (0 or 1)

**Pass**: Position randomization for pairwise; verbosity caveat; independent per-criterion scoring.

**Fail**: No bias controls — results may be systematically skewed.

---

## 6. Reference Answers (0 or 1)

**Pass**: If evaluating factual correctness, reference answers are provided for comparison.

**Fail**: Factual eval without ground truth — judge will guess.

Note: Skip for creative/subjective evaluations.

---

## 7. Scale Design (0 or 1)

**Pass**: Odd-numbered scale (1-5, 1-7) with each level explicitly defined.

**Fail**: Even scale, unlabeled levels, or binary without nuance.

---

## 8. Multi-Criteria (0 or 1)

**Pass**: 3-5 independent criteria scored separately, then aggregated.

**Fail**: Single overall score — hides what's good/bad.

---

## 9. Reproducibility (0 or 1)

**Pass**: Same input scored 5 times gives std dev < 0.5. Temperature set to 0.

**Fail**: High variance across runs — eval is noisy.

---

## 10. Human Validation (0 or 1)

**Pass**: Judge scores compared against ≥10 human-scored samples. Agreement > 80%.

**Fail**: No human baseline — no idea if judge is accurate.

---

## Scoring Summary

| Score | Assessment | Action |
|-------|-----------|--------|
| 10/10 | Production ready | Ship it |
| 8-9/10 | Strong | Fix gaps, likely safe |
| 6-7/10 | Needs work | Scores may be unreliable |
| ≤5/10 | Weak | Redesign before using in production |
