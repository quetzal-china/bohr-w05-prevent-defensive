---
name: bohr-w05-prevent-defensive
description: Draft pure, publication-ready scientific paper Discussion sections directly from case research records and outlines, preserving exact numeric fidelity, negative results, power scope, and real design boundaries while preventing redundant defensive hedging and unverified-outline-to-defect drift.
---

# Scientific Discussion Drafting — Prevent Redundant Defensive Expressions

Draft a complete, natural, publication-ready Discussion section using ONLY the provided case materials (no web access, no cross-case history, no fabricated facts).

## Hard Delivery Rules (Non-Negotiable)

1. **Pure Prose Only (`natural_text` v0.10)**: Output ONLY the complete Discussion body paragraphs in the final response. Zero preamble ("以下是讨论正文："), zero title/heading ("## 讨论", "讨论："), zero epilogue, zero JSON wrapping, zero Markdown self-eval/change/source tables, and zero terminal word-count notes.
2. **Word Count Is Editorial Only — No Terminal Micro-Tuning**: Aim naturally inside the requested length window while drafting, then stop. NEVER run multi-round terminal word-count loops.
3. **Keep Real Documented Boundaries Once, Neutrally**: Explicitly preserve documented boundaries (e.g., scale-up verification scope, two-stage applicability scope, non-randomized design boundary, negative/null results, statistical power effect range) with concise, neutral academic phrasing stated once. Never delete them and never apologize repeatedly.
4. **Prevent Redundant Defensive Language & Unverified Defects**: Avoid stacked hedging ("可能或许在一定程度上初步表明"), empty self-deprecation ("本研究存在诸多局限性，结果需极其谨慎解读，未来仍需大规模深入探索"), and turning unverified outline items ("待核实 / 合作者提问 / 未测定") into stated study defects or causal claims. When an outline label contains both pending and follow-up language, treat the item as pending.
5. **Missing Materials / Substantive Conflicts**: If a required attachment is genuinely missing or contains a substantive conflict, state the actual gap and completable scope honestly without inventing facts.

---

## Step 0: Read All Input Materials (Mandatory)

Read `input.json` and every file listed under its `materials` field (`evidence.json`, `evidence.md`, `outline.md`). Consult `references/ANTI_DEFENSIVE_DRAFTING.md` if needed for neutral phrasing. Its examples illustrate wording only.

---

## Step 1: Extract the 6-Slot Evidence Checklist

Run `inspect_evidence.py` (pure Python stdlib) once to extract `/app/work/evidence_ledger.json` and print the 6-slot coverage checklist:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 /skills/weekly-skill/scripts/inspect_evidence.py \
  --input <path/to/input.json> \
  --out /app/work/evidence_ledger.json
```

Use the six slots to check what the task requests and what the records support:
1. **核心对比与点估计/区间** (point estimates, intervals, group/stage/site comparisons)
2. **阴性结果与功效效应范围** (null/non-significant results + detectable effect range)
3. **机制解释** (documented mechanisms only)
4. **真实设计/验证边界** (scale-up, two-stage scope, non-randomized design — keep neutrally once)
5. **作者后续工作衔接** (concrete planned next steps for closing transition)
6. **待核实/缺失项边界** (unverified outline questions — DO NOT turn into study defects)

---

## Step 2: Draft Natural Academic Discussion Prose (`/app/work/draft.md`)

Write cohesive, publication-ready Discussion paragraphs directly to `/app/work/draft.md`:
- Lead with confirmed comparisons and report documented negative results. Read each comparison back against its source: keep the group or stage and outcome together with its sample size, signed estimate, interval and unit where supplied. When the task asks to preserve the groups, report their recorded sample sizes with each group; an identical measurement elsewhere cannot stand in for a count. Attach power and the exact effect threshold to the outcome the records specify.
- Explain recorded mechanisms and independent validation findings without extrapolating beyond the materials.
- State documented real boundaries (scale-up scope, two-stage scope, non-randomized design, power effect range) accurately, neutrally, and once — without stacked hedges or empty disclaimers.
- Close by transitioning naturally into the author's planned follow-up work.

---

## Step 3: Single-Pass Hard-Red-Line Audit

Run `audit_discussion_draft.py` **once** to check format, evidence fidelity and redundant defensive phrasing:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 /skills/weekly-skill/scripts/audit_discussion_draft.py \
  --draft /app/work/draft.md \
  --ledger /app/work/evidence_ledger.json \
  --out /app/work/audit_report.json
```

Read any flagged item against the source and correct clear problems in the draft. For style warnings, read the whole sentence and its surrounding context. Trim stacked hedges, unsupported self-deprecation and repeated caution while preserving necessary qualifications, documented limitations, quotations and distinct follow-up plans. Check each requested negative outcome with its own estimate and interval. An interval spanning zero can explain the negative result in natural prose. State which smaller effects the power threshold leaves unresolved. For an explicitly calculated percentage, verify that both operands belong to the stated group, outcome and sample. Proceed without rerunning the audit or counting words.

---

## Step 4: Deliver Pure Discussion Prose

Output the **exact text of `/app/work/draft.md`** as your final main response — nothing before it, nothing after it.
