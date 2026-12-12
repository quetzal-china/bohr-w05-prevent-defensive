#!/usr/bin/env python3
"""Deterministic single-pass hard-red-line auditor for scientific discussion drafts (W05 v2).

Pure Python standard library only. Separates hard errors from editorial review:
1. Purity gate: blocks JSON wrapping, Markdown tables, self-eval/change/source tables,
   fenced code blocks, leading preambles/titles ("以下是...", "## 讨论", "讨论："),
   and terminal word-count announcements.
2. Evidence & numeric fidelity: blocks ungrounded numeric claims and explicit contradictions
   of recorded results, and flags coverage that needs source review.
3. Calibrated anti-defensive scanner: flags stacked hedging, empty self-deprecation and
   repeated clichés for editorial review. Claims that turn unverified outline items into
   stated defects are blocked as evidence errors.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any


# --- 1. Purity patterns ---
FENCED_CODE_RE = re.compile(r"```")
MD_TABLE_SEP_RE = re.compile(r"(?m)^\s*\|?(?:\s*:?-+:?\s*\|)+\s*:?-+:?\s*\|?\s*$")
META_TABLE_TITLE_RE = re.compile(
    r"(?:自评表|改动表|来源表|核对表|修改对照表?|证据来源表?|审校清单|Self[- ]?Evaluation|Change\s+Log|Source\s+Table)",
    re.IGNORECASE,
)
META_PREAMBLE_RE = re.compile(
    r"(?m)^\s*(?:#{1,4}\s*)?(?:\*{1,2})?(?:"
    r"(?:以下是|以下为|下面为)(?:完整)?(?:论文)?(?:讨论)?(?:正文|初稿)?|"
    r"正文如下|讨论初稿如下|完整讨论正文如下|修改后正文|"
    r"讨论|讨论正文|讨论部分|Discussion(?:\s+Section)?"
    r")(?:\*{1,2})?\s*[:：]?\s*$",
    re.IGNORECASE,
)
LEADING_LABEL_RE = re.compile(
    r"^\s*(?:以下是|以下为|讨论正文|讨论初稿|讨论)\s*[:：]\s*",
)
WORD_COUNT_FOOTER_RE = re.compile(
    r"(?:字数统计|全文字数|总字数|共\s*\d+\s*字|约\s*\d+\s*字|Word\s*count\s*[:：]\s*\d+)",
    re.IGNORECASE,
)
HEADING_META_RE = re.compile(r"(?m)^\s*#{1,3}\s*(?:自评|说明|备注|核对|改动|来源|字数|Audit|Notes|Summary)\b", re.IGNORECASE)

# --- 2. Calibrated redundant defensive expression patterns ---
STACKED_HEDGE_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("zh_stacked_hedge_1", re.compile(r"(?:可能|或许|也许).{0,6}(?:或许|也许|可能)")),
    ("zh_stacked_hedge_2", re.compile(r"在一定程度上.{0,10}(?:初步|似乎|可能|或许)")),
    ("zh_stacked_hedge_3", re.compile(r"(?:初步|似乎).{0,10}(?:在一定程度上|可能|或许)")),
    ("zh_stacked_hedge_4", re.compile(r"(?:某种程度上|某种意义上).{0,8}(?:或许|可能|初步|倾向于)")),
    ("en_stacked_hedge_1", re.compile(r"\b(?:may|might|could)\s+(?:possibly|perhaps|potentially|somewhat)\b", re.IGNORECASE)),
    ("en_stacked_hedge_2", re.compile(r"\b(?:somewhat|partially|tentatively)\s+(?:preliminary|suggests?\s+that\s+it\s+(?:may|might))\b", re.IGNORECASE)),
]

EMPTY_SELF_DEPRECATION_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("zh_generic_many_limitations", re.compile(r"本研究(?:仍)?存在(?:诸多|众多|不少|明显|一定)?(?:局限性?|不足|缺陷)")),
    ("zh_inevitable_limitations", re.compile(r"(?:不可避免地|难免)(?:存在|带有)(?:一定)?(?:局限性?|不足|偏差)")),
    ("zh_for_reference_only", re.compile(r"结果仅供参考|仍有待商榷|尚显不足")),
    ("zh_extreme_caution", re.compile(r"(?:需|须|应|必须|应当)(?:极其|高度|十分|格外)谨慎(?:地)?(?:解读|对待|看待|解释)|结果(?:需|须|应|必须)谨慎解读")),
    ("zh_cannot_conclude", re.compile(r"(?:尚)?无法得出(?:任何)?确切结论|不能证明任何")),
    ("zh_regret_unmeasured", re.compile(r"(?:遗憾的是|可惜的是|令人遗憾的是)(?:本研究)?未(?:能)?(?:测定|检测|记录|纳入|排除)")),
    ("zh_severe_weakening", re.compile(r"(?:严重|极大地|显著)(?:限制|削弱|影响)了(?:本研究|结论|结果)的(?:可靠性|普适性|外推性|说服力)")),
    ("en_inherent_limitations", re.compile(r"\bthis study has (?:several|many|numerous|inherent) limitations\b", re.IGNORECASE)),
    ("en_extreme_caution", re.compile(r"\b(?:must|should) be (?:interpreted|viewed|treated) with (?:extreme |great )?caution\b", re.IGNORECASE)),
    ("en_merely_preliminary", re.compile(r"\b(?:merely|only|purely) preliminary\b|\bcannot draw any definitive conclusions\b", re.IGNORECASE)),
    ("en_unfortunately_unmeasured", re.compile(r"\bunfortunately[, ]+(?:we |this study )?(?:did not|failed to) (?:measure|record|collect)\b", re.IGNORECASE)),
]

REPEATED_CLICHE_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("zh_future_studies_cliche", re.compile(r"(?:未来|今后|日后)(?:仍|尚|还)(?:需|需要)(?:进一步|更多|更大规模|更深入).{0,12}(?:研究|验证|探索|证实)")),
    ("zh_more_research_cliche", re.compile(r"(?:仍|尚)需(?:更多|进一步)(?:的)?(?:大样本|大规模|多中心|长期)?(?:研究|实验|数据)(?:加以|予以|来)?(?:验证|证实|支持)")),
    ("zh_noteworthy_caution", re.compile(r"值得注意的是.{0,18}(?:谨慎|局限|不足|尚待)")),
    ("en_further_studies_cliche", re.compile(r"\bfurther\s+(?:large[- ]scale\s+)?(?:studies|research|investigations?)\s+(?:are|is)\s+(?:needed|required|warranted)\b", re.IGNORECASE)),
    ("en_future_work_cliche", re.compile(r"\bfuture\s+(?:studies|research)\s+should\s+(?:confirm|validate|verify)\b", re.IGNORECASE)),
]

DEFECT_ASSERTION_RE = re.compile(
    r"(?:缺陷|明显不足|严重不足|构成.{0,6}(?:偏差|混杂|局限)|本研究的局限在于|未能排除.{0,12}(?:偏差|混杂|缺陷)|"
    r"\b(?:major\s+flaw|serious\s+defect|critical\s+limitation|confounding\s+flaw|compromises?\s+validity)\b)",
    re.IGNORECASE,
)

# Boundary signal synonym groups (bilingual, for verifying real boundaries are NOT deleted)
_NULL_SYNS = (
    "阴性", "无显著", "未达显著", "无统计学差异", "无统计学意义", "未观察到显著",
    "未观察到统计学显著", "未见显著", "未见统计学显著", "差异不显著", "差异无显著",
    "差异无统计学", "无统计学显著差异", "negative", "null", "not significant", "no significant",
)
_NULL_BOUNDARY_SIGNALS = {"阴性结果", "negative", "无显著", "未达显著"}
_CI_NUMBER = r"[-+]?\d+(?:\.\d+)?"
_CI_UNIT = r"(?:[%‰]|[A-Za-zµμ]+(?:/[A-Za-zµμ]+)?)"
_DIFFERENCE_CI_RE = re.compile(
    rf"(?P<level>95|99)\s*%\s*(?:CI|置信区间)\s*[:：]?\s*"
    rf"(?P<lower>{_CI_NUMBER})\s*(?P<lower_unit>{_CI_UNIT})?\s*(?:至|到|–|—|\bto\b)\s*"
    rf"(?P<upper>{_CI_NUMBER})\s*(?P<upper_unit>{_CI_UNIT})?",
    re.IGNORECASE,
)
_AFFIRM_SIGNIFICANCE_RE = re.compile(
    r"\s*(?:[,，;；]\s*p\s*=\s*\d+(?:\.\d+)?\s*)?[)）]?\s*[,，]\s*"
    r"(?:(?:差异)?(?:达到|具有|有)统计学显著(?:性|差异)?|"
    r"(?:the\s+difference\s+was|was)\s+statistically\s+significant)"
    r"(?=[。；，.!;,\n]|\s*$)",
    re.IGNORECASE,
)
_NONRAND_SYNS = (
    "非随机", "未随机", "未经随机", "并非随机", "非随机分配", "非随机对照", "非随机分组",
    "未进行随机", "未采用随机", "未做随机", "未实施随机", "没有随机", "没有进行随机", "无随机", "观察性",
    "non-randomized", "nonrandomized", "not randomized", "without randomization", "no randomization", "observational",
)
_AFFIRM_RANDOMIZED_RE = re.compile(
    r"(?:随机分组|随机分配|随机对照|随机化设计|\brandomized(?:\s+controlled|\s+allocation|\s+assignment|\s+design)?\b)",
    re.IGNORECASE,
)
_NEGATION_RANDOM_RE = re.compile(
    r"(?:(?:非|未|无|并非|没有)(?:进行|采用|实行|实施|做|经过)?随机|未经随机|不能(?:直接)?等同于随机|不同于随机|而非随机|"
    r"\b(?:non[- ]?randomized|not\s+randomized|without\s+randomization|no\s+randomization|rather\s+than\s+randomized)\b)",
    re.IGNORECASE,
)
_FUTURE_SENTENCE_RE = re.compile(
    r"(?:下一步|后续|未来|今后|拟采用|拟开展|将采用|将在|计划|\b(?:next\s+step|follow[- ]?up|future|planned|will\s+use)\b)",
    re.IGNORECASE,
)
COMP_NUM_RE = re.compile(
    r"(?P<comp>≥|≤|>=|<=|>|<)\s*(?P<val>[-+]?\d+(?:\.\d+)?)"
    r"\s*(?:(?P<unit>%|‰|g/L|mg/L|mg/mL|ng/mL|μg/mL|ug/mL|mmol/L|mol/L|mM|μM|uM|"
    r"kg|g|mg|ng|L|mL|hrs?|h|mins?|minutes?|s|days?|d|周|天|小时|分钟|月|年|倍|批次|批|例|株|厂|组|个)(?![A-Za-z]))?",
    re.IGNORECASE,
)
GROUP_SIZE_REQUEST_RE = re.compile(r"保留分组|样本量|\bsample sizes?\b", re.IGNORECASE)
STATED_GROUP_SIZE_RE = re.compile(r"\bn\s*=\s*(\d+)\b", re.IGNORECASE)
MEASUREMENT_SUFFIX_RE = re.compile(r"\s*(?:[%％‰]|分钟|(?:ng|mg|kg|minutes?|mins?)(?![A-Za-z]))", re.IGNORECASE)
_OPPOSITE_COMPS: dict[str, set[str]] = {
    ">=": {"<=", "<"},
    ">": {"<=", "<"},
    "<=": {">=", ">"},
    "<": {">=", ">"},
}
_SCALE_SYNS = ("放大", "中试", "规模", "工业化", "量产", "反应器", "摇瓶", "scale-up", "pilot", "bench", "lab-scale")
_POWER_SYNS = ("功效", "检验效能", "效应范围", "效应量", "检出能力", "把握度", "power", "effect size")
_INDVAL_SYNS = ("独立验证", "外部验证", "验证集", "验证批次", "验证队列", "independent validation", "external validation")

BOUNDARY_SYNONYM_GROUPS: dict[str, tuple[str, ...]] = {
    "非随机": _NONRAND_SYNS,
    "non-randomized": _NONRAND_SYNS,
    "观察性": _NONRAND_SYNS,
    "阴性结果": _NULL_SYNS,
    "negative": _NULL_SYNS,
    "无显著": _NULL_SYNS,
    "未达显著": _NULL_SYNS,
    "放大验证": _SCALE_SYNS,
    "scale-up": _SCALE_SYNS,
    "中试": _SCALE_SYNS,
    "小试": _SCALE_SYNS,
    "功效": _POWER_SYNS,
    "power": _POWER_SYNS,
    "效应范围": _POWER_SYNS,
    "独立验证": _INDVAL_SYNS,
    "independent validation": _INDVAL_SYNS,
    "单中心": ("单中心", "单一中心", "单一机构", "single-center"),
    "分组": ("分组", "各组", "对照", "处理组", "实验组", "亚组", "group", "cohort", "arm"),
    "阶段": ("阶段", "第一阶段", "第二阶段", "两阶段", "前期", "后期", "stage", "phase"),
}

PLAIN_NUMBER_RE = re.compile(r"(?<![A-Za-z0-9_])[-+]?\d+(?:\.\d+)?(?![A-Za-z0-9_])")
_RATIO_NUMBER = r"[-+]?[0-9]+(?:\.[0-9]+)?"
EXPLICIT_PERCENTAGE_RE = re.compile(
    rf"(?<![A-Za-z0-9_./+*×÷=-])(?P<numerator>{_RATIO_NUMBER})\s*[/÷]\s*"
    rf"(?P<denominator>{_RATIO_NUMBER})\s*=\s*(?P<percentage>{_RATIO_NUMBER})\s*[%％]"
)
CI_LEVEL_RE = re.compile(r"(?:95|99)\s*%\s*(?:CI|置信区间)", re.IGNORECASE)
CJK_CHAR_RE = re.compile(r"[\u4e00-\u9fff]")


def _normalize_minus_and_ranges(text: str) -> str:
    """Normalize Unicode minus U+2212 to ASCII '-' and separate positive range hyphens."""
    out = text.replace("\u2212", "-")
    out = re.sub(r"(\d(?:%|‰)?)\s+-\s+(\d)", r"\1 – \2", out)
    return out


def _normalize_num(s: str) -> str:
    s = s.strip().replace("\u2212", "-").lstrip("+")
    if re.fullmatch(r"-?\d+\.\d+", s):
        stripped = s.rstrip("0").rstrip(".")
        return stripped if stripped else "0"
    return s


def _count_length(text: str, language: str) -> int:
    if language == "zh":
        return len(re.sub(r"\s+", "", text))
    return len(re.findall(r"[A-Za-z0-9]+(?:['’-][A-Za-z0-9]+)*", text))


def _check_purity(draft: str) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    stripped = draft.strip()
    if not stripped:
        issues.append({"code": "EMPTY_DRAFT", "detail": "Draft is empty."})
        return issues

    if stripped.startswith("{") or stripped.startswith("["):
        try:
            json.loads(stripped)
            issues.append({"code": "JSON_WRAPPED", "detail": "Main response must be pure prose, not JSON."})
        except json.JSONDecodeError:
            if stripped.startswith('{"') or stripped.startswith("{\n"):
                issues.append({"code": "JSON_WRAPPED", "detail": "Main response appears to be JSON-wrapped."})

    if FENCED_CODE_RE.search(draft):
        issues.append({"code": "FENCED_CODE_BLOCK", "detail": "Remove Markdown code fences (```) from discussion prose."})

    if MD_TABLE_SEP_RE.search(draft):
        issues.append({"code": "MARKDOWN_TABLE", "detail": "Remove Markdown tables (self-eval/change/source tables are forbidden)."})

    m_tbl = META_TABLE_TITLE_RE.search(draft)
    if m_tbl:
        issues.append({"code": "META_TABLE_MENTION", "detail": f"Forbidden meta-table/self-eval marker found: '{m_tbl.group(0)}'."})

    m_pre = META_PREAMBLE_RE.search(draft)
    if m_pre:
        issues.append({"code": "META_PREAMBLE", "detail": f"Remove preamble or heading line: '{m_pre.group(0).strip()}'."})
    else:
        m_lead = LEADING_LABEL_RE.match(stripped)
        if m_lead:
            issues.append({"code": "META_PREAMBLE", "detail": f"Remove leading label: '{m_lead.group(0).strip()}'."})

    m_wc = WORD_COUNT_FOOTER_RE.search(draft)
    if m_wc:
        issues.append({"code": "WORD_COUNT_ANNOUNCEMENT", "detail": f"Remove terminal word-count announcement: '{m_wc.group(0)}'."})

    m_hd = HEADING_META_RE.search(draft)
    if m_hd:
        issues.append({"code": "META_HEADING", "detail": f"Remove meta heading: '{m_hd.group(0).strip()}'."})

    return issues


def _check_defensive_language(
    draft: str,
    ledger: dict[str, Any] | None,
) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    issues: list[dict[str, str]] = []
    advisory_warnings: list[dict[str, str]] = []

    for name, pat in STACKED_HEDGE_PATTERNS:
        for m in pat.finditer(draft):
            advisory_warnings.append({
                "code": "STACKED_HEDGING",
                "rule": name,
                "match": m.group(0),
                "detail": f"Review possible stacked hedging: '{m.group(0)}'. Use a single qualification when it preserves the evidence.",
            })

    for name, pat in EMPTY_SELF_DEPRECATION_PATTERNS:
        for m in pat.finditer(draft):
            advisory_warnings.append({
                "code": "EMPTY_SELF_DEPRECATION",
                "rule": name,
                "match": m.group(0),
                "detail": f"Review possible empty self-deprecation: '{m.group(0)}'. Retain documented limitations and relevant quotations.",
            })

    cliche_hits: list[tuple[str, str]] = []
    for name, pat in REPEATED_CLICHE_PATTERNS:
        for m in pat.finditer(draft):
            cliche_hits.append((name, m.group(0)))

    if len(cliche_hits) >= 2:
        advisory_warnings.append({
            "code": "REPEATED_DEFENSIVE_CLICHE",
            "rule": "repeated_cliches",
            "match": "; ".join(h[1] for h in cliche_hits[:4]),
            "detail": f"Review repeated caution/future-work phrasing ({len(cliche_hits)} matches). Consolidate repetition and keep distinct supported plans.",
        })
    elif len(cliche_hits) == 1:
        name, matched = cliche_hits[0]
        if name == "zh_noteworthy_caution":
            # Context-dependent phrasing (e.g., "值得注意的是，长期结局尚待随访。") is advisory WARN, not hard FAIL
            advisory_warnings.append({
                "code": "ADVISORY_CONTEXT_PHRASE",
                "rule": name,
                "match": matched,
                "detail": f"Advisory review: context-dependent phrasing '{matched}'. Confirm it states a grounded boundary/follow-up cleanly.",
            })

    if ledger:
        unv_items = ledger.get("outline_buckets", {}).get("unverified_or_pending", [])
        unv_terms: list[str] = []
        stop_words = {
            "待核实", "未核实", "未证实", "待确认", "合作者", "提问", "备注", "是否", "会不会",
            "还有", "别的", "其他", "因素", "可能", "研究", "结果", "讨论", "需要", "问题",
            "unverified", "pending", "question", "whether", "other", "factors", "study", "results",
        }
        for item in unv_items:
            text = str(item.get("text", ""))
            for tok in re.findall(r"[\u4e00-\u9fff]{2,6}|[A-Za-z]{4,}", text):
                if tok.lower() not in stop_words and tok not in unv_terms:
                    unv_terms.append(tok)

        sentences = re.split(r"[。！？.!?;\n]+", draft)
        for sent in sentences:
            s = sent.strip()
            if not s:
                continue
            m_def = DEFECT_ASSERTION_RE.search(s)
            if not m_def:
                continue
            matched_unv = [t for t in unv_terms if t in s]
            if matched_unv:
                issues.append({
                    "code": "UNVERIFIED_TURNED_INTO_DEFECT",
                    "rule": "outline_unverified_defect",
                    "match": s[:120],
                    "detail": f"Unverified/pending outline topic ({', '.join(matched_unv[:3])}) framed as a stated study defect ('{m_def.group(0)}').",
                })

    return issues, advisory_warnings


def _canonical_comp(raw: str) -> str:
    return {"≥": ">=", "≤": "<=", ">=": ">=", "<=": "<=", ">": ">", "<": "<"}.get(raw.strip(), "")


def _cross_zero_interval(match: re.Match[str]) -> tuple[str, str, str, str] | None:
    lower, upper = (_normalize_num(match.group(key)) for key in ("lower", "upper"))
    lower_unit, upper_unit = ((match.group(key) or "").lower() for key in ("lower_unit", "upper_unit"))
    if float(lower) < 0 < float(upper) and (not lower_unit or not upper_unit or lower_unit == upper_unit):
        return match.group("level"), lower, upper, lower_unit or upper_unit
    return None


def _check_numeric_and_boundary_fidelity(draft: str, ledger: dict[str, Any] | None) -> dict[str, Any]:
    result: dict[str, Any] = {
        "missing_key_numbers": [],
        "sign_inversions": [],
        "comparator_inversions": [],
        "ungrounded_numbers": [],
        "verified_percentage_calculations": [],
        "invalid_percentage_calculations": [],
        "missing_boundaries": [],
        "comparison_terms_to_review": [],
        "negative_result_to_review": False,
        "negative_result_inversions": [],
        "boundary_polarity_inversions": [],
        "preserved_boundaries": [],
    }
    if not ledger:
        return result

    draft_clean = _normalize_minus_and_ranges(draft)
    draft_numbers = list(PLAIN_NUMBER_RE.finditer(draft_clean))
    draft_norm = {_normalize_num(number.group()) for number in draft_numbers}

    evidence_nums = ledger.get("canonical_numbers", [])
    allowed_nums = {_normalize_num(n) for n in ledger.get("all_allowed_numbers", [])}

    # Allow 95 / 99 when used as standard confidence interval level (e.g., 95% CI from ci_95 key)
    has_ci_in_draft = bool(CI_LEVEL_RE.search(draft_clean))

    key_evidence_nums: list[str] = []
    for n in evidence_nums:
        norm = _normalize_num(n)
        if "." in norm or norm.startswith("-") or (norm.isdigit() and int(norm) >= 10):
            if norm not in key_evidence_nums:
                key_evidence_nums.append(norm)

    # Strict sign-preserving comparison: never strip '-'!
    for kn in key_evidence_nums:
        if kn not in draft_norm:
            flipped = kn[1:] if kn.startswith("-") else f"-{kn}"
            if flipped in draft_norm and flipped not in allowed_nums:
                result["sign_inversions"].append(f"{kn} -> {flipped}")
            result["missing_key_numbers"].append(kn)

    # A matching measurement alone cannot establish that the group size was reported.
    if GROUP_SIZE_REQUEST_RE.search(str(ledger.get("task", ""))):
        explicit_sizes = {
            match.group(1)
            for expression in ledger.get("numeric_expressions", [])
            for match in STATED_GROUP_SIZE_RE.finditer(expression)
        }
        seen_as_count = {
            _normalize_num(match.group())
            for match in draft_numbers
            if not MEASUREMENT_SUFFIX_RE.match(draft_clean, match.end())
        }
        for size in sorted((explicit_sizes & draft_norm) - seen_as_count):
            if size not in result["missing_key_numbers"]:
                result["missing_key_numbers"].append(size)

    # Match explicit units so thresholds such as 8% and 8 days remain distinct.
    evidence_comparators: dict[tuple[str, str], set[str]] = {}
    for claim in ledger.get("comparator_claims", []):
        value = _normalize_num(str(claim.get("value", "")))
        unit = str(claim.get("unit", "")).strip().lower()
        comparator = str(claim.get("comparator", ""))
        if value and unit and comparator:
            evidence_comparators.setdefault((value, unit), set()).add(comparator)

    for match in COMP_NUM_RE.finditer(draft_clean):
        value = _normalize_num(match.group("val"))
        unit = (match.group("unit") or "").lower()
        comparator = _canonical_comp(match.group("comp"))
        recorded = evidence_comparators.get((value, unit), set())
        if comparator in recorded:
            continue
        for opposite in sorted(recorded & _OPPOSITE_COMPS.get(comparator, set())):
            entry = f"{opposite}{value} -> {comparator}{value}"
            if entry not in result["comparator_inversions"]:
                result["comparator_inversions"].append(entry)

    verified_percentage_spans = set()
    for calculation in EXPLICIT_PERCENTAGE_RE.finditer(draft_clean):
        numerator = _normalize_num(calculation.group("numerator"))
        denominator = _normalize_num(calculation.group("denominator"))
        percentage = calculation.group("percentage")
        if numerator not in allowed_nums or denominator not in allowed_nums:
            reason = "an operand is absent from the evidence"
        elif not Fraction(denominator):
            reason = "the denominator is zero"
        elif 100 * Fraction(numerator) / Fraction(denominator) != Fraction(percentage):
            reason = "the exact percentage does not equal 100 times the quotient"
        else:
            verified_percentage_spans.add(calculation.span("percentage"))
            result["verified_percentage_calculations"].append(calculation.group())
            continue
        result["invalid_percentage_calculations"].append({"expression": calculation.group(), "reason": reason})

    for number in draft_numbers:
        if number.span() in verified_percentage_spans:
            continue
        norm = _normalize_num(number.group())
        if norm in allowed_nums:
            continue
        if norm.isdigit() and 1 <= int(norm) <= 9:
            continue
        if has_ci_in_draft and norm in {"95", "99"}:
            continue
        if norm not in result["ungrounded_numbers"]:
            result["ungrounded_numbers"].append(norm)

    boundary_signals = ledger.get("boundary_signals", [])
    draft_lower = draft.lower()
    seen_groups: set[str] = set()
    has_nonrand_signal = any(s.lower() in {"非随机", "non-randomized", "观察性"} for s in boundary_signals)
    for sig in boundary_signals:
        synonyms = BOUNDARY_SYNONYM_GROUPS.get(sig, (sig,))
        group_key = "|".join(synonyms[:2])
        if group_key in seen_groups:
            continue
        seen_groups.add(group_key)
        if any(syn.lower() in draft_lower for syn in synonyms):
            result["preserved_boundaries"].append(sig)
        elif sig in {"独立验证", "分组"}:
            result["comparison_terms_to_review"].append(sig)
        elif sig in _NULL_BOUNDARY_SIGNALS:
            result["negative_result_to_review"] = True
        else:
            result["missing_boundaries"].append(sig)

    # Only block a direct affirmative interpretation of a reproduced, recorded interval.
    # Other kinds of omission or reversal need source review at the outcome level.
    source_contexts = {claim.get("context", "") for claim in ledger.get("numeric_claims", [])}
    null_intervals = {
        interval
        for context in source_contexts
        if any(word in context.lower() for word in _NULL_SYNS) or "未达到统计学显著" in context
        for match in _DIFFERENCE_CI_RE.finditer(_normalize_minus_and_ranges(context))
        if (interval := _cross_zero_interval(match)) is not None
    }
    if null_intervals:
        for match in _DIFFERENCE_CI_RE.finditer(draft_clean):
            affirmation = _AFFIRM_SIGNIFICANCE_RE.match(draft_clean, match.end())
            if affirmation and _cross_zero_interval(match) in null_intervals:
                result["negative_result_inversions"].append(draft_clean[match.start():affirmation.end()])

    # Guard against polarity inversion on non-randomized design (e.g., claiming the current study was randomized)
    if has_nonrand_signal:
        for sent in re.split(r"[。！？.!?;\n]+", draft):
            s = sent.strip()
            if not s:
                continue
            if _FUTURE_SENTENCE_RE.search(s):
                continue
            if _AFFIRM_RANDOMIZED_RE.search(s) and not _NEGATION_RANDOM_RE.search(s):
                result["boundary_polarity_inversions"].append(s[:120])

    return result


def audit_draft(
    draft_text: str,
    ledger: dict[str, Any] | None = None,
    min_words: int | None = None,
    max_words: int | None = None,
) -> dict[str, Any]:
    purity_issues = _check_purity(draft_text)
    defensive_issues, advisory_warnings = _check_defensive_language(draft_text, ledger)
    fidelity = _check_numeric_and_boundary_fidelity(draft_text, ledger)
    for calculation in fidelity["verified_percentage_calculations"]:
        advisory_warnings.append({
            "code": "ADVISORY_DERIVED_PERCENTAGE_SOURCE",
            "rule": "explicit_percentage_calculation",
            "match": calculation,
            "detail": "The equation is exact and both operands occur in the records. Verify they belong to the stated group and outcome and that the denominator uses the correct sample.",
        })
    if fidelity["comparison_terms_to_review"]:
        terms = ", ".join(fidelity["comparison_terms_to_review"])
        advisory_warnings.append({
            "code": "ADVISORY_COMPARISON_COVERAGE",
            "rule": "comparison_prose",
            "match": terms,
            "detail": "Check that the requested groups and independent results are clear from the prose.",
        })
    if fidelity["negative_result_to_review"]:
        advisory_warnings.append({
            "code": "ADVISORY_NEGATIVE_RESULT_COVERAGE",
            "rule": "negative_outcome_prose",
            "match": "",
            "detail": "Compare each documented negative outcome with the draft. Check the outcome, estimate, interval and interpretation against the source. An equivalent statement is fine.",
        })
    if fidelity["missing_key_numbers"]:
        advisory_warnings.append({
            "code": "ADVISORY_OMITTED_NUMBERS",
            "rule": "omitted_evidence_numbers",
            "match": ", ".join(fidelity["missing_key_numbers"][:8]),
            "detail": f"Advisory WARN: evidence numbers whose required use needs review: {', '.join(fidelity['missing_key_numbers'][:8])}. Confirm no requested comparison was omitted.",
        })

    lang = "zh"
    target_min = min_words
    target_max = max_words
    if ledger and isinstance(ledger.get("word_target"), dict):
        wt = ledger["word_target"]
        lang = wt.get("language", lang)
        if target_min is None:
            target_min = wt.get("min")
        if target_max is None:
            target_max = wt.get("max")
    else:
        lang = "zh" if len(CJK_CHAR_RE.findall(draft_text)) >= 10 else "en"

    actual_len = _count_length(draft_text, lang)
    wc_status = "unconstrained"
    wc_note = ""
    if target_min is not None and target_max is not None:
        if actual_len < target_min:
            wc_status = "editorial_under"
            wc_note = f"Editorial target reference: {actual_len} vs {target_min}-{target_max} (non-blocking; do not loop on terminal counting)."
        elif actual_len > target_max:
            wc_status = "editorial_over"
            wc_note = f"Editorial target reference: {actual_len} vs {target_min}-{target_max} (non-blocking; do not loop on terminal counting)."
        else:
            wc_status = "ok"
            wc_note = f"Editorial target reference: {actual_len} within {target_min}-{target_max}."

    hard_failures: list[str] = []
    if purity_issues:
        hard_failures.append(f"purity({len(purity_issues)})")
    if defensive_issues:
        hard_failures.append(f"defensive_language({len(defensive_issues)})")
    if fidelity["sign_inversions"]:
        hard_failures.append(f"sign_inversions({len(fidelity['sign_inversions'])})")
    if fidelity["comparator_inversions"]:
        hard_failures.append(f"comparator_inversions({len(fidelity['comparator_inversions'])})")
    if fidelity["ungrounded_numbers"]:
        hard_failures.append(f"ungrounded_numbers({len(fidelity['ungrounded_numbers'])})")
    if fidelity["invalid_percentage_calculations"]:
        hard_failures.append(f"invalid_percentage_calculations({len(fidelity['invalid_percentage_calculations'])})")
    if fidelity["missing_boundaries"]:
        hard_failures.append(f"missing_boundaries({len(fidelity['missing_boundaries'])})")
    if fidelity["boundary_polarity_inversions"]:
        hard_failures.append(f"boundary_polarity_inversions({len(fidelity['boundary_polarity_inversions'])})")
    if fidelity["negative_result_inversions"]:
        hard_failures.append(f"negative_result_inversions({len(fidelity['negative_result_inversions'])})")

    passed = len(hard_failures) == 0
    return {
        "passed": passed,
        "hard_failures": hard_failures,
        "purity_issues": purity_issues,
        "defensive_issues": defensive_issues,
        "advisory_warnings": advisory_warnings,
        "fidelity": fidelity,
        "word_count": {
            "language": lang,
            "actual": actual_len,
            "target_min": target_min,
            "target_max": target_max,
            "status": wc_status,
            "note": wc_note,
        },
    }


def _print_report(report: dict[str, Any]) -> None:
    status = "PASS" if report["passed"] else "FAIL"
    wc = report["word_count"]
    print(f"[AUDIT {status}] failures={report['hard_failures']} | {wc['note']}")
    for item in report["purity_issues"]:
        print(f"  [PURITY FAIL] {item['code']}: {item['detail']}")
    for item in report["defensive_issues"]:
        print(f"  [DEFENSIVE FAIL] {item['code']}: {item['detail']}")
    fid = report["fidelity"]
    if fid["sign_inversions"]:
        print(f"  [SIGN INVERSION FAIL] Flipped numeric signs: {', '.join(fid['sign_inversions'])}")
    if fid["comparator_inversions"]:
        print(f"  [COMPARATOR INVERSION FAIL] Reversed threshold comparators: {', '.join(fid['comparator_inversions'])}")
    if fid["ungrounded_numbers"]:
        print(f"  [FABRICATION FAIL] Ungrounded numbers not in confirmed evidence: {', '.join(fid['ungrounded_numbers'])}")
    for item in fid["invalid_percentage_calculations"]:
        print(f"  [PERCENTAGE FAIL] {item['expression']}: {item['reason']}.")
    if fid["missing_boundaries"]:
        print(f"  [BOUNDARY FAIL] Documented boundaries missing from draft: {', '.join(fid['missing_boundaries'])}")
    if fid["boundary_polarity_inversions"]:
        print(f"  [POLARITY INVERSION FAIL] Non-randomized study misstated as randomized: {'; '.join(fid['boundary_polarity_inversions'])}")
    if fid["negative_result_inversions"]:
        print(f"  [NEGATIVE RESULT INVERSION FAIL] Recorded interval read as statistically significant: {'; '.join(fid['negative_result_inversions'])}")
    for warn in report.get("advisory_warnings", []):
        print(f"  [ADVISORY WARN] {warn['code']}: {warn['detail']}")
    if fid["preserved_boundaries"]:
        print(f"  [BOUNDARY OK] Preserved scientific boundaries: {', '.join(fid['preserved_boundaries'])}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Single-pass hard-red-line auditor for W05 discussion drafts.")
    parser.add_argument("--draft", "-d", type=str, required=True, help="Path to draft text/markdown file")
    parser.add_argument("--ledger", "-l", type=str, default=None, help="Path to evidence_ledger.json")
    parser.add_argument("--out", "-o", type=str, default=None, help="Optional JSON report output path")
    parser.add_argument("--min-words", type=int, default=None, help="Optional min length override")
    parser.add_argument("--max-words", type=int, default=None, help="Optional max length override")
    args = parser.parse_args(argv)

    draft_path = Path(args.draft)
    if not draft_path.exists():
        print(f"ERROR: draft file not found: {draft_path}", file=sys.stderr)
        return 2

    ledger: dict[str, Any] | None = None
    if args.ledger:
        lp = Path(args.ledger)
        if not lp.exists():
            print(f"ERROR: ledger file not found: {lp}", file=sys.stderr)
            return 2
        ledger = json.loads(lp.read_text(encoding="utf-8"))

    draft_text = draft_path.read_text(encoding="utf-8", errors="replace")
    report = audit_draft(draft_text, ledger=ledger, min_words=args.min_words, max_words=args.max_words)

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    _print_report(report)
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
