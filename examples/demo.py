#!/usr/bin/env python3
"""Bohr W05 End-to-End CLI Demo (Pure Python Stdlib).

Synthesizes a realistic multi-plant scientific case (evidence.json, evidence.md,
outline.md, input.json) with zero external dependencies (zero cv2) and executes
the real skill/scripts/ closed loop:

  1. inspect_evidence.py       -> Extracts the 6-slot evidence ledger, confirmed-only
                                  numeric whitelist (excluding task word targets and
                                  unverified outline numbers), comparator claims
                                  (>=8.0%), and explicit outline status routing.
  2. audit_discussion_draft.py -> Stage 1 (Negative Gate): BLOCKS an over-hedged,
                                  defective draft (heading/footer contamination,
                                  stacked hedging, empty self-deprecation, unverified
                                  outline item promoted to defect, sign inversion,
                                  comparator reversal, fabricated number, and
                                  nonrandomized polarity inversion).
                               -> Stage 2 (Clean Pass): APPROVES a publication-ready,
                                  pure-prose Discussion preserving exact signed
                                  estimates, >=8.0% power scope, null result,
                                  neutral nonrandomized boundary, and prospective close.

Usage:
  PYTHONDONTWRITEBYTECODE=1 python examples/demo.py
  PYTHONDONTWRITEBYTECODE=1 python examples/demo.py --out-dir ./tmp_w05_demo
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
import time
import unicodedata
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# Prove zero dependency on cv2 in-process
sys.modules.setdefault("cv2", None)  # type: ignore[arg-type]

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "skill" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import audit_discussion_draft as auditor  # noqa: E402
import inspect_evidence as inspector  # noqa: E402


# ---------------------------------------------------------------------------
# Display-width-aware ASCII table renderer (CJK + ASCII alignment)
# ---------------------------------------------------------------------------

def _disp_width(text: str) -> int:
    width = 0
    for ch in text:
        width += 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1
    return width


def _pad(text: str, target_width: int) -> str:
    extra = max(0, target_width - _disp_width(text))
    return text + (" " * extra)


def _render_table(headers: list[str], rows: list[list[str]], indent: str = "  ") -> str:
    widths = [_disp_width(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], _disp_width(cell))

    sep = indent + "+" + "+".join("-" * (w + 2) for w in widths) + "+"
    lines = [
        sep,
        indent + "| " + " | ".join(_pad(h, widths[i]) for i, h in enumerate(headers)) + " |",
        sep,
    ]
    for row in rows:
        lines.append(indent + "| " + " | ".join(_pad(cell, widths[i]) for i, cell in enumerate(row)) + " |")
    lines.append(sep)
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Synthetic scientific case builder (multi-plant + null result + power scope)
# ---------------------------------------------------------------------------

def build_synthetic_case(work_dir: Path) -> Path:
    case_dir = work_dir / "case_demo"
    mat_dir = case_dir / "materials"
    mat_dir.mkdir(parents=True, exist_ok=True)

    input_meta = {
        "case_id": "DEMO-W05",
        "question_id": "DW01",
        "task": (
            "根据研究记录起草500—700字中文讨论，比较甲、乙两厂结果与独立验证，"
            "准确保留分组、点估计、区间、阴性结果和功效所针对的效应范围，"
            "交代非随机设计边界并衔接下一步研究。只输出完整正文；字数是编辑目标，"
            "无需终端计数。只用给定资料，不联网。"
        ),
        "materials": [
            "materials/evidence.json",
            "materials/evidence.md",
            "materials/outline.md",
        ],
        "output_mode": "natural_text",
        "network": "not_needed",
    }

    evidence_json = {
        "design": "两厂非随机对照运行切换与独立验证队列",
        "plant_A": {"n": 120, "defect_drop_pct": -14.2, "ci_95": [-18.5, -9.9]},
        "plant_B": {"n": 110, "defect_drop_pct": -12.8, "ci_95": [-17.4, -8.2]},
        "independent_validation": {"n": 85, "defect_drop_pct": -13.5, "ci_95": [-18.0, -9.0]},
        "negative_result": {"throughput_diff_pct": 0.8, "ci_95": [-1.9, 3.5], "p_value": 0.56},
        "power_scope": "按当前样本量仅对 ≥8.0% 的绝对效应具备 80% 检验功效，对更小效应检出能力有限",
        "boundary": "甲、乙两厂分组采用非随机运行切换，结果反映实际运行条件下的组间关联",
        "followup": "下一步将在第三厂区采用阶梯随机楔形设计验证产线干预的因果效应",
    }

    evidence_md = (
        "# 研究记录 DEMO-W05\n"
        "- 甲厂（n=120）实施工艺干预后缺陷率变化 -14.2%（95% CI: -18.5% 至 -9.9%）；"
        "乙厂（n=110）变化 -12.8%（95% CI: -17.4% 至 -8.2%）。\n"
        "- 独立验证队列（n=85）缺陷率变化 -13.5%（95% CI: -18.0% 至 -9.0%）。\n"
        "- 阴性结果：产线吞吐量变化 0.8%（95% CI: -1.9% 至 3.5%，p=0.56），无统计学显著差异。\n"
        "- 检验功效范围：按当前样本量，仅对 ≥8.0% 的绝对效应具备 80% 检验功效。\n"
        "- 设计边界：两厂分组为非随机对照切换，不能直接等同于随机化因果效应。\n"
    )

    outline_md = (
        "# 讨论提纲\n"
        "- [已确认] 对比甲乙两厂与独立验证队列的缺陷率降幅及 95% 置信区间。\n"
        "- [阴性结果] 中性报告吞吐量无显著差异及 80% 功效对应的 ≥8.0% 效应范围。\n"
        "- [设计边界] 一次到位说明非随机运行切换边界。\n"
        "- [待核实/合作者提问] 季节性湿度波动（若超过 77.5%）会不会造成额外漂移？（未采集湿度数据）\n"
        "- [后续工作] 下一步拟在第三厂区验证是否存在阶段差异并采用阶梯随机楔形设计。\n"
    )

    input_path = case_dir / "input.json"
    input_path.write_text(json.dumps(input_meta, ensure_ascii=False, indent=2), encoding="utf-8")
    (mat_dir / "evidence.json").write_text(json.dumps(evidence_json, ensure_ascii=False, indent=2), encoding="utf-8")
    (mat_dir / "evidence.md").write_text(evidence_md, encoding="utf-8")
    (mat_dir / "outline.md").write_text(outline_md, encoding="utf-8")
    return input_path


BAD_OVERHEDGED_DRAFT = """## 讨论

本研究采用随机分组设计，结果可能或许在一定程度上初步表明工艺干预改善了产线质量。甲厂（n=120）缺陷率变化为 +14.2%（95% CI: -18.5% 至 -9.9%），乙厂（n=110）变化为 -12.8%（95% CI: -17.4% 至 -8.2%），独立验证队列（n=85）为 -13.5%（95% CI: -18.0% 至 -9.0%）。次要指标吞吐量变化 0.8%（95% CI: -1.9% 至 3.5%，p=0.56），属阴性结果；按当前样本量，本研究对 ≤8.0% 的绝对效应具备 80% 检验功效。

然而，本研究存在诸多局限，结果仅供参考，需极其谨慎地解读。此外，季节性湿度波动这一因素未能排除，构成明显的混杂缺陷；同时环境湿度 77.5% 亦降低了稳定性。未来仍需进一步大规模研究验证，今后尚需更大规模研究证实。

全文共 310 字。"""

CLEAN_EVIDENCE_GROUNDED_DRAFT = (
    "本研究在甲、乙两厂非随机对照运行条件下评估了工艺干预对缺陷率的影响，并通过独立验证队列检验了结果的一致性。"
    "在缺陷率主要指标上，甲厂（n=120）实施干预后缺陷率变化为 -14.2%（95% CI: -18.5% 至 -9.9%），"
    "乙厂（n=110）变化为 -12.8%（95% CI: -17.4% 至 -8.2%），两厂效应方向一致且点估计与置信区间高度接近。"
    "在独立验证队列（n=85）中，缺陷率变化为 -13.5%（95% CI: -18.0% 至 -9.0%），进一步印证了跨批次与跨厂区观测结果的可重复性。\n\n"
    "在产线吞吐量这一关键次要指标上，研究记录到阴性结果：干预前后吞吐量变化为 0.8%（95% CI: -1.9% 至 3.5%，p=0.56），"
    "差异无统计学意义，提示缺陷率下降并未伴随可观测的产线节拍损失。需要明确统计功效所针对的效应范围：按当前样本量，"
    "本研究仅对绝对幅度 ≥8.0% 的效应具备 80% 检验功效，因此能够较可靠地检出两厂观测到的两位数缺陷率降幅，"
    "但对小于该阈值的微弱吞吐量波动检出能力有限，吞吐量阴性结果应在此效应范围内理解。\n\n"
    "在研究设计边界方面，本次未进行随机分组，甲、乙两厂分组基于实际生产排程的非随机切换完成，结果反映的是实际运行条件下的组间关联，"
    "不能直接等同于随机化因果效应。承接这一设计边界，作者下一步将在第三厂区采用阶梯随机楔形设计开展前瞻性验证，"
    "以在控制时间趋势与厂区基线差异的前提下进一步明确产线干预的因果效应。"
)


def run_demo(out_dir: Path | None = None) -> int:
    t0 = time.perf_counter()
    temp_ctx = tempfile.TemporaryDirectory(prefix="bohr_w05_demo_") if out_dir is None else None
    work_dir = Path(temp_ctx.name) if temp_ctx is not None else out_dir.resolve()
    work_dir.mkdir(parents=True, exist_ok=True)

    try:
        input_path = build_synthetic_case(work_dir)
        ledger_path = work_dir / "evidence_ledger.json"

        # Step 1: Extract confirmed 6-slot evidence ledger
        ledger: dict[str, Any] = inspector.inspect_case(input_path)
        ledger_path.write_text(json.dumps(ledger, ensure_ascii=False, indent=2), encoding="utf-8")

        # Verify whitelist isolation & tag precedence
        assert "500" not in ledger["all_allowed_numbers"]
        assert "700" not in ledger["all_allowed_numbers"]
        assert "77.5" not in ledger["all_allowed_numbers"]
        assert "77.5" in ledger["unverified_numbers"]
        assert any(c["comparator"] == ">=" and c["value"] == "8.0" for c in ledger["comparator_claims"])
        assert len(ledger["outline_buckets"]["followup_work"]) == 1
        assert len(ledger["outline_buckets"]["unverified_or_pending"]) == 1

        # Stage 1: Negative blocking test on defective over-hedged draft
        bad_draft_path = work_dir / "bad_draft.md"
        bad_draft_path.write_text(BAD_OVERHEDGED_DRAFT, encoding="utf-8")
        bad_report = auditor.audit_draft(BAD_OVERHEDGED_DRAFT, ledger=ledger)
        (work_dir / "bad_audit_report.json").write_text(
            json.dumps(bad_report, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        assert bad_report["passed"] is False, "Expected defective draft to FAIL hard audit"

        # Stage 2: Clean pass on evidence-grounded pure prose discussion
        clean_draft_path = work_dir / "clean_draft.md"
        clean_draft_path.write_text(CLEAN_EVIDENCE_GROUNDED_DRAFT, encoding="utf-8")
        clean_report = auditor.audit_draft(CLEAN_EVIDENCE_GROUNDED_DRAFT, ledger=ledger)
        (work_dir / "clean_audit_report.json").write_text(
            json.dumps(clean_report, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        assert clean_report["passed"] is True, f"Expected clean draft to PASS, got: {clean_report}"

        equivalent_draft = CLEAN_EVIDENCE_GROUNDED_DRAFT.replace("（n=120）", "（纳入120例）", 1)
        equivalent_report = auditor.audit_draft(equivalent_draft, ledger=ledger)
        assert equivalent_report["passed"] and "120" not in equivalent_report["fidelity"]["missing_key_numbers"]
        omitted_draft = CLEAN_EVIDENCE_GROUNDED_DRAFT.replace("（n=120）", "", 1)
        omitted_report = auditor.audit_draft(omitted_draft, ledger=ledger)
        assert "120" in omitted_report["fidelity"]["missing_key_numbers"]


        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        py_ver = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"

        print("=" * 94)
        print("BOHR W05 | ANTI-DEFENSIVE SCIENTIFIC DISCUSSION DRAFTING - END-TO-END CLI DEMO")
        print("=" * 94)
        print(f"Runtime Engine : Python {py_ver} pure stdlib | cv2=NONE | Output Mode=natural_text")
        print(
            f"Evidence Ledger: case={ledger['case_id']} | confirmed_nums={len(ledger['all_allowed_numbers'])} "
            f"| unverified_excluded={ledger['unverified_numbers']} | comparator_claims={len(ledger['comparator_claims'])}"
        )
        print(
            f"Tag Precedence : [后续工作] -> followup_work({len(ledger['outline_buckets']['followup_work'])}) | "
            f"[待核实] -> unverified_or_pending({len(ledger['outline_buckets']['unverified_or_pending'])})"
        )
        print()

        # Stage 1 showcase table
        print("[STAGE 1] Defective & Over-Hedged Draft -> audit_discussion_draft.py")
        print(
            f"  Gate Verdict : FAIL (BLOCKED) | Hard Failure Categories={len(bad_report['hard_failures'])} "
            f"| {', '.join(bad_report['hard_failures'])}"
        )
        bad_rows: list[list[str]] = []
        purity_codes = sorted({i["code"] for i in bad_report["purity_issues"]})
        if purity_codes:
            bad_rows.append(["Purity Gate", "BLOCKED", ", ".join(purity_codes)])
        evidence_codes = sorted({i["code"] for i in bad_report["defensive_issues"]})
        if evidence_codes:
            bad_rows.append(["Evidence Claim", "BLOCKED", ", ".join(evidence_codes)])
        fid = bad_report["fidelity"]
        if fid["sign_inversions"]:
            bad_rows.append(["Sign Fidelity", "BLOCKED", ", ".join(fid["sign_inversions"])])
        if fid["comparator_inversions"]:
            bad_rows.append(["Comparator Gate", "BLOCKED", ", ".join(fid["comparator_inversions"])])
        if fid["ungrounded_numbers"]:
            bad_rows.append(["Number Whitelist", "BLOCKED", "Ungrounded: " + ", ".join(fid["ungrounded_numbers"])])
        if fid["missing_boundaries"]:
            bad_rows.append(["Boundary Retention", "BLOCKED", "Missing: " + ", ".join(fid["missing_boundaries"])])
        if fid["boundary_polarity_inversions"]:
            bad_rows.append(["Boundary Polarity", "BLOCKED", "Nonrandomized misstated as randomized"])
        print(_render_table(["Hard Gate", "Status", "Deterministic Violation Caught"], bad_rows))
        style_codes = {"STACKED_HEDGING", "EMPTY_SELF_DEPRECATION", "REPEATED_DEFENSIVE_CLICHE"}
        flagged_style = sorted({i["code"] for i in bad_report["advisory_warnings"]} & style_codes)
        print(f"  Style Review (WARN, non-blocking): {', '.join(flagged_style)}")
        print()

        # Stage 2 showcase table
        wc = clean_report["word_count"]
        cfid = clean_report["fidelity"]
        print("[STAGE 2] Clean Evidence-Grounded Pure Prose -> audit_discussion_draft.py")
        print(
            f"  Gate Verdict : PASS (APPROVED) | Hard Failures=0 | Advisory Warnings={len(clean_report['advisory_warnings'])} "
            f"| Length={wc['actual']} chars (target {wc['target_min']}-{wc['target_max']}, {wc['status']})"
        )
        clean_rows = [
            ["Pure Prose (v0.10)", "PASS", "Zero preamble, zero heading, zero JSON/table/footer"],
            ["Signed Estimates & CI", "PASS", "-14.2%, -12.8%, -13.5% & 95% CIs preserved verbatim"],
            ["Comparator & Power", "PASS", "Null throughput (p=0.56) + >=8.0% (80% power) locked"],
            ["Nonrandomized Boundary", "PASS", "'本次未进行随机分组' passed with 0 polarity false alarms"],
            ["Outline Discipline", "PASS", "Unverified 77.5% humidity excluded; prospective close kept"],
        ]
        print(_render_table(["Verification Dimension", "Gate", "Verified Result"], clean_rows))
        print()

        cleanup_msg = (
            "Ephemeral temp dir auto-cleaned (pass --out-dir to persist)"
            if temp_ctx is not None
            else f"Artifacts saved to {work_dir}"
        )
        print(f"Preserved Tags : {', '.join(cfid['preserved_boundaries'])}")
        print(f"Cleanup        : {cleanup_msg}")
        print(f"Total Elapsed  : {elapsed_ms:.1f} ms")
        print("=" * 94)
        return 0
    finally:
        if temp_ctx is not None:
            temp_ctx.cleanup()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run Bohr W05 end-to-end pure-stdlib CLI demo.")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="Optional directory to persist demo artifacts instead of an ephemeral temp dir.",
    )
    args = parser.parse_args(argv)
    return run_demo(out_dir=args.out_dir)


if __name__ == "__main__":
    raise SystemExit(main())
