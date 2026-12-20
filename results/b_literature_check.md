# B 侧文献核对表

> 原则：文献数字只作对照，不冒充本组实验结果；引用前核对原文的样本范围、指标定义和阈值。
> 本组数字来源：`results/group_metrics.csv`（A 产出）、`results/two_feature_metrics.csv`、`results/calibration_check.csv`（B 产出）。

---

## 1. ProPublica 2016, Machine Bias

- 作者：Julia Angwin, Jeff Larson, Surya Mattu, Lauren Kirchner
- 链接：https://www.propublica.org/article/machine-bias-risk-assessments-in-criminal-sentencing
- 方法附录：https://www.propublica.org/article/how-we-analyzed-the-compas-recidivism-algorithm
- 数据仓库：https://github.com/propublica/compas-analysis

### 可引用数字
- 黑人被告 FPR **44.9%**，白人被告 FPR **23.5%**（即“实际没有再犯却被判高风险”的比例）。
- 白人被告 FNR **47.7%**，黑人被告 FNR **28.0%**（即“实际再犯却被判低风险”的比例）。
- 以上为 ProPublica 在其样本和分类口径下的数字，**是 FPR/FNR，不是 accuracy**。

### 原文口径说明
- 样本：Broward County，过滤条件见方法附录（days_b_screening_arrest 在 [-30, 30]、排除普通交通违章等），过滤后约 7,214 人、两年内再犯约 6,172 条用于主分析。
- “高风险”分类：ProPublica 使用 COMPAS 的 `score_text` 中的 Medium/High 组合分类，**与我们的 `decile_score >= 5` 不完全等价**。
- 再犯定义：`two_year_recid` 表示**两年内再次被捕**，不是“已证实再次犯罪”。

### 引用时的限定语（必须说）
- “ProPublica 在其样本和分类口径下报告黑人 FPR 44.9%、白人 23.5%。”
- “我们在同一公开数据上按 `decile_score >= 5` 重新计算，得到黑人 42.3%、白人 22.0%，**量级一致**。”

### 禁止表述
- 不说“我们复现了 ProPublica 的数字”。
- 不说“完全一致”。
- 不把 44.9%/23.5% 写成本组实验结果。
- 不把 FPR 写成 FNR。

---

## 2. Dressel & Farid 2018, Science Advances

- 标题：*The accuracy, fairness, and limits of predicting recidivism*
- 作者：Julia Dressel, Hany Farid
- 链接：https://www.science.org/doi/10.1126/sciadv.aao5580
- DOI：10.1126/sciadv.aao5580
- 发表：Science Advances, 2018, 4(1): eaao5580

### 可引用数字
- 仅用**年龄 + 既往定罪数**两个特征的逻辑回归，准确率与 COMPAS 的 137 特征模型**相当**。
- 论文报告 COMPAS 与简单模型的准确率天花板均在 **65% 左右**。
- 黑人 FPR **40.4%**、白人 FPR **25.4%**（Dressel & Farid 在其样本与阈值下的数字）。

### 原文口径说明
- 两特征模型：逻辑回归，特征为 `age` 与 `priors_count`（既往定罪数），目标为两年内再犯。
- 论文同时报告了线性分类器、非线性 SVM 与 COMPAS 的对比，结论是简单模型不输 COMPAS。
- 原文的样本过滤与 ProPublica 大致一致，但阈值和分类口径可能不同。

### 与本研究的关系
- 我们的 `two_feature_lr` 整体准确率 **0.679**，COMPAS **0.661**，方向与 Dressel & Farid 一致。
- **但**：我们进一步计算了分组 FPR/FNR，发现准确率相近不等于公平性改善：黑人 FPR 仍约为白人的 2 倍（0.267 vs 0.130），白人 FNR 升至 0.631。这是本研究相对于 Dressel & Farid 的补充点。

### 引用时的限定语（必须说）
- “Dressel & Farid 报告仅用年龄和既往定罪数的逻辑回归，准确率与 COMPAS 相当；我们在同一数据上按 `decile_score >= 5` 重算，两特征模型整体准确率 0.679、COMPAS 0.661，方向一致。”
- “但整体准确率相近不等于公平性改善，必须同时看分组 FPR/FNR。”

### 禁止表述
- 不说“两特征模型更公平”。
- 不说“两特征模型更不公平”——它只是把错误从 FPR 一侧转移到 FNR 一侧。
- 不把 40.4%/25.4% 写成本组实验结果。

---

## 3. Kleinberg, Mullainathan & Raghavan 2017, ITCS

- 标题：*Inherent Trade-Offs in the Fair Determination of Risk Scores*
- 作者：Jon Kleinberg, Sendhil Mullainathan, Manish Raghavan
- 链接：https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ITCS.2017.43
- DOI：10.4230/LIPIcs.ITCS.2017.43
- arXiv：https://arxiv.org/abs/1609.05807

### 核心结论（可引用）
- 形式化了三个公平性条件（校准、错误率均等、个体级公平的某种形式），并证明**除非在高度受限的特殊情形下，不存在能同时满足这三个条件的方法**。
- 即使近似满足，也要求数据接近受限情形，实际中难以达到。

### 用途（B 部分 5:00–6:00）
- 作为“公平性悖论”的理论依据：同一个模型可以在一个公平性标准下看起来公平，在另一个标准下严重不公平。
- 配合本组校准表（decile 1–9 两族再捕率接近）与 A 的 FPR/FNR 差异（黑人 FPR 近两倍、白人 FNR 更高），说明**校准与错误率均等不能同时满足，因为两族基础再捕率本身不同（52.3% vs 39.1%）**。

### 引用时的限定语
- “Kleinberg 等证明，在基础率不同时，校准与错误率均等不能同时满足；我们的数据正是这一情形的实例。”

### 禁止表述
- 不把定理的具体条件写错（例如说成“三个条件在任何情况下都不能同时满足”——原文是有“除非受限情形”的限定）。
- 不把该定理说成“证明 COMPAS 有歧视”——它证明的是**公平性标准之间存在内在冲突**。

---

## 4. Chouldechova 2017, Big Data

- 标题：*Fair prediction with disparate impact: A study of bias in recidivism prediction instruments*
- 作者：Alexandra Chouldechova
- arXiv：https://arxiv.org/abs/1610.07524
- 期刊 DOI：10.1089/big.2016.0047
- PubMed：https://pubmed.ncbi.nlm.nih.gov/28632438/
- 发表：Big Data, 2017, 5(2): 153–163

### 核心结论（可引用）
- 当**再犯率在群体间存在差异**时，公平性标准**不能同时满足**。
- 展示了当再犯预测工具不满足“错误率平衡”时，差异性影响如何产生。

### 用途（B 部分 5:00–6:00）
- 与 Kleinberg 等互为印证，且**直接以再犯预测工具为对象**，比 Kleinberg 的一般性定理更贴近 COMPAS 场景。
- 可表述：“Chouldechova 证明，当两组的再捕基础率不同，错误率平衡与校准无法同时成立；我们的数据正是这一情形的实例。”

### 引用时的限定语
- “Chouldechova 以再犯预测工具为对象，证明基础率差异会导致公平性标准不能同时满足。”

### 禁止表述
- 不把该文结论简化为“COMPAS 是种族主义的”——原文讨论的是公平性标准之间的数学冲突。

---

## 5. 数据安全治理文献（B 部分 8:45–9:40，回扣课程）

### 5.1 詹国彬，《算法审计是国家数字安全的屏障》

- 链接：https://www.cssn.cn/skgz/bwyc/202510/t20251030_5922054.shtml
- 来源：中国社会科学网-中国社会科学报，2025年10月30日
- 作者单位：南京审计大学国家安全学院

可引用要点：
- 算法审计应**突破传统性能测评局限**，将公平性、非歧视性纳入可审查的技术规范。
- 算法不透明与数据偏见可能引发“数字正义赤字”。

### 5.2 胡耘通、刘婧娴，《算法审计治理：价值逻辑、现实挑战与体系构建》

- 链接：https://coaa.istic.ac.cn/openjournal/periodicalArticle/0120251202083479
- 期刊：财会月刊，2025年第24期，页码 69–74
- DOI：10.19641/j.cnki.42-1290/f.2025.24.010

可引用要点：
- 算法审计是“监督算法运营合规性、提高算法决策公平性、保障算法用户安全性”的重要治理工具。
- 面临“算法信息获取受限、算法问责不够清晰”等现实挑战。

### 用途（B 部分 8:45–9:40）
- 收束句可落在：“删除敏感字段不等于消除歧视；数据安全治理中的算法审计，对象不应只是字段清单，而应包括特征与受保护群体的统计关联，以及模型在不同公平性定义下的表现差异。”
- 这两篇中文文献为这句话提供课程语境的支撑，不需要展开细节。

### 引用时的限定语
- “国内算法审计研究指出，审计应突破传统性能测评局限，将公平性与非歧视性纳入可审查规范。”

### 禁止表述
- 不编造这两篇文献中没有的具体数据或案例。
- 不把“算法审计”写成“算法审查”混用。

---

## 6. 本组数字与文献数字的对照口径

### 对照方式
- 只**并列展示**，不宣称“复现”或“推翻”。
- 文献数字标注来源与口径；本组数字标注阈值与样本量。

### 统一表述模板（可直接用于 PPT/逐字稿）
> “ProPublica 在其样本和分类口径下报告黑人 FPR 44.9%、白人 23.5%；Dressel & Farid 报告 40.4% 与 25.4%；我们在同一公开数据上按 `decile_score >= 5` 重新计算，得到黑人 FPR 42.3%、白人 22.0%，量级一致。口径不完全相同，因此不作‘完全复现’的声称。”

### 禁止表述（汇总）
- 把 44.9%/23.5% 或 40.4%/25.4% 写成本组实验结果。
- 把 FPR 写成 FNR。
- 未核对原文就写“两特征模型准确率 65%”具体数值。
- 把文献数字直接当作本组数字引用。
- 把“量级一致”说成“完全一致”或“复现”。

---

## 7. 汇报中的引用位置速查

| 报告位置 | 引用文献 | 一句话用法 |
|---|---|---|
| A 部分（0:30–4:30） | ProPublica 2016 | 文献 FPR 对照 44.9%/23.5%，本组 42.3%/22.0%，量级一致 |
| A 部分问答备用 | ProPublica 方法论附录 | 过滤条件与阈值来源 |
| B 部分 5:00–6:00 | Kleinberg et al. 2017；Chouldechova 2017 | 基础率不同时，校准与错误率均等不能同时满足 |
| B 部分 7:30–8:45 | Dressel & Farid 2018 | 两特征模型准确率与 COMPAS 相近，但公平性未改善 |
| B 部分 8:45–9:40 | 詹国彬 2025；胡耘通、刘婧娴 2025 | 算法审计应突破性能测评，纳入公平性审查 |