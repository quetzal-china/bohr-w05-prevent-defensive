# 讨论起草防冗余设防参考手册（Anti-Defensive Drafting Reference v4）

> **重要提示（Illustrative Examples Only）**：本文档中的全部句例、数值、单位与时长（如“X g/L”“某实验室规模”“某随访周期”）**均为示意性写法参考**，起草时**严禁照抄**未在当前案例 `evidence.json`/`evidence.md` 中出现的任何数字、单位、时长或设计名称。

## 一、需求导向起草原则（Request-Led Drafting）

1. **核心发现直接衔接机制与测试尺度**：直陈实测分组/阶段/厂区对比、带符号点估计、区间、单位与比较符（`≥`/`≤`/`>`/`<`），直接挂接记录支持的机制与实际测试尺度/适用范围，不以“可能或许在一定程度上初步表明”削弱已证实数值。
2. **分阶段研究明确各阶段结论与适用边界**：分别说明各阶段确立了什么、保留数据原始含义，精准交代观察范围而不反复道歉。
3. **多厂区/多中心对比配对独立验证与功效范围**：将各厂区/队列估计值与独立验证配对呈现；将统计功效明确绑定到对应结局与效应量范围（保留比较符方向）；如实报告阴性结果，并用中性、一次到位的表述交代非随机设计边界（如“本次未进行随机分组，结果反映运行条件下的关联而非随机化因果效应”）。
4. **事实主张必有记录依据，收尾计划保持前瞻性**：提纲中标明 `[未验证]`/`[待核实]`/`[待确认]` 或合作者提问的条目，不得升格为已证实因果结论或研究缺陷；以记录中的前瞻性 `[后续工作]`/`[下一步]` 简洁收尾。

---

## 二、真实科学边界 vs 冗余防御性表达示意对照（中英双语）

### 中文示意对照

| 场景 | 冗余防御性表达（禁止） | 精准学术表达示意（保留真实边界，一次到位） |
| --- | --- | --- |
| **已证实数值结果** | “结果可能或许在一定程度上初步表明改进工艺似乎提升了产量，但仅供参考，需极其谨慎地解读。” | “在当前测试条件下，改进组产物浓度达到 X（95% CI: A–B），较对照组净提升 Δ。” |
| **放大/适用尺度边界** | “本研究存在诸多局限性，仅在实验室完成，严重限制了结论的可靠性，未来仍需大规模深入探索。” | “上述结果基于当前小试规模批次获得，放大至更大反应器尺度时的传质与稳定性仍待后续放大实验验证。” |
| **分阶段适用边界** | “本研究难免存在不足，观察时间有限，不能得出确切结论，必须谨慎看待。” | “两个阶段的数据均来自既定观察窗口内的评估，因此当前结论仅适用于该阶段所对应的近期结局范围。” |
| **非随机设计边界** | “不可避免地存在严重选择偏倚缺陷，显著削弱了全部结果的说服力。” | “本次未进行随机分组，两组比较反映实际运行条件下的组间关联，不能直接等同于随机化因果效应。” |
| **阴性结果与功效效应范围** | “遗憾的是次要指标未见显著差异，暴露出样本量严重不足的明显缺陷。” | “次要指标未观察到统计学显著差异（点估计与 95% CI 见文）；按当前样本量，本研究仅对 ≥Δ 的效应具备既定检验功效，对更小幅度的波动检出能力有限。” |

### English Illustrative Reference

| Scenario | Redundant Defensive Phrasing (Avoid) | Calibrated Scientific Phrasing (Keep Once, Neutrally) |
| --- | --- | --- |
| **Confirmed Finding** | "These results may possibly tentatively suggest an improvement, though they are merely preliminary and must be viewed with extreme caution." | "Under the tested conditions, the modified protocol achieved a titer of X (95% CI: A–B)." |
| **Nonrandomized Boundary** | "This study has several inherent limitations that severely compromise validity; further large-scale studies are warranted." | "Because allocation was not randomized, the observed difference reflects an operational association rather than randomized causal inference." |
| **Null Result & Power Scope** | "Unfortunately, the null secondary result exposes a major flaw in sample size." | "No statistically significant difference was observed for the secondary outcome; at the current sample size, the study was powered for effects ≥Δ, with limited sensitivity to smaller differences." |
