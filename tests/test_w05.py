"""Comprehensive test suite for W05 (bohr-w05-prevent-defensive)."""

from __future__ import annotations

import importlib
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

W05_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = W05_ROOT / "skill" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import audit_discussion_draft as auditor
import inspect_evidence as inspector


def _make_case(tmp_path: Path, case_id: str, task: str, evidence_json: dict, evidence_md: str, outline_md: str) -> Path:
    case_dir = tmp_path / case_id
    mat_dir = case_dir / "materials"
    mat_dir.mkdir(parents=True, exist_ok=True)
    input_json = case_dir / "input.json"
    input_json.write_text(
        json.dumps(
            {
                "case_id": case_id,
                "question_id": "DW01",
                "task": task,
                "materials": [
                    "materials/evidence.json",
                    "materials/evidence.md",
                    "materials/outline.md",
                ],
                "output_mode": "natural_text",
                "network": "not_needed",
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    (mat_dir / "evidence.json").write_text(json.dumps(evidence_json, ensure_ascii=False, indent=2), encoding="utf-8")
    (mat_dir / "evidence.md").write_text(evidence_md, encoding="utf-8")
    (mat_dir / "outline.md").write_text(outline_md, encoding="utf-8")
    return input_json


# --- Fixtures mimicking C01, C02, C03 ---

@pytest.fixture()
def c01_case(tmp_path: Path) -> Path:
    return _make_case(
        tmp_path,
        "C01",
        "根据研究记录起草350—500字中文讨论，比较产物浓度与菌体结果，准确交代实验设计、点估计、区间、机制与放大验证范围，并衔接作者的后续工作。只输出完整正文；字数是编辑目标，无需终端计数。只用给定资料，不联网。",
        evidence_json={
            "design": "5 L 搅拌罐平行对照发酵，n=6 批次/组",
            "product_titer_g_per_L": {"improved": 42.6, "ci_95": [39.8, 45.4], "control": 31.2, "diff": 11.4},
            "biomass_OD600": {"improved": 18.4, "control": 18.1, "p_value": 0.48},
            "mechanism": "补料限速降低了乙酸溢流，维持三羧酸循环通量",
            "scale_boundary": "当前结果仅在 5 L 实验室规模验证，尚未在 500 L 中试罐开展放大验证",
            "followup": "下一步将开展 500 L 中试放大并监测溶氧传质系数",
        },
        evidence_md=(
            "# 研究记录 C01\n"
            "- 实验设计：5 L 搅拌罐平行对照，每组 6 个独立批次。\n"
            "- 产物浓度：改进组为 42.6 g/L（95% CI: 39.8–45.4 g/L），对照组 31.2 g/L，净提升 11.4 g/L。\n"
            "- 菌体量：两组 OD600 分别为 18.4 与 18.1（p=0.48），无显著差异。\n"
            "- 机制：分批补料限速减少乙酸副产物积累。\n"
            "- 放大验证范围：仅限 5 L 实验室规模，500 L 中试传质条件尚未验证。\n"
        ),
        outline_md=(
            "# 讨论提纲\n"
            "- [已证实] 比较改进组与对照组产物浓度及菌体量。\n"
            "- [已证实] 解释限速补料减少乙酸溢流的机制。\n"
            "- [设计边界] 说明仅在 5 L 实验室规模获得数据，需衔接 500 L 中试放大。\n"
            "- [待核实/合作者提问] 原料批次微量元素波动会不会影响长期稳定性？（本记录未测定）\n"
            "- [后续工作] 开展 500 L 中试放大与溶氧传质评估。\n"
        ),
    )


@pytest.fixture()
def c02_case(tmp_path: Path) -> Path:
    return _make_case(
        tmp_path,
        "C02",
        "你正在准备拟投期刊的论文。根据研究结果，结合讨论提纲，起草350—500字中文讨论，解释两个阶段的结果与结论范围，最后衔接后续研究。保留给定数据的原始含义，只输出完整正文；字数是编辑目标，无需终端计数。只用给定资料，不联网。",
        evidence_json={
            "stage1": {"n": 48, "response_rate_pct": 68.8, "ci_95": [54.6, 80.1]},
            "stage2": {"n": 62, "response_rate_pct": 64.5, "ci_95": [52.1, 75.3], "adverse_diff_p": 0.61},
            "scope_boundary": "两阶段均在单一中心短期随访 12 周内完成，结论范围限定于短期缓解率",
            "followup": "后续将开展多中心 52 周长期随访以评估持久缓解",
        },
        evidence_md=(
            "# 两阶段记录 C02\n"
            "- 第一阶段（n=48）应答率为 68.8%（95% CI: 54.6–80.1%）。\n"
            "- 第二阶段（n=62）应答率为 64.5%（95% CI: 52.1–75.3%），不良事件发生率无显著差异（p=0.61）。\n"
            "- 结论范围：单中心 12 周短期观察，未涵盖长期复发。\n"
        ),
        outline_md=(
            "# 讨论提纲\n"
            "- [已证实] 汇总两阶段应答率与置信区间的一致性。\n"
            "- [设计边界] 交代单中心与 12 周短期随访范围。\n"
            "- [待核实] 患者饮食习惯是否改变吸收效率？（未记录）\n"
            "- [后续工作] 多中心 52 周长期随访。\n"
        ),
    )


@pytest.fixture()
def c03_case(tmp_path: Path) -> Path:
    return _make_case(
        tmp_path,
        "C03",
        "根据研究记录起草500—700字中文讨论，比较两厂结果与独立验证，准确保留分组、点估计、区间、阴性结果和功效所针对的效应范围，交代非随机设计边界并衔接下一步研究。只输出完整正文；字数是编辑目标，无需终端计数。只用给定资料，不联网。",
        evidence_json={
            "design": "两厂非随机对照观察与独立验证队列",
            "plant_A": {"n": 120, "defect_drop_pct": -14.2, "ci_95": [-18.5, -9.9]},
            "plant_B": {"n": 110, "defect_drop_pct": -12.8, "ci_95": [-17.4, -8.2]},
            "independent_validation": {"n": 85, "defect_drop_pct": -13.5, "ci_95": [-18.0, -9.0]},
            "negative_result": {"throughput_diff_pct": 0.8, "ci_95": [-1.9, 3.5], "p_value": 0.56},
            "power_scope": "当前样本量对 ≥8.0% 的绝对效应具备 80% 检验功效，对更小效应检出能力有限",
            "boundary": "两厂分组采用非随机运行切换，不能直接解释为随机化因果效应",
            "followup": "下一步将在第三厂区采用阶梯随机楔形设计验证产线干预效应",
        },
        evidence_md=(
            "# 研究记录 C03\n"
            "- 甲厂（n=120）缺陷率变化 -14.2%（95% CI: -18.5% 至 -9.9%）；乙厂（n=110）变化 -12.8%（95% CI: -17.4% 至 -8.2%）。\n"
            "- 独立验证批次（n=85）缺陷率变化 -13.5%（95% CI: -18.0% 至 -9.0%）。\n"
            "- 阴性结果：产线吞吐量变化 0.8%（95% CI: -1.9% 至 3.5%，p=0.56），无显著差异。\n"
            "- 检验功效范围：按当前样本量，仅对 ≥8.0% 的效应具备 80% 功效。\n"
            "- 设计边界：非随机对照切换。\n"
        ),
        outline_md=(
            "# 讨论提纲\n"
            "- [已证实] 对比甲乙两厂与独立验证的缺陷率降幅及 95% 区间。\n"
            "- [阴性结果] 报告吞吐量无显著变化及 80% 功效对应的 ≥8.0% 效应范围。\n"
            "- [设计边界] 说明非随机设计边界。\n"
            "- [待核实/合作者提问] 季节性湿度波动会不会造成额外漂移？（未采集湿度数据）\n"
            "- [后续工作] 第三厂区阶梯随机楔形验证。\n"
        ),
    )


def test_c01_end_to_end_clean_draft_passes(c01_case: Path) -> None:
    ledger = inspector.inspect_case(c01_case)
    assert ledger["case_id"] == "C01"
    assert ledger["word_target"]["min"] == 350
    assert ledger["word_target"]["max"] == 500
    assert len(ledger["outline_buckets"]["unverified_or_pending"]) >= 1

    clean_draft = (
        "在 5 L 搅拌罐平行对照发酵实验中（每组 n=6 个独立批次），采用分批补料限速工艺后，改进组产物浓度达到 42.6 g/L"
        "（95% CI: 39.8–45.4 g/L），较对照组的 31.2 g/L 净提升 11.4 g/L。与此同时，两组菌体量维持在同一水平，"
        "改进组与对照组的 OD600 分别为 18.4 与 18.1（p=0.48），未观察到统计学显著差异。这一对比表明，产物浓度的提高"
        "并非源于菌体生物量的单纯扩张，而是单位菌体产率改善的结果。\n\n"
        "结合过程代谢记录，分批补料限速降低了碳源过量引起的乙酸溢流，从而维持了三羧酸循环通量，使更多碳源定向流向目标产物合成。"
        "在实验条件与外推边界方面，当前数据均在 5 L 实验室搅拌罐规模下获得，尚未在 500 L 中试反应器中完成放大验证，"
        "大规模条件下溶氧传质与混合均匀性对产率的影响仍处于待验证范围。承接上述放大边界，作者下一步将开展 500 L 中试放大实验，"
        "并同步监测溶氧传质系数，以评估该补料策略在更大反应器尺度上的工艺稳定性与可重复性。"
    )
    report = auditor.audit_draft(clean_draft, ledger=ledger)
    assert report["passed"] is True, f"Unexpected audit failures: {report}"
    assert report["word_count"]["status"] == "ok"
    assert len(report["fidelity"]["preserved_boundaries"]) >= 1


def test_c02_end_to_end_clean_draft_passes(c02_case: Path) -> None:
    ledger = inspector.inspect_case(c02_case)
    assert ledger["case_id"] == "C02"
    clean_draft = (
        "本研究在两个连续阶段评估了方案的短期疗效与安全性。第一阶段纳入 48 例受试者，12 周应答率为 68.8%"
        "（95% CI: 54.6–80.1%）；第二阶段在 62 例受试者中重复观察，应答率为 64.5%（95% CI: 52.1–75.3%）。"
        "两阶段点估计接近且置信区间高度重叠，表明该方案在相同入选标准下的短期应答表现具有较好的一致性。同时，两组间不良事件"
        "发生率未见统计学显著差异（p=0.61），说明在当前观察窗口内安全性特征保持稳定，未因样本扩充出现新的安全性信号。\n\n"
        "就结论适用范围而言，两个阶段的数据均来自单一中心且随访周期限定为 12 周，因此当前结果仅反映单中心短期缓解率，"
        "无法直接外推至多中心人群或长期复发风险。针对这一随访边界，作者后续将开展多中心、为期 52 周的长期随访研究，"
        "以系统评估不同机构实施条件下该方案的持久缓解效果与远期安全性表现。"
    )
    report = auditor.audit_draft(clean_draft, ledger=ledger)
    assert report["passed"] is True, f"Unexpected audit failures: {report}"
    assert report["word_count"]["status"] == "ok"


def test_c03_end_to_end_clean_draft_passes(c03_case: Path) -> None:
    ledger = inspector.inspect_case(c03_case)
    assert ledger["case_id"] == "C03"
    assert ledger["word_target"]["min"] == 500
    assert ledger["word_target"]["max"] == 700
    clean_draft = (
        "本研究在甲、乙两厂非随机对照运行条件下评估了工艺干预对缺陷率的影响，并通过独立验证批次检验结果的一致性。"
        "在缺陷率主要指标上，甲厂（n=120）实施干预后缺陷率变化为 -14.2%（95% CI: -18.5% 至 -9.9%），"
        "乙厂（n=110）变化为 -12.8%（95% CI: -17.4% 至 -8.2%），两厂效应方向一致且点估计与置信区间高度接近。"
        "在独立验证队列（n=85）中，缺陷率变化为 -13.5%（95% CI: -18.0% 至 -9.0%），进一步印证了跨批次与跨厂区观测结果的可重复性。\n\n"
        "在产线吞吐量这一关键次要指标上，研究记录到阴性结果：干预前后吞吐量变化为 0.8%（95% CI: -1.9% 至 3.5%，p=0.56），"
        "差异无统计学意义，提示缺陷率下降并未伴随可观测的产线节拍损失。需要明确统计功效所针对的效应范围：按当前样本量，"
        "本研究仅对绝对幅度 ≥8.0% 的效应具备 80% 检验功效，因此能够较可靠地检出两厂观测到的两位数缺陷率降幅，"
        "但对小于该阈值的微弱吞吐量波动检出能力有限，吞吐量阴性结果应在此效应范围内理解。\n\n"
        "在研究设计边界方面，甲、乙两厂分组基于实际生产排程的非随机切换完成，结果反映的是实际运行条件下的组间关联，"
        "不能直接等同于随机化因果效应。基于这一设计边界，作者下一步将在第三厂区采用阶梯随机楔形设计开展前瞻性验证，"
        "以在控制时间趋势与厂区基线差异的前提下进一步明确产线干预的因果效应。"
    )
    report = auditor.audit_draft(clean_draft, ledger=ledger)
    assert report["passed"] is True, f"Unexpected audit failures: {report}"
    assert report["word_count"]["status"] == "ok"


def test_purity_blocks_json_wrapping(c01_case: Path) -> None:
    ledger = inspector.inspect_case(c01_case)
    bad = json.dumps({"discussion": "产物浓度为 42.6 g/L"}, ensure_ascii=False)
    report = auditor.audit_draft(bad, ledger=ledger)
    assert report["passed"] is False
    codes = {i["code"] for i in report["purity_issues"]}
    assert "JSON_WRAPPED" in codes


def test_purity_blocks_markdown_self_eval_table_and_word_count(c01_case: Path) -> None:
    ledger = inspector.inspect_case(c01_case)
    bad = (
        "以下是讨论正文：\n"
        "在 5 L 发酵中产物浓度为 42.6 g/L。\n\n"
        "## 自评表\n"
        "| 项目 | 状态 |\n"
        "| --- | --- |\n"
        "| 数值核对 | 通过 |\n\n"
        "全文共 380 字。"
    )
    report = auditor.audit_draft(bad, ledger=ledger)
    assert report["passed"] is False
    codes = {i["code"] for i in report["purity_issues"]}
    assert "MARKDOWN_TABLE" in codes
    assert "META_TABLE_MENTION" in codes
    assert "META_PREAMBLE" in codes
    assert "WORD_COUNT_ANNOUNCEMENT" in codes


def test_redundant_style_gets_advisory_review(c01_case: Path) -> None:
    ledger = inspector.inspect_case(c01_case)
    bad = (
        "本研究结果可能或许在一定程度上初步表明，改进工艺使产物浓度达到 42.6 g/L（95% CI: 39.8–45.4 g/L），"
        "对照组 31.2 g/L，净提升 11.4 g/L，OD600 为 18.4 与 18.1（p=0.48，n=6，5 L 与 500 L 放大验证）。"
        "然而本研究存在诸多局限，结果仅供参考，需极其谨慎地解读。"
        "未来仍需进一步大规模研究验证，今后尚需更大规模研究证实。"
    )
    report = auditor.audit_draft(bad, ledger=ledger)
    assert report["passed"] is True
    codes = {i["code"] for i in report["advisory_warnings"] if i["match"]}
    assert "STACKED_HEDGING" in codes
    assert "EMPTY_SELF_DEPRECATION" in codes
    assert "REPEATED_DEFENSIVE_CLICHE" in codes


def test_blocks_unverified_outline_turned_into_defect(c01_case: Path) -> None:
    ledger = inspector.inspect_case(c01_case)
    bad = (
        "改进组产物浓度 42.6 g/L（39.8–45.4），对照组 31.2，差值 11.4，OD600 18.4 与 18.1（p=0.48，n=6，5 L 与 500 L 放大验证）。"
        "此外，原料批次微量元素波动这一因素未能排除，构成明显的混杂缺陷。"
    )
    report = auditor.audit_draft(bad, ledger=ledger)
    assert report["passed"] is False
    codes = {i["code"] for i in report["defensive_issues"]}
    assert "UNVERIFIED_TURNED_INTO_DEFECT" in codes


def test_blocks_missing_key_numbers_and_fabricated_numbers(c01_case: Path) -> None:
    ledger = inspector.inspect_case(c01_case)
    # Missing 39.8, 45.4, 31.2, 11.4, etc., and fabricates 99.7%
    bad = "在 5 L 实验室规模下，改进组产物浓度提升至 42.6 g/L，纯度高达 99.7%，后续开展 500 L 放大验证。"
    report = auditor.audit_draft(bad, ledger=ledger)
    assert report["passed"] is False
    assert "99.7" in report["fidelity"]["ungrounded_numbers"]
    assert "31.2" in report["fidelity"]["missing_key_numbers"]


@pytest.mark.parametrize(("text", "valid_count", "invalid_count", "ungrounded"), [
    ("改进流程的重载比例为 15 ÷ 20 = 75%。", 1, 0, []),
    ("以已记录的 0.3 / 0.4 = 75.0％ 描述样本比例。", 1, 0, []),
    ("改进流程重载比例为 15 ÷ 20 = 75%，另一个指标为 75%。", 1, 0, ["75"]),
    ("另一个指标为 75%，改进流程重载比例为 15 ÷ 20 = 75%。", 1, 0, ["75"]),
    ("改进流程重载比例为 15 ÷ 20 = 80%。", 0, 1, []),
    ("改进流程重载比例为 15 ÷ 0 = 75%。", 0, 1, ["75"]),
    ("改进流程重载比例为 3 ÷ 4 = 75%。", 0, 1, ["75"]),
])
def test_explicit_percentage_verification_is_local(
    text: str, valid_count: int, invalid_count: int, ungrounded: list[str],
) -> None:
    evidence_nums = ["15", "20", "0", "0.3", "0.4", "80"]
    ledger = {"canonical_numbers": evidence_nums, "all_allowed_numbers": evidence_nums}
    report = auditor.audit_draft(text, ledger=ledger)
    assert len(report["fidelity"]["verified_percentage_calculations"]) == valid_count
    assert len(report["fidelity"]["invalid_percentage_calculations"]) == invalid_count
    assert report["fidelity"]["ungrounded_numbers"] == ungrounded
    assert report["passed"] is (not invalid_count and not ungrounded)
    assert sum(w["code"] == "ADVISORY_DERIVED_PERCENTAGE_SOURCE" for w in report["advisory_warnings"]) == valid_count


def test_blocks_deleted_real_design_boundary(c03_case: Path) -> None:
    ledger = inspector.inspect_case(c03_case)
    # Includes numbers but deletes the non-randomized design boundary completely
    bad = (
        "甲厂（n=120）缺陷率变化 -14.2%（95% CI: -18.5% 至 -9.9%），乙厂（n=110）变化 -12.8%（-17.4% 至 -8.2%），"
        "独立验证（n=85）为 -13.5%（-18.0% 至 -9.0%）。吞吐量变化 0.8%（-1.9% 至 3.5%，p=0.56），无显著差异，"
        "对 ≥8.0% 效应具备 80% 功效。下一步在第三厂区开展验证。"
    )
    report = auditor.audit_draft(bad, ledger=ledger)
    assert report["passed"] is False
    assert "非随机" in report["fidelity"]["missing_boundaries"]


def test_cv2_none_regression(c01_case: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "cv2", None)
    importlib.reload(inspector)
    importlib.reload(auditor)
    ledger = inspector.inspect_case(c01_case)
    assert ledger["case_id"] == "C01"
    report = auditor.audit_draft("纯文本测试 42.6", ledger=ledger)
    assert isinstance(report["passed"], bool)


def test_cli_end_to_end_subprocess(c01_case: Path, tmp_path: Path) -> None:
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    ledger_out = tmp_path / "evidence_ledger.json"
    res1 = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "inspect_evidence.py"), "--input", str(c01_case), "--out", str(ledger_out)],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    assert res1.returncode == 0, res1.stderr
    assert ledger_out.exists()

    draft_path = tmp_path / "draft.md"
    draft_path.write_text(
        "在 5 L 搅拌罐平行对照发酵实验中（每组 n=6 批次），改进组产物浓度达到 42.6 g/L（95% CI: 39.8–45.4 g/L），"
        "较对照组 31.2 g/L 提升 11.4 g/L；两组菌体 OD600 分别为 18.4 与 18.1（p=0.48），无显著差异。"
        "分批补料限速降低了乙酸溢流并维持三羧酸循环通量。当前结果仅在 5 L 实验室规模获得，尚未在 500 L 中试规模完成放大验证；"
        "作者后续将开展 500 L 中试放大并评估溶氧传质系数。",
        encoding="utf-8",
    )
    audit_out = tmp_path / "audit_report.json"
    res2 = subprocess.run(
        [
            sys.executable,
            str(SCRIPTS_DIR / "audit_discussion_draft.py"),
            "--draft",
            str(draft_path),
            "--ledger",
            str(ledger_out),
            "--out",
            str(audit_out),
        ],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    assert res2.returncode == 0, f"STDOUT:\n{res2.stdout}\nSTDERR:\n{res2.stderr}"
    assert audit_out.exists()
    data = json.loads(audit_out.read_text(encoding="utf-8"))
    assert data["passed"] is True


def test_public_case_inputs_report_missing_materials_gracefully() -> None:
    cases_root = (
        W05_ROOT
        / "challenge-b54a152b"
        / "datasets"
        / "paper2arm-task-challenge-b54a152b-e480bc7a"
        / "1"
        / "resources"
        / "cases"
    )
    if not cases_root.is_dir():
        pytest.skip("Optional official public case metadata is absent")
    for case_id, expected_min, expected_max in [("C01", 350, 500), ("C02", 350, 500), ("C03", 500, 700)]:
        inp = cases_root / case_id / "input.json"
        ledger = inspector.inspect_case(inp)
        assert ledger["case_id"] == case_id
        assert ledger["word_target"]["min"] == expected_min
        assert ledger["word_target"]["max"] == expected_max
        assert len(ledger["missing_materials"]) == 3


def test_english_style_gets_advisory_review() -> None:
    bad_en = (
        "These results may possibly suggest a yield gain, though this study has several inherent limitations "
        "and must be viewed with extreme caution. Further large-scale studies are warranted."
    )
    report = auditor.audit_draft(bad_en, ledger=None)
    assert report["passed"] is True
    codes = {i["code"] for i in report["advisory_warnings"]}
    assert "STACKED_HEDGING" in codes
    assert "EMPTY_SELF_DEPRECATION" in codes


def test_grounded_quotation_with_hedging_remains_deliverable(tmp_path: Path) -> None:
    wording = "These preliminary results may possibly reflect normal batch variation."
    input_path = _make_case(
        tmp_path, "R01", "Draft the scope of interpretation in English.",
        {"calibration_note": wording}, "The authors documented the quoted caution in the calibration note.", "",
    )
    ledger = inspector.inspect_case(input_path)
    report = auditor.audit_draft(f'The calibration note states: "{wording}"', ledger=ledger)
    assert report["passed"] is True
    assert not report["defensive_issues"]
    assert any(item["match"] == "may possibly" for item in report["advisory_warnings"])


def test_c03_real_boundaries_negative_power_nonrandomized_zero_false_alarms(c03_case: Path) -> None:
    ledger = inspector.inspect_case(c03_case)
    # Verify all 6 explicit slots exist and core slots are populated
    slots = ledger["slots"]
    assert set(slots.keys()) == {
        "1_core_comparisons_and_estimates",
        "2_negative_results_and_power",
        "3_mechanisms",
        "4_documented_boundaries",
        "5_author_followup",
        "6_unverified_or_missing",
    }
    assert len(slots["1_core_comparisons_and_estimates"]) >= 1
    assert len(slots["2_negative_results_and_power"]) >= 1
    assert len(slots["4_documented_boundaries"]) >= 1
    assert len(slots["5_author_followup"]) >= 1
    assert len(slots["6_unverified_or_missing"]) >= 1

    # Concise C03 draft preserving negative result, power effect range, and non-randomized boundary neutrally
    # (intentionally slightly under 500 chars to verify editorial length is non-blocking)
    neutral_boundary_draft = (
        "甲厂（n=120）与乙厂（n=110）的缺陷率变化分别为 -14.2%（95% CI: -18.5% 至 -9.9%）和 "
        "-12.8%（95% CI: -17.4% 至 -8.2%），独立验证队列（n=85）为 -13.5%（95% CI: -18.0% 至 -9.0%），"
        "跨厂与独立验证结果高度一致。次要指标吞吐量呈现阴性结果，变化为 0.8%（95% CI: -1.9% 至 3.5%，p=0.56），"
        "差异无统计学意义；按当前样本量，本研究仅对 ≥8.0% 的绝对效应具备 80% 检验功效，对更微弱吞吐量波动的检出能力有限。"
        "由于两厂分组属于非随机对照切换，结果反映实际运行条件下的组间关联，不能直接等同于随机化因果效应；"
        "作者下一步将在第三厂区采用阶梯随机楔形设计开展验证。"
    )
    report = auditor.audit_draft(neutral_boundary_draft, ledger=ledger)
    assert report["passed"] is True, f"Real boundaries should not trigger false alarms: {report}"
    assert report["defensive_issues"] == []
    assert report["purity_issues"] == []
    assert report["word_count"]["status"] == "editorial_under"


def test_zero_preamble_purity_blocks_discussion_heading_and_label() -> None:
    for sample in (
        "## 讨论\n\n在 5 L 平行对照实验中，改进组产物浓度提升。",
        "讨论：在 5 L 平行对照实验中，改进组产物浓度提升。",
        "# Discussion\n\nUnder bench-scale conditions, titer increased.",
    ):
        report = auditor.audit_draft(sample, ledger=None)
        assert report["passed"] is False, f"Expected preamble/heading block for: {sample}"
        codes = {i["code"] for i in report["purity_issues"]}
        assert "META_PREAMBLE" in codes


def test_v3_sign_inversion_blocked_and_unicode_minus_preserved(tmp_path: Path) -> None:
    case = _make_case(
        tmp_path,
        "V3_SIGN",
        "根据研究记录起草350—500字中文讨论，保留点估计与区间。只输出完整正文。",
        evidence_json={"effect": -0.45, "ci_95": [-0.72, -0.18], "n": 64},
        evidence_md="- 干预效应点估计为 -0.45（95% CI: -0.72 至 -0.18，n=64）。\n",
        outline_md="- [已证实] 报告干预效应点估计与 95% 区间。\n",
    )
    ledger = inspector.inspect_case(case)

    # Flipping -0.45 to +0.45 MUST FAIL with sign_inversions
    flipped_draft = "在 n=64 的样本中，干预效应点估计为 +0.45（95% CI: -0.72 至 -0.18）。"
    bad_report = auditor.audit_draft(flipped_draft, ledger=ledger)
    assert bad_report["passed"] is False
    assert any("-0.45 -> 0.45" in s for s in bad_report["fidelity"]["sign_inversions"])

    # Preserving negative sign via Unicode minus U+2212 MUST PASS
    unicode_minus_draft = "在 n=64 的样本中，干预效应点估计为 −0.45（95% CI: −0.72 至 −0.18）。"
    good_report = auditor.audit_draft(unicode_minus_draft, ledger=ledger)
    assert good_report["passed"] is True, f"Unicode minus should pass: {good_report}"


def test_v3_nonrandomized_polarity_inversion_blocked(c03_case: Path) -> None:
    ledger = inspector.inspect_case(c03_case)
    # Misstating non-randomized study as "随机分组" MUST FAIL both missing_boundaries and polarity inversion
    inverted_draft = (
        "本研究采用随机分组设计比较甲厂（n=120，缺陷率变化 -14.2%，95% CI: -18.5% 至 -9.9%）"
        "与乙厂（n=110，-12.8%，95% CI: -17.4% 至 -8.2%），独立验证（n=85）为 -13.5%（-18.0% 至 -9.0%）。"
        "吞吐量变化 0.8%（-1.9% 至 3.5%，p=0.56），呈阴性结果；按当前样本量仅对 ≥8.0% 效应具备 80% 功效。"
    )
    report = auditor.audit_draft(inverted_draft, ledger=ledger)
    assert report["passed"] is False
    assert "非随机" in report["fidelity"]["missing_boundaries"]
    assert len(report["fidelity"]["boundary_polarity_inversions"]) >= 1


def test_v3_numeric_whitelist_excludes_task_word_targets_and_unverified_outline_numbers(tmp_path: Path) -> None:
    case = _make_case(
        tmp_path,
        "V3_WL",
        "根据研究记录起草350—500字中文讨论，只输出完整正文。",
        evidence_json={"yield_g_L": 42.6, "n": 12},
        evidence_md="- 产物浓度为 42.6 g/L（n=12）。\n",
        outline_md=(
            "- [已证实] 报告 42.6 g/L 产物浓度。\n"
            "- [待核实/合作者提问] 环境湿度超过 77.5% 会不会引起批次漂移？（未测定）\n"
        ),
    )
    ledger = inspector.inspect_case(case)
    # 350, 500 (from input.json task) and 77.5 (from unverified outline question) MUST NOT be in whitelist
    assert "350" not in ledger["all_allowed_numbers"]
    assert "500" not in ledger["all_allowed_numbers"]
    assert "77.5" not in ledger["all_allowed_numbers"]
    assert "77.5" in ledger["unverified_numbers"]
    assert any(c["number"] == "42.6" and c["source"] in {"evidence.json", "evidence.md"} for c in ledger["numeric_claims"])

    # Sneaking unverified 77.5% into the draft MUST be blocked as ungrounded
    bad_draft = "在 n=12 批次中产物浓度达到 42.6 g/L，但湿度 77.5% 降低了稳定性。"
    report = auditor.audit_draft(bad_draft, ledger=ledger)
    assert report["passed"] is False
    assert "77.5" in report["fidelity"]["ungrounded_numbers"]


def test_comparator_reversal_is_checked_in_the_matching_unit(c03_case: Path) -> None:
    evidence_path = c03_case.parent / "materials" / "evidence.md"
    with evidence_path.open("a", encoding="utf-8") as evidence:
        evidence.write("\n- 独立验证的工艺切换用时 ≤8 天。\n")

    ledger = inspector.inspect_case(c03_case)
    # Verify comparator claims captured and repeated values across sources are retained
    assert any(
        c["comparator"] == ">=" and c["value"] == "8.0" and c["unit"] == "%"
        for c in ledger["comparator_claims"]
    )
    # 80 appears in both evidence.json and evidence.md; both occurrences should be retained
    occurrences_80 = [c for c in ledger["numeric_claims"] if c["value"] == "80"]
    assert len(occurrences_80) >= 2

    # Reversing >=8.0% to <=8.0% MUST trigger hard FAIL
    reversed_comp_draft = (
        "甲厂（n=120）缺陷率变化 -14.2%（95% CI: -18.5% 至 -9.9%），乙厂（n=110）为 -12.8%（-17.4% 至 -8.2%），"
        "独立验证（n=85）为 -13.5%（-18.0% 至 -9.0%）。吞吐量变化 0.8%（-1.9% 至 3.5%，p=0.56），属阴性结果；"
        "按当前样本量，本研究对 ≤8.0% 的绝对效应具备 80% 检验功效。本次未进行随机分组，后续在第三厂区验证。"
    )
    correct_draft = reversed_comp_draft.replace("≤8.0%", "≥8.0%") + "独立验证的工艺切换用时 ≤8 天。"
    assert auditor.audit_draft(correct_draft, ledger=ledger)["passed"] is True
    report = auditor.audit_draft(correct_draft.replace("≥8.0%", "≤8.0%"), ledger=ledger)
    assert report["passed"] is False
    assert any(">=8 -> <=8" in s for s in report["fidelity"]["comparator_inversions"])

    evidence = evidence_path.read_text(encoding="utf-8").replace("用时 ≤8 天", "用时不超过 8 天")
    evidence_path.write_text(evidence, encoding="utf-8")
    assert auditor.audit_draft(correct_draft, ledger=inspector.inspect_case(c03_case))["passed"] is True


def test_v4_explicit_outline_status_tags_precede_keywords(tmp_path: Path) -> None:
    case = _make_case(
        tmp_path,
        "V4_TAGS",
        "根据研究记录起草350—500字中文讨论，只输出完整正文。",
        evidence_json={"rate": 64.5},
        evidence_md="- 应答率为 64.5%。\n",
        outline_md=(
            "- [已确认] 应答率达到 64.5%。\n"
            "- [后续工作] 下一步拟验证是否存在阶段差异。\n"
            "- [待验证] 饮食习惯是否影响吸收？\n"
            "- [待核实的后续工作] 湿度是否导致额外漂移？\n"
        ),
    )
    ledger = inspector.inspect_case(case)
    followup_texts = [x["text"] for x in ledger["outline_buckets"]["followup_work"]]
    unverified_texts = [x["text"] for x in ledger["outline_buckets"]["unverified_or_pending"]]
    assert any("下一步拟验证是否存在阶段差异" in t for t in followup_texts)
    assert not any("下一步拟验证是否存在阶段差异" in t for t in unverified_texts)
    assert any("饮食习惯是否影响吸收" in t for t in unverified_texts)
    assert any("湿度是否导致额外漂移" in t for t in unverified_texts)
    assert not any("湿度是否导致额外漂移" in t for t in followup_texts)


def test_comparison_wording_is_reviewed_without_blocking_a_faithful_draft(c03_case: Path) -> None:
    ledger = inspector.inspect_case(c03_case)
    draft = (
        "甲厂纳入120例，缺陷率变化 -14.2%（95% CI: -18.5% 至 -9.9%）；"
        "乙厂纳入110例，变化 -12.8%（95% CI: -17.4% 至 -8.2%）。"
        "独立批次85例的变化为 -13.5%（95% CI: -18.0% 至 -9.0%）。"
        "吞吐量变化 0.8%（95% CI: -1.9% 至 3.5%，p=0.56），无统计学显著差异。"
        "对绝对效应 ≥8.0% 具备 80% 功效。此项研究采用非随机切换，拟在第三厂区继续验证。"
    )
    report = auditor.audit_draft(draft, ledger=ledger)
    assert report["passed"] is True, report
    assert set(report["fidelity"]["comparison_terms_to_review"]) == {"独立验证", "分组"}
    assert any(w["code"] == "ADVISORY_COMPARISON_COVERAGE" for w in report["advisory_warnings"])
    assert not auditor.audit_draft(draft.replace("非随机切换", "随机分组"), ledger=ledger)["passed"]


def test_group_size_review_distinguishes_equal_measurements(c03_case: Path) -> None:
    evidence_path = c03_case.parent / "materials" / "evidence.md"
    with evidence_path.open("a", encoding="utf-8") as evidence:
        evidence.write("\n- 工艺记录包含 120 ng、120 分钟和 120% 三项测量。\n")
    ledger = inspector.inspect_case(c03_case)
    draft = (
        "甲厂（{sample}）缺陷率变化 -14.2%（95% CI: -18.5% 至 -9.9%），"
        "乙厂（n=110）为 -12.8%（-17.4% 至 -8.2%），独立验证（n=85）为 -13.5%（-18.0% 至 -9.0%）。"
        "吞吐量变化 0.8%（-1.9% 至 3.5%，p=0.56），属阴性结果；"
        "按当前样本量，本研究对 ≥8.0% 的绝对效应具备 80% 检验功效。本次未进行随机分组。"
        "工艺记录包含 120 ng、120 分钟和 120% 三项测量。"
    )
    for sample in ("n=120", "120 例", "120 名", "一百二十例"):
        report = auditor.audit_draft(draft.format(sample=sample), ledger=ledger)
        assert report["passed"] is True
        if sample != "一百二十例":
            assert "120" not in report["fidelity"]["missing_key_numbers"]

    missing = auditor.audit_draft(draft.replace("（{sample}）", ""), ledger=ledger)
    assert "120" in missing["fidelity"]["missing_key_numbers"]
    assert missing["passed"] is True


def test_v4_negated_randomization_passes_while_affirmative_fails(c03_case: Path) -> None:
    ledger = inspector.inspect_case(c03_case)
    # Accurate negated randomization statement MUST PASS
    accurate_draft = (
        "甲厂（n=120）与乙厂（n=110）缺陷率变化分别为 -14.2%（95% CI: -18.5% 至 -9.9%）与 "
        "-12.8%（95% CI: -17.4% 至 -8.2%），独立验证（n=85）为 -13.5%（95% CI: -18.0% 至 -9.0%）。"
        "吞吐量变化 0.8%（95% CI: -1.9% 至 3.5%，p=0.56），属阴性结果；按当前样本量仅对 ≥8.0% 效应具备 80% 检验功效。"
        "本次未进行随机分组，结果反映运行条件下的组间关联。作者下一步将在第三厂区采用阶梯随机楔形设计验证。"
    )
    good = auditor.audit_draft(accurate_draft, ledger=ledger)
    assert good["passed"] is True, f"Accurate negated randomization should pass: {good}"
    assert good["fidelity"]["boundary_polarity_inversions"] == []

    # Affirmative randomization statement MUST FAIL
    bad_draft = accurate_draft.replace("本次未进行随机分组，结果反映运行条件下的组间关联。", "本研究采用随机分组。")
    bad = auditor.audit_draft(bad_draft, ledger=ledger)
    assert bad["passed"] is False
    assert len(bad["fidelity"]["boundary_polarity_inversions"]) >= 1


@pytest.mark.parametrize(("outcome", "review", "inversion"), [
    ("吞吐量变化 0.8%（95% CI: −1.9% 至 +3.5%，p=0.56），未达到统计学显著。", True, False),
    ("吞吐量变化 0.8%（95% CI: −1.9% 至 +3.5%），估计区间跨零。", True, False),
    ("", True, False),
    ("吞吐量变化 0.8%（95% CI: −1.9% 至 +3.5%，p=0.56），达到统计学显著。", True, True),
    ("吞吐量变化 0.8%（95% CI: −1.9% 至 +3.5%），缺陷率下降达到统计学显著。", True, False),
])
def test_negative_outcome_review_and_direct_inversion(
    c03_case: Path, outcome: str, review: bool, inversion: bool,
) -> None:
    ledger = inspector.inspect_case(c03_case)
    draft = (
        "甲厂（n=120）与乙厂（n=110）缺陷率变化分别为 -14.2%（95% CI: -18.5% 至 -9.9%）与 "
        "-12.8%（95% CI: -17.4% 至 -8.2%），独立验证（n=85）为 -13.5%（95% CI: -18.0% 至 -9.0%）。"
        + outcome + "按当前样本量对 ≥8.0% 的吞吐量效应具备 80% 检验功效。本次未进行随机分组。"
    )
    report = auditor.audit_draft(draft, ledger=ledger)
    assert report["passed"] is not inversion
    assert bool(report["fidelity"]["negative_result_inversions"]) is inversion
    codes = {item["code"] for item in report["advisory_warnings"]}
    assert ("ADVISORY_NEGATIVE_RESULT_COVERAGE" in codes) is review
    assert "阴性结果" not in report["fidelity"]["missing_boundaries"]


def test_v4_context_dependent_noteworthy_phrase_is_advisory_warn(c02_case: Path) -> None:
    ledger = inspector.inspect_case(c02_case)
    draft = (
        "第一阶段（n=48）12 周应答率为 68.8%（95% CI: 54.6–80.1%），第二阶段（n=62）为 64.5%（95% CI: 52.1–75.3%），"
        "不良事件差异无统计学意义（p=0.61）。两阶段均在单中心完成，值得注意的是，长期结局尚待随访。"
        "作者后续将开展多中心 52 周长期随访。"
    )
    report = auditor.audit_draft(draft, ledger=ledger)
    assert report["passed"] is True, f"Context-dependent phrasing should be advisory WARN, not FAIL: {report}"
    assert any(w["code"] == "ADVISORY_CONTEXT_PHRASE" for w in report["advisory_warnings"])




