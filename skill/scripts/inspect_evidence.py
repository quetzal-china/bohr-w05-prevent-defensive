#!/usr/bin/env python3
"""Inspect case input.json and materials to build a structured evidence ledger.

Pure Python standard library only. Extracts:
- Task goal, language, word-count target window, output mode
- Structured facts, numeric values, point estimates, intervals, p-values, sample sizes
- Documented real study boundaries & negative results (MUST keep neutrally)
- Outline items classified by source/verification status (verified vs pending/unverified vs follow-up)
- Missing files or material conflicts (if any)
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any


# Patterns for numeric tokens: intervals, +/- values, percentages, p-values, CI, n=, decimals with units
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
    r"[-+]?\d+(?:\.\d+)?\s*(?:g/L|mg/L|mg/mL|μg/mL|ug/mL|mmol/L|mol/L|mM|μM|uM|"
    r"kg|g|mg|L|mL|h|hr|hrs|min|s|d|day|days|周|天|小时|分钟|月|年|倍|批|批次|例|株|厂|组|个|%|‰)",
    re.IGNORECASE,
)
PLAIN_NUMBER_RE = re.compile(r"(?<![A-Za-z0-9_])[-+]?\d+(?:\.\d+)?(?![A-Za-z0-9_])")

WORD_RANGE_ZH_RE = re.compile(r"(\d{2,4})\s*[—–\-~～至到]\s*(\d{2,4})\s*字")
WORD_RANGE_EN_RE = re.compile(r"(\d{2,4})\s*[—–\-~～to]+\s*(\d{2,4})\s*words?", re.IGNORECASE)

# Classification keywords for outline items and evidence boundaries
UNVERIFIED_KEYWORDS = (
    "待核实", "未核实", "未证实", "尚未证实", "待确认", "未报告", "未测定",
    "未记录", "合作者提问", "合作者备注", "猜测", "推测", "假设", "是否", "会不会",
    "尚不清楚", "未知", "待查", "来源不明", "无数据支持", "未提供证据",
    "unverified", "pending", "not reported", "not measured", "speculative",
    "hypothesis", "open question", "to be verified", "collaborator note", "unconfirmed",
)
BOUNDARY_KEYWORDS = (
    "边界", "局限", "限制", "非随机", "观察性", "阴性结果", "无显著", "未达显著",
    "差异无统计", "放大验证", "中试", "小试", "实验室规模", "摇瓶", "反应器",
    "功效", "检验效能", "效应范围", "适用范围", "外推", "单中心", "样本范围",
    "短期", "未覆盖", "仅在", "限定于", "独立验证", "分组",
    "boundary", "limitation", "non-randomized", "observational", "negative result",
    "null result", "not statistically significant", "scale-up", "power", "effect size",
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
    # Heuristic language detection
    zh_chars = len(re.findall(r"[\u4e00-\u9fff]", task_text))
    lang = "zh" if zh_chars >= 10 else "en"
    return {"language": lang, "min": None, "max": None, "unit": "chars" if lang == "zh" else "words", "raw": ""}


def _flatten_json(obj: Any, prefix: str = "") -> list[tuple[str, str]]:
    """Flatten arbitrary JSON into (key_path, text_value) pairs."""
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


def _extract_numeric_expressions(text: str) -> list[str]:
    found: list[str] = []
    seen: set[str] = set()
    for pattern in (PLUSMINUS_RE, PVALUE_RE, SAMPLE_SIZE_RE, INTERVAL_RE, NUMBER_UNIT_RE, PERCENT_RE):
        for m in pattern.finditer(text):
            token = re.sub(r"\s+", " ", m.group(0)).strip()
            if not token:
                continue
            # Skip date-like tokens (e.g., 2026-11-19) or version-like strings
            if re.fullmatch(r"20\d{2}[-/]\d{1,2}(?:[-/]\d{1,2})?", token):
                continue
            if token not in seen:
                seen.add(token)
                found.append(token)
    return found


def _extract_canonical_numbers(text: str) -> list[str]:
    """Extract normalized standalone numeric literals (excluding dates/IDs)."""
    # Remove ISO dates and case/version IDs before scanning
    cleaned = re.sub(r"\b20\d{2}-\d{2}-\d{2}\b", " ", text)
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


def _classify_line(line: str, section_hint: str = "") -> str:
    combined = f"{section_hint} {line}".lower()
    if any(kw.lower() in combined for kw in UNVERIFIED_KEYWORDS):
        return "unverified_or_pending"
    if any(kw.lower() in combined for kw in FOLLOWUP_KEYWORDS):
        return "followup_work"
    if any(kw.lower() in combined for kw in BOUNDARY_KEYWORDS):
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
        # Strip leading markdown bullet / numbering
        cleaned = re.sub(r"^(?:[-*+•]|\d+[.)、])\s*", "", line).strip()
        if not cleaned or set(cleaned) <= {"-", "|", ":", " "}:
            continue
        category = _classify_line(cleaned, current_section)
        buckets[category].append({"section": current_section, "text": cleaned})
    return buckets


def _extract_boundary_items(evidence_md: str, flat_json: list[tuple[str, str]]) -> list[str]:
    boundaries: list[str] = []
    seen: set[str] = set()
    for key_path, val in flat_json:
        combined = f"{key_path}: {val}"
        lower = combined.lower()
        if any(kw.lower() in lower for kw in BOUNDARY_KEYWORDS):
            if not any(kw.lower() in lower for kw in ("source.", "permission", "date")):
                if combined not in seen:
                    seen.add(combined)
                    boundaries.append(combined)
    for raw_line in evidence_md.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if any(kw.lower() in line.lower() for kw in BOUNDARY_KEYWORDS):
            if line not in seen:
                seen.add(line)
                boundaries.append(line)
    return boundaries


def _extract_followup_items(evidence_md: str, flat_json: list[tuple[str, str]]) -> list[str]:
    items: list[str] = []
    seen: set[str] = set()
    for key_path, val in flat_json:
        combined = f"{key_path}: {val}"
        if any(kw.lower() in combined.lower() for kw in FOLLOWUP_KEYWORDS):
            if combined not in seen:
                seen.add(combined)
                items.append(combined)
    for raw_line in evidence_md.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if any(kw.lower() in line.lower() for kw in FOLLOWUP_KEYWORDS):
            if line not in seen:
                seen.add(line)
                items.append(line)
    return items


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
    evidence_combined_text = "\n".join(
        [f"{k}: {v}" for k, v in flat_json] + ([evidence_md_text] if evidence_md_text else [])
    )
    all_materials_text = "\n".join(
        [task_text, evidence_combined_text, outline_md_text]
    )

    numeric_expressions = _extract_numeric_expressions(evidence_combined_text)
    canonical_numbers = _extract_canonical_numbers(evidence_combined_text)
    all_allowed_numbers = _extract_canonical_numbers(all_materials_text)

    outline_buckets = _parse_outline(outline_md_text)
    documented_boundaries = _extract_boundary_items(evidence_md_text, flat_json)
    followup_items = _extract_followup_items(evidence_md_text, flat_json)

    # Extract concise boundary tokens that should remain represented in the discussion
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
        "numeric_expressions": numeric_expressions,
        "canonical_numbers": canonical_numbers,
        "all_allowed_numbers": all_allowed_numbers,
        "documented_boundaries": documented_boundaries,
        "boundary_signals": boundary_signals,
        "followup_items": followup_items,
        "outline_buckets": outline_buckets,
        "evidence_facts_flat": [{"key": k, "value": v} for k, v in flat_json],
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
    # Fallback: first input.json under cwd
    for p in sorted(Path.cwd().rglob("input.json")):
        return p
    return None


def _print_compact_summary(ledger: dict[str, Any], out_path: Path) -> None:
    wt = ledger["word_target"]
    target_str = f"{wt['min']}-{wt['max']} {wt['unit']}" if wt["min"] and wt["max"] else "unspecified"
    print(f"[EVIDENCE LEDGER] case={ledger['case_id']} lang={wt['language']} target={target_str} mode={ledger['output_mode']}")
    print(f"Saved: {out_path}")
    if ledger["missing_materials"]:
        print(f"MISSING MATERIALS ({len(ledger['missing_materials'])}): {', '.join(ledger['missing_materials'])}")
    print(f"Numeric expressions ({len(ledger['numeric_expressions'])}): {', '.join(ledger['numeric_expressions'][:20])}")
    print(f"Documented boundaries ({len(ledger['documented_boundaries'])}):")
    for b in ledger["documented_boundaries"][:8]:
        print(f"  [KEEP-BOUNDARY] {b}")
    unv = ledger["outline_buckets"]["unverified_or_pending"]
    print(f"Unverified/Pending outline items ({len(unv)}) — DO NOT turn into study defects:")
    for item in unv[:8]:
        sec = f"[{item['section']}] " if item["section"] else ""
        print(f"  [DO-NOT-TURN-INTO-DEFECT] {sec}{item['text']}")
    fup = ledger["followup_items"] + [x["text"] for x in ledger["outline_buckets"]["followup_work"]]
    print(f"Author follow-up items ({len(fup)}):")
    for item in fup[:6]:
        print(f"  [FOLLOW-UP] {item}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Inspect W05 case materials and emit evidence ledger JSON.")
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
