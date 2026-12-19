# B 侧接口与口径笔记

> 阶段 0 产出。目的：锁定 B 只读什么、写什么、用什么口径、用什么术语、哪些事不能做。
> 任何对清洗条件、阈值、字段定义的修改，必须先经 A/B 双方确认，不能单方面改。

---

## 1. 只读输入

B 不重复清洗，只读取 A 的产出：

- `presentation/data/processed/compas_clean.csv`
- `presentation/results/group_metrics.csv`

### 1.1 compas_clean.csv 必须包含的列

| 列名 | 类型 | 含义 |
|---|---|---|
| race | string | 种族；主分析使用 `African-American` 与 `Caucasian` |
| age | numeric | 年龄 |
| priors_count | numeric | 既往犯罪记录数 |
| decile_score | int | COMPAS 风险分数 |
| two_year_recid | int 0/1 | 两年内是否再次被捕 |
| pred_high | int 0/1 | `1 if decile_score >= 5 else 0` |
| actual_recid | int 0/1 | 等于 `two_year_recid` |

说明：
- clean 文件可保留其他种族和其他列，但 B 的分组表只输出 African-American 与 Caucasian。
- B 会使用 `age`、`priors_count`、`decile_score`，A 不要删除这些列。
- 缺失值处理由 A 在清洗阶段完成；B 不再做填补或删除，只记录实际样本数。

### 1.2 group_metrics.csv 至少包含的列
race, n, actual_recid_rate, pred_high_rate, FPR, FNR, TPR, accuracy


主分析含 African-American 与 Caucasian 两行。B 用该表做对照，不重新定义指标。

---

## 2. 固定口径

- 阈值：`pred_high = 1 if decile_score >= 5 else 0`，不改阈值。
- 主分析只比较 `African-American` 与 `Caucasian`；其他种族保留在 clean 文件中，但不进 B 的主表。
- `actual_recid = two_year_recid`。
- `FPR = P(pred_high=1 | actual_recid=0)`，按 race 分组。
- `FNR = P(pred_high=0 | actual_recid=1)`，按 race 分组。
- `TPR = P(pred_high=1 | actual_recid=1)`，按 race 分组。
- `accuracy = P(pred_high == actual_recid)`，按 race 分组。
- 所有比例保留 3 位小数。
- B 的所有 `n` 基于 A 清洗后的实际样本数，**不把文献中的 6,172 当作本组样本数**。
- 每张表和图注必须注明：过滤后样本数、阈值 `decile_score >= 5`、分组范围。
- 两特征模型统一使用 `LogisticRegression`，特征为 `age` 与 `priors_count`，目标为 `actual_recid`；不额外加入其他特征，除非双方确认。

---

## 3. 术语表

| 术语 | 统一用法 | 不要这样说 |
|---|---|---|
| two_year_recid | 两年内再次被捕，简称“再捕记录” | 真实犯罪、已证实再犯 |
| actual_recid_rate | 实际两年内再捕比例 | 真实再犯率 |
| pred_high_rate | 高风险判定比例 | 预测犯罪率 |
| FPR | 实际未再捕却被判高风险的比例 | 误判率（不指明类型） |
| FNR | 实际再捕却被判低风险的比例 | 漏判率（不指明类型） |
| TPR | 实际再捕中被判高风险的比例 | 召回率（单独使用不解释） |
| 校准 | 同一风险分数段内，各族实际再捕率是否接近 | 公平（不加限定） |
| 代理变量 | 未直接输入种族、但与种族统计相关的特征，如 age、priors_count | 种族字段 |
| 公平性悖论 | 不同公平性定义在基础率不同时不能同时满足 | 模型一定公平/不公平 |

统一要求：
- 说“再次被捕/再捕记录”，不说“真实犯罪”。
- 说“模型判定高风险”，不说“模型预测再犯”。
- 说“两特征模型整体准确率与 COMPAS 相近”，不说“两特征模型更公平”；若要谈公平，必须同时展示分组 FPR/FNR。
- 文献数字（ProPublica 44.9%/23.5%，Dressel & Farid 40.4%/25.4%）只能标为“文献对照”，不能写成本组实验结果。

---

## 4. B 输出文件

路径均以 `presentation/` 为根。

### 4.1 结果表

`presentation/results/proxy_group_means.csv`

| 字段 | 含义 |
|---|---|
| race | African-American / Caucasian |
| n | 该组样本数 |
| age_mean | 年龄均值 |
| age_median | 年龄中位数 |
| priors_mean | 既往犯罪记录数均值 |
| priors_median | 既往犯罪记录数中位数 |

用途：展示种族字段不输入模型时，`age`、`priors_count` 仍与种族统计相关。

`presentation/results/two_feature_metrics.csv`

| 字段 | 含义 |
|---|---|
| model | `compas` 或 `two_feature_lr` |
| group | `overall` / `African-American` / `Caucasian` |
| n | 该组样本数 |
| accuracy | 准确率 |
| FPR | 假阳性率 |
| FNR | 假阴性率 |
| TPR | 真阳性率 |

用途：对照 COMPAS 与两特征逻辑回归的整体准确率和分组错误率；明确“准确率相近 ≠ 公平性改善”。

`presentation/results/calibration_check.csv`

| 字段 | 含义 |
|---|---|
| decile_score | 风险分数层（1–10） |
| race | African-American / Caucasian |
| n | 该层该组样本数 |
| actual_recid_rate | 该层该组实际两年内再捕比例 |

用途：展示同一分数段内各族再捕率是否接近，用于解释公平性悖论。每层 n 较小时必须标注，不做强结论。

### 4.2 脚本、摘要、讲稿、问答

- `presentation/scripts/b_proxy_and_two_feature.py`
- `presentation/results/b_summary.md`
- `presentation/slides/b_outline.md`
- `presentation/results/b_qa.md`

### 4.3 脚本输入输出约定

- 输入：只读 `presentation/data/processed/compas_clean.csv` 和 `presentation/results/group_metrics.csv`。
- 输出：上述三张 CSV，写入 `presentation/results/`。
- 脚本必须可一键复跑，并在 `b_summary.md` 中记录运行命令和实际样本数。
- 脚本不得修改 `compas_clean.csv`，不得重写 A 的 `group_metrics.csv`。

---

## 5. 边界

B 不做的事：
- 不修改 A 的清洗条件、阈值、标签定义。
- 不重复清洗原始数据，不另起一套 `pred_high` 或 `actual_recid`。
- 不把文献数字冒充本组实验结果，不根据文献数字反推本组结果。
- 不把“两特征模型准确率相近”直接说成“更公平”；必须同时展示分组 FPR/FNR。
- 不在主表中加入 African-American 与 Caucasian 之外的种族。
- 不在未与 A 确认的情况下改阈值、改字段名、改样本范围。

发现以下任一情况，先停下来和 A 确认，不自行修改：
- `compas_clean.csv` 缺少七列中的任一列。
- `pred_high` 不等于 `decile_score >= 5`。
- `actual_recid` 不等于 `two_year_recid`。
- `group_metrics.csv` 缺两族行，或 `n` 与 clean 数据不一致。
- 术语出现“真实犯罪”“预测再犯”等与术语表冲突的表述。

---

## 6. 联调记录

| 检查项 | 结果 | 备注 |
|---|---|---|
| A 交付日期 | 2026-12-19 |  |
| 清洗后实际样本数 | 6,172 | African-American 3,175；Caucasian 2,103 |
| compas_clean.csv 七列齐全 | 通过 | 55 列，七列均在 |
| race 含 African-American 与 Caucasian | 通过 | 另有 Hispanic 509 / Other 343 / Asian 31 / Native American 11 |
| pred_high 等于 decile_score >= 5 | 通过 | 不一致 0 行 |
| actual_recid 等于 two_year_recid | 通过 | 不一致 0 行 |
| group_metrics.csv 含两族行 | 通过 | 字段：race, n, actual_recid_rate, pred_high_rate, FPR, FNR, TPR, accuracy |
| group_metrics.csv 的 n 与 clean 数据一致 | 通过 | 3,175 / 2,103 |
| 术语统一为“再捕/再次被捕” | 通过 |  |
| 文献数字仅作对照、未冒充本组结果 | 通过 | FPR 42.3%/22.0% 与 ProPublica 44.9%/23.5%、D&F 40.4%/25.4% 量级一致，口径不完全相同 |

联调结论：通过。

---

## 7. 变更记录

| 日期 | 变更内容 | 确认人 |
|---|---|---|
|  | 初版建立 | A / B |