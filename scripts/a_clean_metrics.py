
from pathlib import Path
import pandas as pd

# ==========================================
# 1. 路径设置
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = (
    PROJECT_DIR / "data" / "raw"
    / "compas-scores-two-years.csv"
)

OUTPUT_PATH = (
    PROJECT_DIR / "data" / "processed"
    / "compas_clean.csv"
)

# ==========================================
# 2. 读取原始数据
# ==========================================

df = pd.read_csv(DATA_PATH)

print("=" * 55)
print("COMPAS 数据清洗")
print("=" * 55)

print(f"原始样本数量：{len(df)}")

# ==========================================
# 3. 按照统一口径逐步筛选
# ==========================================

# 条件1：筛选 days_b_screening_arrest 在 [-30, 30] 内
df = df[
    df["days_b_screening_arrest"].between(-30, 30)
].copy()

print(f"条件1后：{len(df)}")

# 条件2：排除 is_recid = -1 的记录
df = df[df["is_recid"] != -1].copy()

print(f"条件2后：{len(df)}")

# 条件3：排除 c_charge_degree = 'O' 的记录
df = df[df["c_charge_degree"] != "O"].copy()

print(f"条件3后：{len(df)}")

# 条件4：排除 score_text = 'N/A' 的记录
df = df[df["score_text"] != "N/A"].copy()

print(f"条件4后：{len(df)}")

# ==========================================
# 4. 检查关键字段
# ==========================================

required_columns = [
    "race",
    "age",
    "priors_count",
    "decile_score",
    "two_year_recid"
]

print("\n关键字段缺失值：")
print(df[required_columns].isnull().sum())

# 删除关键字段缺失的记录，不填补 race
before_dropna = len(df)

df = df.dropna(subset=required_columns).copy()

print(f"\n删除关键字段缺失值前：{before_dropna}")
print(f"删除关键字段缺失值后：{len(df)}")

# ==========================================
# 5. 构造统一标签
# ==========================================

# COMPAS 风险评分 >= 5 视为高风险
df["pred_high"] = (
    df["decile_score"] >= 5
).astype(int)

# 实际结果：两年内是否再次被捕
df["actual_recid"] = df["two_year_recid"].astype(int)

# ==========================================
# 6. 检查标签
# ==========================================

print("\n预测标签分布：")
print(df["pred_high"].value_counts().sort_index())

print("\n实际结果分布：")
print(df["actual_recid"].value_counts().sort_index())

print("\n清洗后种族分布：")
print(df["race"].value_counts())

# ==========================================
# 7. 保存清洗结果
# ==========================================

OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

df.to_csv(OUTPUT_PATH, index=False, encoding="utf-8-sig")

print("\n" + "=" * 55)
print("数据清洗完成")
print(f"清洗后样本数量：{len(df)}")
print(f"结果保存位置：{OUTPUT_PATH}")
print("=" * 55)
print("=" * 55)

# ==========================================
# 8. 按种族计算公平性指标
# ==========================================

print("\n开始计算分组指标...")

# 只比较黑人和白人
target_races = [
    "African-American",
    "Caucasian"
]

analysis_df = df[
    df["race"].isin(target_races)
].copy()

# 按种族分组
results = []

for race, group in analysis_df.groupby("race"):

    # 预测标签和实际结果
    y_true = group["actual_recid"]
    y_pred = group["pred_high"]

    # 混淆矩阵四个组成部分
    TP = ((y_true == 1) & (y_pred == 1)).sum()
    TN = ((y_true == 0) & (y_pred == 0)).sum()
    FP = ((y_true == 0) & (y_pred == 1)).sum()
    FN = ((y_true == 1) & (y_pred == 0)).sum()

    # 计算指标
    n = len(group)

    actual_recid_rate = y_true.mean()
    pred_high_rate = y_pred.mean()

    FPR = FP / (FP + TN)
    FNR = FN / (FN + TP)
    TPR = TP / (TP + FN)
    accuracy = (TP + TN) / n

    results.append({
        "race": race,
        "n": n,
        "actual_recid_rate": actual_recid_rate,
        "pred_high_rate": pred_high_rate,
        "FPR": FPR,
        "FNR": FNR,
        "TPR": TPR,
        "accuracy": accuracy
    })

# 转换为 DataFrame
metrics_df = pd.DataFrame(results)

# 保留三位小数
rate_columns = [
    "actual_recid_rate",
    "pred_high_rate",
    "FPR",
    "FNR",
    "TPR",
    "accuracy"
]

metrics_df[rate_columns] = (
    metrics_df[rate_columns].round(3)
)

# 输出结果
print("\n" + "=" * 65)
print("不同种族群体的公平性指标")
print("=" * 65)

print(metrics_df.to_string(index=False))

# 保存指标表
RESULT_DIR = PROJECT_DIR / "results"
RESULT_DIR.mkdir(parents=True, exist_ok=True)

metrics_path = RESULT_DIR / "group_metrics.csv"

metrics_df.to_csv(
    metrics_path,
    index=False,
    encoding="utf-8-sig"
)

print(f"\n指标表已保存：{metrics_path}")
# ==========================================
# 9. 绘制不同种族群体的FPR和FNR对比图
# ==========================================

import matplotlib.pyplot as plt
import numpy as np

# 设置中文字体
plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei",
    "SimHei"
]
plt.rcParams["axes.unicode_minus"] = False

# 提取数据
races = ["African-American", "Caucasian"]
fpr_values = []
fnr_values = []

for race in races:
    row = metrics_df[metrics_df["race"] == race].iloc[0]
    fpr_values.append(row["FPR"])
    fnr_values.append(row["FNR"])

# 设置柱状图
labels = ["FPR（假阳性率）", "FNR（假阴性率）"]
x = np.arange(len(labels))
width = 0.32

fig, ax = plt.subplots(figsize=(9, 6))

bars1 = ax.bar(
    x - width / 2,
    [fpr_values[0], fnr_values[0]],
    width,
    label="African-American",
)

bars2 = ax.bar(
    x + width / 2,
    [fpr_values[1], fnr_values[1]],
    width,
    label="Caucasian",
)

# 标注百分比
ax.bar_label(
    bars1,
    labels=[f"{v * 100:.1f}%" for v in [fpr_values[0], fnr_values[0]]],
    padding=3
)

ax.bar_label(
    bars2,
    labels=[f"{v * 100:.1f}%" for v in [fpr_values[1], fnr_values[1]]],
    padding=3
)

ax.set_ylabel("错误率")
ax.set_title("不同种族群体的预测错误率对比")
ax.set_xticks(x)
ax.set_xticklabels(labels)
ax.set_ylim(0, 0.65)
ax.legend()

# 添加样本量说明
ax.text(
    0.5, -0.16,
    "African-American: n=3175    Caucasian: n=2103",
    ha="center",
    transform=ax.transAxes
)

ax.grid(axis="y", linestyle="--", alpha=0.3)

plt.tight_layout()

# 保存图片
fig_path = RESULT_DIR / "fig_fpr_fnr.png"
plt.savefig(fig_path, dpi=300, bbox_inches="tight")
plt.show()

print(f"\n对比图已保存：{fig_path}")