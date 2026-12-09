# 讨论起草防冗余设防参考手册（Anti-Defensive Drafting Reference）

## 一、核心原则：四类信息严格分流

| 信息类别 | 来源特征 | 写入策略 | 禁止行为 |
| --- | --- | --- | --- |
| **1. 已证实发现与数值** | `evidence.json` / `evidence.md` 明确记录的点估计、区间、分组对比、p 值 | **直陈事实，力度匹配证据**：完整保留点估计、变动/置信区间与实验条件 | 用“可能或许初步在一定程度上”把实测结果说虚 |
| **2. 真实研究边界与阴性结果** | 材料明确记载的设计边界（非随机、实验室/小试规模、单中心、功效对应效应范围、阴性/无显著差异结果） | **中性、精准、一次到位**：客观交代适用范围与阴性结果，不自我贬低 | 删除关键设计边界；或在多段反复道歉 |
| **3. 提纲中的待核实/未报告项** | `outline.md` 标明“待核实 / 合作者提问 / 未测定 / 是否还有别的因素”的条目 | **不转化为已存在缺陷**：仅当任务明确要求时客观注明“本记录未涉及”，默认不无端渲染为研究漏洞 | 把“待核实问题”写成“本研究存在明显混杂缺陷 / 遗憾未能测定” |
| **4. 作者后续工作** | 材料中作者已规划的下一步验证（如中试放大、独立队列、后续机制实验） | **文末自然衔接**：紧扣当前边界引出既定下一步计划 | 套用空洞套话（“未来仍需进一步大规模多中心研究加以验证”） |

---

## 二、真实边界 vs 冗余防御性表达对照表（中英双语）

### 中文对照

| 场景 | 冗余防御性表达（禁止） | 精准学术表达（推荐） |
| --- | --- | --- |
| **已证实的组间差异** | “本研究结果可能或许在一定程度上初步表明，改进工艺似乎能提高产物浓度，但结果仅供参考，需极其谨慎地解读。” | “在当前摇瓶与小试条件下，改进工艺使产物浓度提升至 X g/L（95% CI: A–B g/L），菌体量保持在 Y g/L 水平。” |
| **放大/外推验证边界** | “本研究存在诸多局限，仅在实验室完成，严重限制了结论的可靠性与普适性，未来仍需进一步大规模验证。” | “上述数据基于实验室规模批次获得，放大至中试与生产规模时的传质及稳定性仍待后续放大实验验证。” |
| **非随机设计边界** | “不可避免地存在严重的选择偏倚缺陷，不能得出任何确切结论，必须谨慎看待所有结果。” | “鉴于两厂数据来源于非随机对照设计，结果反映的是实际运行条件下的组间关联，不能直接等同于随机化因果效应。” |
| **阴性结果与检验功效** | “遗憾的是未观察到显著差异，说明本研究样本量严重不足、设计尚显不足。” | “次要指标在两组间未观察到统计学显著差异（点估计与区间见文）；按当前样本量，本研究对中等及以上效应具备检验功效，但对更微弱效应的检出能力有限。” |
| **提纲中的待核实提问** | “合作者担忧的环境因素未能排除，构成明显的混杂缺陷，显著削弱了本研究的说服力。” | （不写入缺陷清单；仅聚焦研究记录已证实的数据与边界，避免把未证实猜测当成既成事实。） |

### English Reference

| Scenario | Redundant Defensive Phrasing (Avoid) | Calibrated Scientific Phrasing (Recommended) |
| --- | --- | --- |
| **Confirmed Finding** | "These findings may possibly and tentatively suggest that the intervention somewhat improved yield, though they are merely preliminary and must be viewed with extreme caution." | "Under the tested bench-scale conditions, the modified protocol increased product titer to X g/L (95% CI: A–B g/L) without reducing biomass." |
| **Real Design Boundary** | "This study has several inherent limitations that severely compromise generalizability; further large-scale studies are warranted." | "Because allocation across the two sites was non-randomized, the observed difference reflects an association under operational conditions rather than randomized causal inference." |
| **Null / Power Scope** | "Unfortunately, the lack of significance exposes a major flaw in our sample size." | "No statistically significant difference was observed for the secondary endpoint; the sample size was powered to detect effects of at least Δ, leaving smaller effects outside the detectable range." |

---

## 三、讨论正文四步结构模板（无额外标题，连贯自然段）

1. **核心发现与定量对比**：开篇直接回答研究问题，给出核心比较、分组/阶段结果、点估计与置信/变动区间，以及明确记录的阴性结果。
2. **机制解释与条件衔接**：紧扣研究记录中的已证实机制或实验设计逻辑，解释为何出现上述差异或两阶段/两厂一致性与独立验证表现；未证实机制不越界断言。
3. **精准科学边界（一次到位）**：用 1–2 句中性陈述交代记录中的真实边界（如非随机设计、放大验证范围、功效对应的效应范围），不叠加免责套话，不把提纲待核实问题写成缺陷。
4. **后续工作自然收束**：承接上述真实边界，直接衔接材料中作者规划的下一步工作（如中试放大、独立验证或机制验证），结尾干净利落，不附字数统计、来源表或自评表。
