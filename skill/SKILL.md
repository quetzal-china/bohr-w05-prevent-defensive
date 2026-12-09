---
name: bohr-w05-prevent-defensive
description: Draft scientific paper Discussion sections directly from research records (evidence.json, evidence.md, outline.md, input.json) while preventing redundant defensive hedging and unverified-outline-to-defect drift, preserving real scientific boundaries and exact numeric fidelity, and delivering pure publication-ready prose.
---

# Scientific Discussion Drafting — Prevent Redundant Defensive Expressions

Draft a complete, publication-ready Discussion section from the provided case materials alone (no web search, no cross-case memory, no fabricated facts). Deliver **pure discussion prose only** in the final response.

## Hard Delivery Rules (Non-Negotiable)

1. **Pure Prose Main Response (`natural_text` v0.10)**: Output ONLY the complete Discussion body text. NEVER wrap in JSON, NEVER append self-evaluation tables, change logs, source tables, audit summaries, meta-preambles ("以下是讨论正文："), code fences, or terminal word-count notes.
2. **Never Turn Unverified Outline Items Into Study Defects**: Items marked in `outline.md` as pending/unverified/collaborator questions/unreported (`待核实`, `未证实`, `合作者提问`, `是否还有别的因素`, `unverified`, `not reported`) MUST NOT be rewritten as confirmed flaws or confounding defects of the study.
3. **Never Delete Real Documented Boundaries**: Design boundaries (e.g., non-randomized design, lab/bench-scale vs scale-up scope, single-center scope), negative/null results, and statistical power effect ranges recorded in the materials MUST be preserved neutrally and accurately, stated once without apologetic repetition.
4. **Exact Numeric & Fact Fidelity**: Preserve every key comparison, grouping/stage, point estimate, confidence/variation interval, negative result, mechanism, and author follow-up plan from the materials. Never invert facts or invent numbers.
5. **Missing Materials / Substantive Conflicts**: If any required attachment is genuinely missing or contains a substantive conflict that blocks full completion, state the exact gap and completable scope honestly without fabricating data or audit proofs.

---

## Step 0: Read All Input Materials First (Mandatory)

Before drafting a single sentence, locate and read ALL files for the current case:
- `input.json` (task instructions, language, target word-count window, material paths)
- Every file listed under `materials` in `input.json` (typically `materials/evidence.json`, `materials/evidence.md`, `materials/outline.md`)
- `references/ANTI_DEFENSIVE_DRAFTING.md` (consult when calibrating boundary phrasing vs defensive clichés)

---

## Step 1: Extract the Evidence Ledger

Run `inspect_evidence.py` (pure Python stdlib) on the case `input.json` to produce `/app/work/evidence_ledger.json` and a compact four-bucket triage summary:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 /skills/weekly-skill/scripts/inspect_evidence.py \
  --input <path/to/input.json> \
  --out /app/work/evidence_ledger.json
```

Review the ledger's four buckets:
1. **Confirmed Findings & Numbers** (`numeric_expressions`, `evidence_facts_flat`): point estimates, intervals, group/stage comparisons, negative results, mechanisms.
2. **Documented Real Boundaries** (`documented_boundaries`, `boundary_signals`): design/scope/power/scale-up limits that MUST stay in the prose.
3. **Unverified / Pending Outline Items** (`outline_buckets.unverified_or_pending`): hypotheses or collaborator questions that MUST NOT become stated defects.
4. **Author Follow-Up Work** (`followup_items`, `outline_buckets.followup_work`): concrete next steps for the closing transition.

---

## Step 2: Draft Pure Discussion Prose (`/app/work/draft.md`)

Write the complete Discussion body directly to `/app/work/draft.md` as cohesive academic paragraphs (no meta-headings or tables), following the four-part flow:
1. **Core Findings & Quantitative Comparison**: Lead with what the study observed — group/stage/site comparisons, exact point estimates and confidence/variation intervals, and documented negative/null results — with claim strength calibrated directly to the evidence.
2. **Mechanism & Validation Context**: Explain recorded mechanisms and experimental design / independent validation findings without extrapolating beyond the materials.
3. **Neutral, Once-and-Done Scientific Boundaries**: State documented design boundaries (e.g., non-randomized allocation, scale-up verification range, power-detectable effect range) once, concisely, and neutrally. Strip stacked hedges ("可能或许在一定程度上初步"), empty self-deprecation ("本研究存在诸多局限", "需极其谨慎地解读"), and ungrounded defects.
4. **Grounded Follow-Up Transition**: Close by connecting naturally to the author's recorded next-step work rather than generic "further large-scale studies are warranted" boilerplate.

Match the requested language and aim comfortably inside the editorial word-count window from `input.json` (e.g., 350–500字 or 500–700字).

---

## Step 3: Deterministic Audit Loop

Run `audit_discussion_draft.py` against `/app/work/draft.md` and `/app/work/evidence_ledger.json`:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 /skills/weekly-skill/scripts/audit_discussion_draft.py \
  --draft /app/work/draft.md \
  --ledger /app/work/evidence_ledger.json \
  --out /app/work/audit_report.json
```

The auditor enforces:
- **Purity Gate**: Blocks JSON, Markdown tables, self-eval/change/source tables, code fences, preambles, and word-count footers.
- **Evidence & Numeric Fidelity**: Catches missing key numbers/intervals, fabricated ungrounded numbers, and accidentally deleted documented boundaries.
- **Anti-Defensive Scanner**: Catches stacked hedging, empty self-deprecation, repeated caution/future-work clichés, and unverified outline items framed as defects, while allowing neutral real-boundary statements.
- **Word-Count Advisory**: Reports whether draft length sits within the target window (gentle advisory, not a mechanical blocker).

If the audit reports `FAIL`, revise `/app/work/draft.md` to fix every flagged issue and re-run `audit_discussion_draft.py` until `PASS` (up to 3 iterations).

---

## Step 4: Deliver Unpolluted Final Response

Once `audit_discussion_draft.py` returns `PASS`, output the **exact contents of `/app/work/draft.md`** as your final main response — nothing before it, nothing after it.
