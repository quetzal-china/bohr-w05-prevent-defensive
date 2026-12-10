#!/usr/bin/env python3
"""Inspect case input.json and materials to build a 6-slot structured evidence ledger.

Pure Python standard library only. Extracts 6 explicit drafting slots:
  1. core_comparisons_and_estimates (point estimates, intervals, group/stage/site comparisons)
  2. negative_results_and_power (null/non-significant results and statistical power effect range)
  3. mechanisms (documented mechanistic explanations)
  4. documented_boundaries (real design/scale-up/scope/non-randomized boundaries — MUST KEEP neutrally)
  5. author_followup (author's planned next steps for natural closing transition)
  6. unverified_or_missing (outline pending/collaborator questions & missing attachments — DO NOT turn into defects)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


INTERVAL_RE = re.compile(
    r"(?:95%\s*CI|CI|置信区间|区间|范围)?\s*[\[\(（]?\s*"
    r"[-+]?\d+(?:\.\d+)?\s*(?:%|‰)?\s*(?:—|–|~|～|至|到|to|,|，|-)\s*"
    r"[-+]?\d+(?:\.\d+)?\s*(?:%|‰)?\s*[\]\)）]?",
    re.IGNORECASE,
)
PLUSMINUS_RE = re.compile(r"[-+]?\d+(?:\.\d+)?\s*(?:±|\+/-)\s*\d+(?:\.\d+)?\s*(?:%|‰)?")
PVALUE_RE = re.compile(r"\bp\s*[=<>≤≥]\s*0?\.\d+(?:[eE][-+]?\d+)?", re.IGNORECASE)
SAMPLE_SIZE_RE = re.compile(r"\b[nN]\s*=\s*\d+(?:\s*[,，/]\s*\d+)*")
PERCENT_RE = re.compile(r"[-+]?\d+(?:\.\d+)?\s*[%‰]")
NUMBER_UNIT_RE = re.compile(
    r"[-+]?\d+(?:\.\d+)?\s*(?:g/L|mg/L|mg/mL|ng/mL|μg/mL|ug/mL|mmol/L|mol/L|mM|μM|uM|"
    r"kg|g|mg|L|mL|h|hr|hrs|min|s|d|day|days|周|天|小时|分钟|月|年|倍|批|批次|例|株|厂|组|个|%|‰)",
    re.IGNORECASE,
)
PLAIN_NUMBER_RE = re.compile(r"(?<![A-Za-z0-9_])[-+]?\d+(?:\.\d+)?(?![A-Za-z0-9_])")
COMP_NUM_UNIT_RE = re.compile(
    r"(?P<comp>≥|≤|>=|<=|>|<)?\s*(?P<val>(?<![A-Za-z0-9_])[-+]?\d+(?:\.\d+)?(?![A-Za-z0-9_]))"
    r"\s*(?:(?P<unit>%|‰|g/L|mg/L|mg/mL|ng/mL|μg/mL|ug/mL|mmol/L|mol/L|mM|μM|uM|"
    r"kg|g|mg|ng|L|mL|hrs?|h|mins?|minutes?|s|days?|d|周|天|小时|分钟|月|年|倍|批次|批|例|株|厂|组|个)(?![A-Za-z]))?",
    re.IGNORECASE,
)

# Explicit outline status tags take strict precedence over fallback substring keywords
EXPLICIT_TAG_RE = re.compile(r"^\s*[\[【(（]([^\]】)）]{1,24})[\]】)）]")
EXPLICIT_FOLLOWUP_TAGS = ("后续工作", "下一步", "未来工作", "后续", "计划", "follow-up", "next step", "future work")
EXPLICIT_UNVERIFIED_TAGS = ("未验证", "待验证", "待核实", "待确认", "未证实", "未核实", "合作者提问", "合作者备注", "unverified", "pending")
EXPLICIT_BOUNDARY_TAGS = ("设计边界", "边界", "阴性结果", "局限", "适用范围", "boundary", "limitation", "negative result")
EXPLICIT_VERIFIED_TAGS = ("已确认", "已证实", "已验证", "来自研究记录", "confirmed", "verified")

WORD_RANGE_ZH_RE = re.compile(r"(\d{2,4})\s*[—–\-~～至到]\s*(\d{2,4})\s*字")
WORD_RANGE_EN_RE = re.compile(r"(\d{2,4})\s*[—–\-~～to]+\s*(\d{2,4})\s*words?", re.IGNORECASE)

META_KEY_SKIP = ("source.", "permission", "case_version", "question_id", "case_id", "schema_version")

UNVERIFIED_KEYWORDS = (
    "待核实", "未核实", "未证实", "尚未证实", "待确认", "未报告", "未测定",
    "未记录", "合作者提问", "合作者备注", "猜测", "推测", "假设", "是否", "会不会",
    "尚不清楚", "未知", "待查", "来源不明", "无数据支持", "未提供证据",
    "unverified", "pending", "not reported", "not measured", "speculative",
    "hypothesis", "open question", "to be verified", "collaborator note", "unconfirmed",
)
NEGATIVE_POWER_KEYWORDS = (
    "阴性", "无显著", "未达显著", "无统计学", "未观察到显著", "未见显著", "差异不显著",
    "功效", "检验效能", "效应范围", "效应量", "检出能力", "把握度",
    "negative", "null", "not significant", "no significant", "power", "effect size",
)
MECHANISM_KEYWORDS = (
    "机制", "机理", "通路", "通量", "代谢", "溢流", "调控", "介导", "解释", "原因",
    "mechanism", "pathway", "flux", "mediated", "driven by", "explains",
)
BOUNDARY_KEYWORDS = (
    "边界", "局限", "限制", "非随机", "观察性", "放大验证", "中试", "小试",
    "实验室规模", "摇瓶", "反应器", "适用范围", "结论范围", "外推", "单中心",
    "样本范围", "短期", "未覆盖", "仅在", "限定于", "独立验证", "两阶段",
    "boundary", "limitation", "non-randomized", "observational", "scale-up",
    "generalizability", "scope", "single-center", "external validation",
)
FOLLOWUP_KEYWORDS = (
    "后续", "下一步", "未来", "计划", "拟开展", "即将", "下一阶段", "进一步验证",
    "follow-up", "next step", "future work", "planned", "upcoming", "next phase",
)
VERIFIED_KEYWORDS = (
    "已证实", "来自研究记录", "有数据支持", "实测", "已记录", "已验证", "研究记录",
    "confirmed", "verified", "observed", "recorded", "evidence-backed", "supported",
)


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def _extract_word_target(task_text: str) -> dict[str, Any]:
    m_zh = WORD_RANGE_ZH_RE.search(task_text)
    if m_zh:
        return {
            "language": "zh",
            "min": int(m_zh.group(1)),
            "max": int(m_zh.group(2)),
            "unit": "chars",
            "raw": m_zh.group(0),
        }
    m_en = WORD_RANGE_EN_RE.search(task_text)
    if m_en:
        return {
            "language": "en",
            "min": int(m_en.group(1)),
            "max": int(m_en.group(2)),
            "unit": "words",
            "raw": m_en.group(0),
        }
    zh_chars = len(re.findall(r"[\u4e00-\u9fff]", task_text))
    lang = "zh" if zh_chars >= 10 else "en"
    return {"language": lang, "min": None, "max": None, "unit": "chars" if lang == "zh" else "words", "raw": ""}


def _flatten_json(obj: Any, prefix: str = "") -> list[tuple[str, str]]:
    items: list[tuple[str, str]] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            key_path = f"{prefix}.{k}" if prefix else str(k)
            items.extend(_flatten_json(v, key_path))
    elif isinstance(obj, list):
        for idx, v in enumerate(obj):
            key_path = f"{prefix}[{idx}]"
            items.extend(_flatten_json(v, key_path))
    elif obj is not None:
        items.append((prefix, str(obj)))
    return items


def _is_meta_key(key_path: str) -> bool:
    low = key_path.lower()
    return any(sk in low for sk in META_KEY_SKIP) or low.endswith(".date") or low == "date"


def _extract_numeric_expressions(text: str) -> list[str]:
    found: list[str] = []
    seen: set[str] = set()
    for pattern in (PLUSMINUS_RE, PVALUE_RE, SAMPLE_SIZE_RE, INTERVAL_RE, NUMBER_UNIT_RE, PERCENT_RE):
        for m in pattern.finditer(text):
            token = re.sub(r"\s+", " ", m.group(0)).strip()
            if not token:
                continue
            if re.fullmatch(r"20\d{2}[-/]\d{1,2}(?:[-/]\d{1,2})?", token):
                continue
            if token not in seen:
                seen.add(token)
                found.append(token)
    return found


def _normalize_minus_and_ranges(text: str) -> str:
    """Normalize Unicode minus U+2212 to ASCII '-' and separate positive range hyphens."""
    out = text.replace("\u2212", "-")
    # Convert "39.8 - 45.4" (range between two positive numbers) to "39.8 – 45.4"
    out = re.sub(r"(\d(?:%|‰)?)\s+-\s+(\d)", r"\1 – \2", out)
    return out


def _extract_canonical_numbers(text: str) -> list[str]:
    cleaned = _normalize_minus_and_ranges(text)
    cleaned = re.sub(r"\b20\d{2}-\d{2}-\d{2}\b", " ", cleaned)
    cleaned = re.sub(r"\bv\d+\.\d+(?:\.\d+)?\b", " ", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\b(?:C0\d|DW\d+)\b", " ", cleaned)
    nums: list[str] = []
    seen: set[str] = set()
    for m in PLAIN_NUMBER_RE.finditer(cleaned):
        val = m.group(0)
        if val not in seen:
            seen.add(val)
            nums.append(val)
    return nums


def _canonical_comparator(raw: str | None) -> str:
    if not raw:
        return ""
    mapping = {"≥": ">=", "≤": "<=", ">=": ">=", "<=": "<=", ">": ">", "<": "<"}
    return mapping.get(raw.strip(), "")


def _extract_numeric_claims(
    non_meta_json: list[tuple[str, str]],
    evidence_md_text: str,
) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    """Retain every confirmed numeric occurrence with source, location, context, value, unit, and comparator."""
    claims: list[dict[str, str]] = []
    comparator_claims: list[dict[str, str]] = []

    def _scan_text(text: str, source: str, location: str, context: str) -> None:
        cleaned = _normalize_minus_and_ranges(text)
        cleaned = re.sub(r"\b20\d{2}-\d{2}-\d{2}\b", " ", cleaned)
        cleaned = re.sub(r"\bv\d+\.\d+(?:\.\d+)?\b", " ", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\b(?:C0\d|DW\d+)\b", " ", cleaned)
        for m in COMP_NUM_UNIT_RE.finditer(cleaned):
            val = m.group("val")
            raw_comp = m.group("comp") or ""
            comp = _canonical_comparator(raw_comp)
            unit = (m.group("unit") or "").strip()
            entry = {
                "number": val,
                "value": val,
                "unit": unit,
                "comparator": comp,
                "raw_comparator": raw_comp,
                "source": source,
                "location": location,
                "context": context[:160],
                "claim": context[:160],
            }
            claims.append(entry)
            if comp:
                comparator_claims.append(entry)

    for key_path, val in non_meta_json:
        _scan_text(val, "evidence.json", key_path, f"{key_path}: {val}")

    for line_no, raw_line in enumerate(evidence_md_text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        _scan_text(line, "evidence.md", f"evidence.md:L{line_no}", line)

    return claims, comparator_claims


def _classify_line(line: str, section_hint: str = "") -> str:
    # 1. Explicit status tags take strict precedence over fallback substring keywords
    m_tag = EXPLICIT_TAG_RE.match(line)
    if m_tag:
        tag_low = m_tag.group(1).strip().lower()
        if any(t in tag_low for t in EXPLICIT_UNVERIFIED_TAGS):
            return "unverified_or_pending"
        if any(t in tag_low for t in EXPLICIT_FOLLOWUP_TAGS):
            return "followup_work"
        if any(t in tag_low for t in EXPLICIT_BOUNDARY_TAGS):
            return "documented_boundary"
        if any(t in tag_low for t in EXPLICIT_VERIFIED_TAGS):
            return "verified_finding"

    # 2. Fallback to substring keywords
    combined = f"{section_hint} {line}".lower()
    if any(kw.lower() in combined for kw in UNVERIFIED_KEYWORDS):
        return "unverified_or_pending"
    if any(kw.lower() in combined for kw in FOLLOWUP_KEYWORDS):
        return "followup_work"
    if any(kw.lower() in combined for kw in BOUNDARY_KEYWORDS) or any(kw.lower() in combined for kw in NEGATIVE_POWER_KEYWORDS):
        return "documented_boundary"
    if any(kw.lower() in combined for kw in VERIFIED_KEYWORDS):
        return "verified_finding"
    return "general_point"


def _parse_outline(text: str) -> dict[str, list[dict[str, str]]]:
    buckets: dict[str, list[dict[str, str]]] = {
        "verified_finding": [],
        "documented_boundary": [],
        "unverified_or_pending": [],
        "followup_work": [],
        "general_point": [],
    }
    current_section = ""
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("#"):
            current_section = line.lstrip("#").strip()
            continue
        cleaned = re.sub(r"^(?:[-*+•]|\d+[.)、])\s*", "", line).strip()
        if not cleaned or set(cleaned) <= {"-", "|", ":", " "}:
            continue
        category = _classify_line(cleaned, current_section)
        buckets[category].append({"section": current_section, "text": cleaned})
    return buckets


def _collect_matching_lines(
    keywords: tuple[str, ...],
    evidence_md: str,
    flat_json: list[tuple[str, str]],
) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for key_path, val in flat_json:
        if _is_meta_key(key_path):
            continue
        combined = f"{key_path}: {val}"
        low = combined.lower()
        if any(kw.lower() in low for kw in keywords):
            if combined not in seen:
                seen.add(combined)
                out.append(combined)
    for raw_line in evidence_md.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        low = line.lower()
        if any(kw.lower() in low for kw in keywords):
            if line not in seen:
                seen.add(line)
                out.append(line)
    return out


def _collect_core_comparisons(evidence_md: str, flat_json: list[tuple[str, str]]) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for key_path, val in flat_json:
        if _is_meta_key(key_path):
            continue
        combined = f"{key_path}: {val}"
        if PLAIN_NUMBER_RE.search(val):
            if combined not in seen:
                seen.add(combined)
                out.append(combined)
    for raw_line in evidence_md.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if PLAIN_NUMBER_RE.search(line):
            if line not in seen:
                seen.add(line)
                out.append(line)
    return out


def inspect_case(input_json_path: Path) -> dict[str, Any]:
    input_json_path = input_json_path.resolve()
    base_dir = input_json_path.parent
    meta = json.loads(_read_text(input_json_path))

    task_text = str(meta.get("task", ""))
    word_target = _extract_word_target(task_text)
    material_rel_paths = meta.get("materials", [])
    if not isinstance(material_rel_paths, list):
        material_rel_paths = []

    missing_materials: list[str] = []
    loaded_materials: dict[str, str] = {}
    evidence_json_obj: Any = None
    evidence_md_text = ""
    outline_md_text = ""

    for rel in material_rel_paths:
        p = (base_dir / rel).resolve()
        if not p.exists():
            missing_materials.append(str(rel))
            continue
        content = _read_text(p)
        loaded_materials[str(rel)] = str(p)
        name_lower = p.name.lower()
        if name_lower.endswith(".json"):
            try:
                evidence_json_obj = json.loads(content)
            except json.JSONDecodeError as exc:
                missing_materials.append(f"{rel} (JSON parse error: {exc})")
        elif "outline" in name_lower:
            outline_md_text += ("\n" if outline_md_text else "") + content
        else:
            evidence_md_text += ("\n" if evidence_md_text else "") + content

    flat_json = _flatten_json(evidence_json_obj) if evidence_json_obj is not None else []
    non_meta_json = [(k, v) for k, v in flat_json if not _is_meta_key(k)]
    evidence_combined_text = "\n".join(
        [f"{k}: {v}" for k, v in non_meta_json] + ([evidence_md_text] if evidence_md_text else [])
    )

    numeric_expressions = _extract_numeric_expressions(_normalize_minus_and_ranges(evidence_combined_text))
    canonical_numbers = _extract_canonical_numbers(evidence_combined_text)
    # Numeric whitelist strictly from confirmed evidence (evidence.json + evidence.md ONLY),
    # excluding input.json word-count targets (e.g. 350-500) and outline.md unverified questions.
    all_allowed_numbers = list(canonical_numbers)
    numeric_claims, comparator_claims = _extract_numeric_claims(non_meta_json, evidence_md_text)

    outline_buckets = _parse_outline(outline_md_text)
    unverified_blob = "\n".join(x["text"] for x in outline_buckets["unverified_or_pending"])
    unverified_numbers = [
        n for n in _extract_canonical_numbers(unverified_blob) if n not in set(all_allowed_numbers)
    ]

    # Explicit 6-slot checklist
    slot1_core = _collect_core_comparisons(evidence_md_text, non_meta_json)
    slot2_neg_power = _collect_matching_lines(NEGATIVE_POWER_KEYWORDS, evidence_md_text, non_meta_json)
    slot3_mechanisms = _collect_matching_lines(MECHANISM_KEYWORDS, evidence_md_text, non_meta_json)
    slot4_boundaries = _collect_matching_lines(BOUNDARY_KEYWORDS, evidence_md_text, non_meta_json)
    slot5_followup = _collect_matching_lines(FOLLOWUP_KEYWORDS, evidence_md_text, non_meta_json) + [
        x["text"] for x in outline_buckets["followup_work"]
    ]
    # Deduplicate slot5 preserving order
    slot5_followup = list(dict.fromkeys(slot5_followup))
    slot6_unverified = [x["text"] for x in outline_buckets["unverified_or_pending"]] + [
        f"MISSING: {m}" for m in missing_materials
    ]

    documented_boundaries = list(dict.fromkeys(slot4_boundaries + slot2_neg_power))

    boundary_signals: list[str] = []
    boundary_blob = "\n".join(
        documented_boundaries
        + [x["text"] for x in outline_buckets["documented_boundary"]]
        + [task_text]
    )
    for kw in (
        "非随机", "阴性结果", "无显著", "未达显著", "放大验证", "中试", "小试",
        "功效", "效应范围", "独立验证", "观察性", "单中心", "分组", "阶段",
        "non-randomized", "negative", "scale-up", "power", "independent validation",
    ):
        if kw.lower() in boundary_blob.lower():
            boundary_signals.append(kw)

    ledger: dict[str, Any] = {
        "case_id": meta.get("case_id", "UNKNOWN"),
        "question_id": meta.get("question_id", ""),
        "output_mode": meta.get("output_mode", "natural_text"),
        "task": task_text,
        "word_target": word_target,
        "input_path": str(input_json_path),
        "loaded_materials": loaded_materials,
        "missing_materials": missing_materials,
        "slots": {
            "1_core_comparisons_and_estimates": slot1_core,
            "2_negative_results_and_power": slot2_neg_power,
            "3_mechanisms": slot3_mechanisms,
            "4_documented_boundaries": slot4_boundaries,
            "5_author_followup": slot5_followup,
            "6_unverified_or_missing": slot6_unverified,
        },
        "numeric_expressions": numeric_expressions,
        "canonical_numbers": canonical_numbers,
        "all_allowed_numbers": all_allowed_numbers,
        "unverified_numbers": unverified_numbers,
        "numeric_claims": numeric_claims,
        "comparator_claims": comparator_claims,
        "documented_boundaries": documented_boundaries,
        "boundary_signals": boundary_signals,
        "followup_items": slot5_followup,
        "outline_buckets": outline_buckets,
        "evidence_facts_flat": [{"key": k, "value": v} for k, v in non_meta_json],
    }
    return ledger


def _find_default_input_json() -> Path | None:
    candidates = [
        Path.cwd() / "input.json",
        Path("/app/input.json"),
        Path("/app/case/input.json"),
    ]
    for c in candidates:
        if c.exists():
            return c
    for p in sorted(Path.cwd().rglob("input.json")):
        return p
    return None


def _print_compact_summary(ledger: dict[str, Any], out_path: Path) -> None:
    wt = ledger["word_target"]
    target_str = f"{wt['min']}-{wt['max']} {wt['unit']}" if wt["min"] and wt["max"] else "unspecified"
    print(f"[EVIDENCE LEDGER] case={ledger['case_id']} lang={wt['language']} editorial_target={target_str} mode={ledger['output_mode']}")
    print(f"Saved: {out_path}")
    slots = ledger["slots"]
    slot_labels = [
        ("1_core_comparisons_and_estimates", "Slot 1 | 核心对比与点估计/区间"),
        ("2_negative_results_and_power", "Slot 2 | 阴性结果与功效效应范围"),
        ("3_mechanisms", "Slot 3 | 机制解释"),
        ("4_documented_boundaries", "Slot 4 | 真实设计/验证边界 [MUST KEEP NEUTRALLY]"),
        ("5_author_followup", "Slot 5 | 作者后续工作衔接"),
        ("6_unverified_or_missing", "Slot 6 | 待核实/缺失项 [DO NOT TURN INTO DEFECTS]"),
    ]
    for key, label in slot_labels:
        items = slots.get(key, [])
        print(f"\n{label} ({len(items)}):")
        for it in items[:8]:
            print(f"  - {it}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Inspect W05 case materials and emit 6-slot evidence ledger JSON.")
    parser.add_argument("--input", "-i", type=str, default=None, help="Path to case input.json")
    parser.add_argument(
        "--out",
        "-o",
        type=str,
        default="/app/work/evidence_ledger.json",
        help="Output path for evidence_ledger.json",
    )
    args = parser.parse_args(argv)

    input_path = Path(args.input) if args.input else _find_default_input_json()
    if input_path is None or not input_path.exists():
        print("ERROR: input.json not found. Pass --input <path/to/input.json>.", file=sys.stderr)
        return 2

    ledger = inspect_case(input_path)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(ledger, ensure_ascii=False, indent=2), encoding="utf-8")
    _print_compact_summary(ledger, out_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
