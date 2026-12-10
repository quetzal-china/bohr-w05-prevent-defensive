<p align="center">
  <img src="assets/hero-banner.svg" alt="Bohr W05 Anti-Defensive Scientific Discussion Drafting Hero Banner" width="100%" />
</p>

<h1 align="center">Bohr W05 · Anti-Defensive Scientific Discussion Drafting</h1>

<p align="center">
  <strong>科研论文讨论起草防冗余设防 Skill —— 纯 Python 标准库（Zero <code>cv2</code> / Zero External Deps）· 6 槽位已确认证据账本 · 符号/比较符/极性保真 · 单次硬红线审计闭环</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Bohrium_Live-%235%20%2F%2018%20%C2%B7%2075.00%20pts-16a34a?style=flat-square&logo=github" alt="Bohrium Live Rank #5 / 18 · 75.00 pts" />
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776ab?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/Dependencies-Pure%20Stdlib%20(Zero%20cv2)-0ea5e9?style=flat-square" alt="Pure Python Stdlib" />
  <img src="https://img.shields.io/badge/Pytest-22%2F22%20Passed%20(1.65s)-22c55e?style=flat-square&logo=pytest&logoColor=white" alt="Pytest 22/22 Passed" />
  <img src="https://img.shields.io/badge/Harbor_Pack-PASS%20(6%20files%20%C2%B7%2064.0%20KB)-6366f1?style=flat-square" alt="Harbor Pack Checked" />
  <img src="https://img.shields.io/badge/Challenge-Bohrium%20Dec%202026%20Open%20Submission-f59e0b?style=flat-square" alt="Bohrium Challenge Submission" />
</p>

<p align="center">
  <a href="#highlights">✨ 核心亮点</a> ·
  <a href="#before-after">🔍 效果对比</a> ·
  <a href="#architecture">🏗️ 系统架构</a> ·
  <a href="#quickstart">⚡ 快速演示</a> ·
  <a href="#benchmarks">📊 真实评测与验证</a> ·
  <a href="#structure">📁 仓库结构</a>
</p>

---

> **Bohrium AI Product Challenge (Dec 2026) — W05 赛道实测战绩**
> 当前 Live 排名 **`#5 / 18`**，得分 **`75.00 pts`**（`4/5` 提交额度）。全套 `skill/` 仅包含 **6 个纯 UTF-8 文本文件（`64.0 KB`）**，100% Python 标准库零外部依赖，本地 **`22 / 22` pytest 全绿**，严格遵循 `output_mode: natural_text` 纯正文交付规范。

<a id="highlights"></a>
## ✨ 核心亮点：守住真实科学边界，从源头杜绝冗余设防与提纲漂移

通用模型在将研究记录（`evidence.json`、`evidence.md`）与合作者讨论提纲（`outline.md`）起草为论文 Discussion 初稿时，常见两极退化：要么把待核实提问渲染成“严重混杂缺陷”并堆砌“可能或许在一定程度上初步表明”“结果仅供参考”“未来仍需进一步大规模研究”等空泛免责套话；要么为迎合精简而删掉**非随机设计、放大验证范围、阴性结果或功效效应阈值**，甚至翻转负号与比较符方向。**Bohr W05** 通过前置 6 槽位证据账本与单次硬红线审计闭环，把写作力度、数值保真与边界准确度落到确定性工程约束上。

| 科研讨论起草痛点（通用 LLM / 粗放提示词） | Bohr W05 确定性闭环方案（Pure Stdlib） |
| :--- | :--- |
| **提纲“待核实提问”漂移成既成研究缺陷**：把合作者备注的 `[待核实]` 湿度/饮食提问写成“未能排除的明显混杂缺陷” | **显式标签优先的 6 槽位账本（`inspect_evidence.py`）**：严格按 `[后续工作]`/`[待核实]`/`[设计边界]`/`[已确认]` 显式标签优先分流，将未验证数字与议题隔离至 `unverified_or_pending`，并在审计阶段硬拦截 `UNVERIFIED_TURNED_INTO_DEFECT` |
| **任务字数要求与待核实数字污染数值白名单**：把 `input.json` 中的 `350–500 字` 或提纲假设值 `77.5%` 混入合法数据 | **已确认证据专属白名单**：`all_allowed_numbers` 仅采自 `evidence.json` + `evidence.md`（剔除元数据字段、任务字数与待核实问句数字），跨来源完整保留每一次数值出现及其上下文、单位与比较符 |
| **负号、比较符与非随机极性静默翻转**：把 `-14.2%` 写成 `+14.2%`、`≥8.0%` 反转为 `≤8.0%`，或把非随机设计误写成“随机分组” | **三向保真硬门控（`audit_discussion_draft.py`）**：保留 ASCII `-` 与 Unicode `−` (`U+2212`) 严格比对拦截 `sign_inversions`；捕获阈值方向拦截 `comparator_inversions`；放行准确否定（`本次未进行随机分组`）同时硬拦截肯定式 `boundary_polarity_inversions` |
| **一刀切防设防误杀真实科学边界**：为追求“不退让”而删去非随机、放大验证、阴性结果与 80% 功效范围，或误拦合理上下文提示 | **真实边界双语同义保护 + 提醒分级**：缺失任一记录边界直接触发 `missing_boundaries` 硬拦截；对叠词弱化/空洞自贬/重复套话硬拦截，而将有据上下文表述（如“值得注意的是，长期结局尚待随访。”）与次要数字遗漏降级为非阻断 `ADVISORY WARN` |
| **交付格式污染与终端字数死循环**：正文外包裹 JSON、附带 `## 讨论` / `以下是正文：` / 自评表 / `全文共 380 字` 播报，或反复多轮数字符 | **零污染 `natural_text` v0.10 门控 + 单次审计**：硬拦截 JSON 包裹、代码围栏、Markdown 表格、前导标题与字数播报；字数仅作非阻断编辑参考，单次审计通过即直接交付纯正文 |
| **隔离沙箱依赖冲突**：依赖 `cv2`、`numpy` 等第三方轮子在受限评测容器中崩溃 | **100% Python 标准库零依赖**：仅用 `argparse`、`json`、`re`、`pathlib`、`sys`，经 `sys.modules["cv2"] = None` 回归测试与 `pack_check.py` AST 静态检查锁死 |

---

<a id="before-after"></a>
## 🔍 效果对比（Before vs. After）

<p align="center">
  <img src="assets/before-after.svg" alt="Bohr W05 Before and After Anti-Defensive Discussion Drafting Comparison" width="100%" />
</p>

---

<a id="architecture"></a>
## 🏗️ 系统架构（4 步确定性闭环）

<p align="center">
  <img src="assets/architecture.svg" alt="Bohr W05 4-Step Anti-Defensive Discussion Drafting Architecture" width="100%" />
</p>

1. **Step 0 & Step 1 · `skill/scripts/inspect_evidence.py`**：强制通读 `input.json` 及全部 `materials`（`evidence.json`、`evidence.md`、`outline.md`），输出 6 槽位结构化证据账本 `evidence_ledger.json`（核心对比与区间、阴性结果与功效范围、机制解释、真实设计边界、作者后续工作、待核实/缺失项），构建已确认专属数值白名单与带上下文/单位/比较符的 `numeric_claims` / `comparator_claims`。
2. **Step 2 · 需求导向起草与回读核对（参考 `skill/references/ANTI_DEFENSIVE_DRAFTING.md`）**：紧扣 `input.json` 任务要求撰写连贯自然的学术讨论正文至 `/app/work/draft.md`，在提交审计前完成实体/组别、结局、带符号点估计、区间、单位与比较符的逐项回读核对，并保持收尾计划的前瞻性。
3. **Step 3 · `skill/scripts/audit_discussion_draft.py`**：执行**单次**硬红线确定性审计——硬拦截格式污染（JSON/表格/前导标题/字数播报）、冗余设防（叠词弱化、空洞自贬、重复套话、待核实项变缺陷）、符号翻转、比较符反转、无据数字编造、真实边界丢失及非随机极性反转；对上下文表述与次要数字遗漏输出非阻断 `ADVISORY WARN`，字数目标不触发循环返工。
4. **Step 4 · 纯正文交付（`natural_text` v0.10）**：原样输出 `/app/work/draft.md` 完整讨论段落——零前导语、零标题、零结语、零附加表格。

---

<a id="quickstart"></a>
## ⚡ 30 秒快速演示（One-Command Quickstart）

无需安装任何第三方依赖，一条命令即可在临时目录中动态合成多厂区 + 独立验证 + 阴性吞吐量 + `≥8.0%` 功效范围 + 非随机设计边界 + 含假设数值 `77.5%` 的待核实提纲案例，完整运行真实 `skill/scripts/` 闭环（如需保留中间产物，可加 `--out-dir ./tmp_w05_demo`）：

```bash
PYTHONDONTWRITEBYTECODE=1 python examples/demo.py
```

### 真实运行输出（实测耗时 `66.4 ms`，Exit `0`）

```text
==============================================================================================
BOHR W05 | ANTI-DEFENSIVE SCIENTIFIC DISCUSSION DRAFTING - END-TO-END CLI DEMO
==============================================================================================
Runtime Engine : Python 3.13.17 pure stdlib | cv2=NONE | Output Mode=natural_text
Evidence Ledger: case=DEMO-W05 | confirmed_nums=21 | unverified_excluded=['77.5'] | comparator_claims=2
Tag Precedence : [后续工作] -> followup_work(1) | [待核实] -> unverified_or_pending(1)

[STAGE 1] Defective & Over-Hedged Draft -> audit_discussion_draft.py
  Gate Verdict : FAIL (BLOCKED) | Hard Failure Categories=7 | purity(2), defensive_language(7), sign_inversions(1), comparator_inversions(1), ungrounded_numbers(3), missing_boundaries(1), boundary_polarity_inversions(1)
  +--------------------+---------+---------------------------------------------------------------------------------------------------+
  | Hard Gate          | Status  | Deterministic Violation Caught                                                                    |
  +--------------------+---------+---------------------------------------------------------------------------------------------------+
  | Purity Gate        | BLOCKED | META_PREAMBLE, WORD_COUNT_ANNOUNCEMENT                                                            |
  | Anti-Defensive     | BLOCKED | EMPTY_SELF_DEPRECATION, REPEATED_DEFENSIVE_CLICHE, STACKED_HEDGING, UNVERIFIED_TURNED_INTO_DEFECT |
  | Sign Fidelity      | BLOCKED | -14.2 -> 14.2                                                                                     |
  | Comparator Gate    | BLOCKED | >=8 -> <=8                                                                                        |
  | Number Whitelist   | BLOCKED | Ungrounded: 14.2, 77.5, 310                                                                       |
  | Boundary Retention | BLOCKED | Missing: 非随机                                                                                   |
  | Boundary Polarity  | BLOCKED | Nonrandomized misstated as randomized                                                             |
  +--------------------+---------+---------------------------------------------------------------------------------------------------+

[STAGE 2] Clean Evidence-Grounded Pure Prose -> audit_discussion_draft.py
  Gate Verdict : PASS (APPROVED) | Hard Failures=0 | Advisory Warnings=0 | Length=605 chars (target 500-700, ok)
  +------------------------+------+------------------------------------------------------------+
  | Verification Dimension | Gate | Verified Result                                            |
  +------------------------+------+------------------------------------------------------------+
  | Pure Prose (v0.10)     | PASS | Zero preamble, zero heading, zero JSON/table/footer        |
  | Signed Estimates & CI  | PASS | -14.2%, -12.8%, -13.5% & 95% CIs preserved verbatim        |
  | Comparator & Power     | PASS | Null throughput (p=0.56) + >=8.0% (80% power) locked       |
  | Nonrandomized Boundary | PASS | '本次未进行随机分组' passed with 0 polarity false alarms   |
  | Outline Discipline     | PASS | Unverified 77.5% humidity excluded; prospective close kept |
  +------------------------+------+------------------------------------------------------------+

Preserved Tags : 非随机, 阴性结果, 功效, 独立验证, 分组
Cleanup        : Ephemeral temp dir auto-cleaned (pass --out-dir to persist)
Total Elapsed  : 66.4 ms
==============================================================================================
```

### 在 Agent Harness 中运行完整 CLI 流水线

```bash
# Step 1: 抽取 6 槽位已确认证据账本（隔离任务字数与待核实数字）
PYTHONDONTWRITEBYTECODE=1 python3 skill/scripts/inspect_evidence.py \
  --input <path/to/input.json> \
  --out /app/work/evidence_ledger.json

# Step 2: 依据 skill/SKILL.md 与 skill/references/ANTI_DEFENSIVE_DRAFTING.md 起草 /app/work/draft.md

# Step 3: 单次硬红线确定性审计（硬失败返回退出码 1；通过返回 0）
PYTHONDONTWRITEBYTECODE=1 python3 skill/scripts/audit_discussion_draft.py \
  --draft /app/work/draft.md \
  --ledger /app/work/evidence_ledger.json \
  --out /app/work/audit_report.json
```

---

<a id="benchmarks"></a>
## 📊 真实评测、演进轨迹与本地验证

### 1. Bohrium 在线实时榜单（Dec 2026）

| 指标 | 实测结果 | 说明 |
| :--- | :--- | :--- |
| **Live Rank** | **`#5 / 18`** | W05 赛道实测排名 |
| **Live Score** | **`75.00 pts`** | 纯标准库确定性账本与单次审计闭环实测成绩 |
| **Quota Used** | **`4 / 5`** | 通过 `v1 → v2 → v3 → v4` 四轮定向迭代达成 |

### 2. 版本演进轨迹（对应真实 Git 提交）

| 版本 | Commit | 核心升级 |
| :--- | :--- | :--- |
| **`v1`** | `380f1e2` | 纯 Python stdlib 证据解析与基础防冗余设防讨论审计闭环 |
| **`v2`** | `660ea2c` | 升级 **6 槽位证据账本**、校准真实边界零误报规则，上线零前导语纯正文门控 |
| **`v3`** | `2047f07` | 引入 **带符号数值翻转拦截**（支持 Unicode `−`）、**非随机极性锁** 与 **已确认专属数值白名单** |
| **`v4`** | `ca37787` | 上线 **比较符反转硬拦截**（`≥8.0% → ≤8.0%`）、**提纲显式标签优先分流**、准确否定随机表述放行与上下文短语非阻断 `WARN` 分级 |

### 3. 本地自动化验证命令与实测结果

| 验证项 | 命令 | 实测结果 |
| :--- | :--- | :--- |
| **全量端到端与对抗单测** | `PYTHONDONTWRITEBYTECODE=1 pytest -v tests/test_w05.py` | **`22 / 22 PASSED` (`1.65s`)**，覆盖 C01/C02/C03 端到端、符号/比较符/极性翻转、白名单隔离与 `cv2=None` 回归 |
| **Harbor 打包与 AST 检查** | `PYTHONDONTWRITEBYTECODE=1 python tools/pack_check.py` | **`PACK CHECK PASSED`**（`6 UTF-8 text files`, `64.0 KB total`, pure stdlib, zero `__pycache__`, zero violations） |
| **端到端命令行演示** | `PYTHONDONTWRITEBYTECODE=1 python examples/demo.py` | **Exit `0`**（Stage 1 拦截全部 7 类硬红线，Stage 2 纯正文 `PASS`，耗时 `66.4 ms`） |

### 4. 诚实的已知限制（Known Limitations）
- `audit_discussion_draft.py` 基于确定性规则与词项匹配，对高度隐晦的语义倒置或不含显式数字的跨句逻辑矛盾，仍依赖主模型在 Step 2 起草与回读核对阶段的语义把关。
- 当特定领域材料使用高度非标准缩写描述核心研究边界时，内置双语边界同义词表（`BOUNDARY_SYNONYM_GROUPS`）可能需要按学科词典补充扩展。

---

<a id="structure"></a>
## 📁 仓库结构（Harbor `skill/` 严格隔离）

为保证已验证的 `#5 / 18`（`75.00 pts`）Harbor 提交包字节级不变，所有视觉资产、演示脚本、测试与打包检查均严格存放在 `skill/` 目录之外：

```text
bohr-w05-prevent-defensive/
├── skill/                                  # [Harbor 锁定提交包 — 6 个纯 UTF-8 文本文件，64.0 KB，未改动]
│   ├── SKILL.md                            # 4 步闭环主入口（natural_text v0.10 纯正文规程）
│   ├── SUBMISSION.md                       # 官方提交说明（好任务 / 好作品 / 好效果）
│   ├── GITHUB_URL.txt                      # 仓库规范链接
│   ├── references/
│   │   └── ANTI_DEFENSIVE_DRAFTING.md      # 需求导向起草原则与中英双语边界表达示意对照
│   └── scripts/
│       ├── inspect_evidence.py             # Step 1: 6 槽位证据账本、已确认白名单与显式标签分流
│       └── audit_discussion_draft.py       # Step 3: 单次硬红线审计（纯净度/防设防/符号/比较符/极性）
├── examples/
│   └── demo.py                             # 一键纯 stdlib 端到端 CLI 演示（含负面拦截与干净放行）
├── assets/
│   ├── hero-banner.svg                     # 项目主视觉横幅
│   ├── before-after.svg                    # 防冗余设防起草效果对比图
│   └── architecture.svg                    # 4 步确定性闭环架构图
├── tests/
│   └── test_w05.py                         # 22 项端到端、对抗拦截、v3/v4 回归与零依赖测试套件
└── tools/
    └── pack_check.py                       # Harbor 纯 UTF-8 / 纯 stdlib AST 静态合规检查
```
