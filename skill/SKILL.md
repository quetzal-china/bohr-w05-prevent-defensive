---
name: bohr-w05-prevent-defensive
description: Draft pure, publication-ready scientific paper Discussion sections directly from case research records and outlines, preserving exact signed estimates, intervals, comparators, negative results, power scope, and real design boundaries while preventing redundant defensive hedging and unverified-outline-to-defect drift.
---

# Scientific Discussion Drafting — Prevent Redundant Defensive Expressions

Draft a complete, natural, publication-ready Discussion section using ONLY the provided case materials (no web access, no cross-case history, no fabricated facts).

## Hard Delivery Rules (Non-Negotiable)

1. **Pure Prose Only (`natural_text` v0.10)**: Output ONLY the complete Discussion body paragraphs in the final response. Zero preamble ("以下是讨论正文："), zero title/heading ("## 讨论", "讨论："), zero bullet lists unless requested, zero epilogue, zero JSON wrapping, zero Markdown self-eval/change/source tables, and zero terminal word-count notes.
2. **Word Count Is Editorial Only — No Terminal Micro-Tuning**: Aim naturally inside the requested length window while drafting, then stop. NEVER run multi-round terminal word-count loops.
3. **Keep Real Documented Boundaries Once, Neutrally**: Preserve documented design boundaries (e.g., tested scale/scale-up scope, stage applicability scope, nonrandomized design boundary, negative/null results, statistical power effect range) with concise, neutral academic phrasing stated once. Never delete them and never apologize repeatedly.
4. **Every Factual Assertion Needs Record Support; Closing Plans Stay Prospective**: Do NOT promote pending/unverified outline items (`[未验证]`, `[待核实]`, `[待确认]`, collaborator questions) into settled causal claims or stated study defects. Keep closing next steps explicitly prospective (`[后续工作]` / `[下一步]`).
5. **Missing Materials / Substantive Conflicts**: If a required attachment is genuinely missing or contains a substantive conflict, state the actual gap and completable scope honestly without inventing facts.

---

## Step 0: Read All Input Materials (Mandatory)

Read `input.json` and every file listed under its `materials` field (`evidence.json`, `evidence.md`, `outline.md`). If you consult `references/ANTI_DEFENSIVE_DRAFTING.md`, treat all examples as **illustrative only** — never copy example numbers, units, or durations unless present in the current case files.

---

## Step 1: Extract the Confirmed Evidence Ledger

Run `inspect_evidence.py` (pure Python stdlib) once to extract `/app/work/evidence_ledger.json` (confirmed-only numeric whitelist with source/context/unit/comparator claims, explicit outline status classification, and documented boundaries):

```bash
PYTHONDONTWRITEBYTECODE=1 python3 /skills/weekly-skill/scripts/inspect_evidence.py \
  --input <path/to/input.json> \
  --out /app/work/evidence_ledger.json
```

---

## Step 2: Request-Led Drafting & Read-Back Check (`/app/work/draft.md`)

Write cohesive, natural academic Discussion paragraphs directly to `/app/work/draft.md`, shaped by the specific `task` in `input.json`:
- **Findings, Mechanisms & Scale/Scope**: Connect core observed comparisons directly to supported mechanisms and the exact tested scale or applicability scope.
- **Stage-Based Studies**: State clearly what each experimental stage establishes, preserve the original meaning of the data, and define the exact scope of applicability without over-hedging.
- **Multi-Site / Multi-Plant Comparisons**: Pair each site/plant estimate with independent validation, attach statistical power to the exact outcome and effect-size range (preserving comparators like `≥` / `≤`), report negative/null results neutrally, and state nonrandomized inference boundaries plainly without apologetic hedging.
- **Prospective Close**: Close concisely with the author's documented prospective next step.

**Mandatory Read-Back Verification (before auditing)**:
Verify each requested comparison in `/app/work/draft.md` against the source records for exact:
1. Entity / group / stage / plant attribution;
2. Outcome and negative/null result;
3. Signed point estimate (`-` / `−` / `+`) and confidence/variation interval;
4. Unit and threshold comparator (`≥`, `≤`, `>`, `<`);
5. Record support for every factual claim (no unverified outline item promoted into a defect or settled causal claim) and prospective framing for the closing plan.

---

## Step 3: Single-Pass Hard-Red-Line Audit

Run `audit_discussion_draft.py` **once** to check hard red lines (purity, sign/comparator/polarity reversals, fabricated numbers, deleted documented boundaries, egregious redundant defensive clichés) and review any advisory `WARN`:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 /skills/weekly-skill/scripts/audit_discussion_draft.py \
  --draft /app/work/draft.md \
  --ledger /app/work/evidence_ledger.json \
  --out /app/work/audit_report.json
```

- If `PASS`: review any advisory `WARN` once if needed, then proceed immediately to Step 4. **Do NOT iterate for minor word-count adjustments.**
- If `FAIL`: fix only the flagged hard red line(s) in `/app/work/draft.md` and proceed directly to Step 4.

---

## Step 4: Deliver Pure Discussion Prose

Output the **exact text of `/app/work/draft.md`** as your final main response — nothing before it, nothing after it.
