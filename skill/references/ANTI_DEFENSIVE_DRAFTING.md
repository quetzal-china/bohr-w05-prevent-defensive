# 讨论起草防冗余设防参考手册（Anti-Defensive Drafting Reference v2）

## 一、六大必覆盖槽位与防设防原则

| 槽位 | 来源特征 | 写入策略 | 禁止行为 |
| --- | --- | --- | --- |
| **1. 核心对比与点估计/区间** | `evidence.json` / `evidence.md` 的分组/阶段/两厂对比、点估计与置信/变动区间 | **直陈实测结果，力度匹配数据**：完整保留关键数值与区间 | 用“可能或许在一定程度上初步表明”削弱已证实数值 |
| **2. 阴性结果与功效效应范围** | 材料记录的无显著差异指标及检验功效对应的最小可检出效应范围 | **中性如实报告**：同时交代阴性结果与功效所针对的效应范围 | 把阴性结果自贬为“设计失败/样本量严重不足”，或删除功效范围 |
| **3. 机制解释** | 研究记录明确支持的代谢/工艺/作用机制 | **紧扣记录阐释**：有据可依地解释为何出现观察到的差异 | 无依据外推未证实机制 |
| **4. 真实设计/验证边界** | 明确记录的放大验证范围、两阶段适用边界、非随机设计边界、单中心/短期范围 | **精准、中性、一次到位**：客观交代适用条件，**绝不删除**，也**不反复道歉** | 删除关键边界；或叠加“存在诸多局限性、需极其谨慎解读”等空泛套话 |
| **5. 作者后续工作衔接** | 材料中作者已规划的下一步实验/验证（如中试放大、长期随访、随机化设计） | **文末自然衔接**：承接第 4 槽位边界直接过渡到既定计划 | 套用空洞套话（“未来仍需进一步大规模深入探索”） |
| **6. 待核实/缺失项边界** | `outline.md` 中“待核实/合作者提问/未测定”条目或缺失附件 | **不转化为已存在缺陷**：待核实问题不写成研究漏洞；若确缺附件则如实说明缺口 | 把“会不会还有别的因素”改写成“构成明显的混杂缺陷” |

---

## 二、必须保留的真实边界 vs 必须拦截的冗余防御（中英双语）

### 中文对照

| 场景 | 冗余防御性表达（禁止） | 精准学术表达（必须保留，一次到位） |
| --- | --- | --- |
| **已证实数值结果** | “结果可能或许在一定程度上初步表明改进工艺似乎提升了产量，但仅供参考，需极其谨慎地解读。” | “在 5 L 平行对照条件下，改进组产物浓度达到 X g/L（95% CI: A–B g/L），较对照组提升 Δ g/L。” |
| **放大验证范围（如小试→中试）** | “本研究存在诸多局限性，仅在实验室完成，严重限制了结论的可靠性，未来仍需大规模深入探索。” | “当前结果基于实验室规模批次获得，放大至中试规模时的传质与工艺稳定性仍待后续放大实验验证。” |
| **两阶段适用边界** | “本研究难免存在不足，样本与随访时间有限，不能得出确切结论，必须谨慎看待。” | “两阶段数据均来自单中心 12 周随访，因此当前结论仅适用于短期缓解率，尚未涵盖长期复发风险。” |
| **非随机设计边界** | “不可避免地存在严重选择偏倚缺陷，显著削弱了全部结果的说服力。” | “鉴于两厂分组采用非随机运行切换，上述结果反映的是实际运行条件下的组间关联，不能直接等同于随机化因果效应。” |
| **阴性结果与功效效应范围** | “遗憾的是吞吐量未见显著差异，暴露出样本量严重不足的明显缺陷。” | “吞吐量在干预前后未观察到统计学显著差异（点估计与 95% CI 见文）；按当前样本量，本研究仅对 ≥Δ 的效应具备 80% 检验功效，对更小幅度的波动检出能力有限。” |

### English Reference

| Scenario | Redundant Defensive Phrasing (Block) | Calibrated Scientific Boundary (Keep Once, Neutrally) |
| --- | --- | --- |
| **Confirmed Finding** | "These results may possibly tentatively suggest an improvement, though they are merely preliminary and must be viewed with extreme caution." | "Under the tested conditions, the modified protocol increased titer to X g/L (95% CI: A–B g/L)." |
| **Non-Randomized Boundary** | "This study has several inherent limitations that severely compromise validity; further large-scale studies are warranted." | "Because site allocation was non-randomized, the observed reduction reflects an operational association rather than randomized causal inference." |
| **Null Result & Power Scope** | "Unfortunately, the null throughput result exposes a major flaw in sample size." | "No statistically significant difference was observed in throughput; at the current sample size, the study had 80% power for effects ≥Δ, with limited sensitivity to smaller changes." |
