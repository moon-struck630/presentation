"""生成 B 部分 PPT 所需图表。"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

out = Path("results")
out.mkdir(exist_ok=True)

# ---------- 图 1：校准分层 ----------
cal = pd.read_csv("results/calibration_check.csv")
pivot = cal.pivot(index="decile_score", columns="race", values="actual_recid_rate")
ns = cal.pivot(index="decile_score", columns="race", values="n")

x = np.arange(1, 11)
w = 0.38
fig, ax = plt.subplots(figsize=(10, 5.5))
ax.bar(x - w / 2, pivot["African-American"], w, label="African-American")
ax.bar(x + w / 2, pivot["Caucasian"], w, label="Caucasian")
ax.set_xticks(x)
ax.set_xlabel("COMPAS decile_score")
ax.set_ylabel("两年内再捕率")
ax.set_title("同一分数段内两族再捕率（decile 1–10）")
ax.legend()
ax.axhline(0, color="black", linewidth=0.8)
# 标注 decile 10 白人 n=50
ax.annotate("白人 n=50", xy=(10 + w / 2, pivot.loc[10, "Caucasian"]),
            xytext=(9.0, 0.9), fontsize=9,
            arrowprops=dict(arrowstyle="->", lw=0.8))
plt.tight_layout()
plt.savefig(out / "fig_calibration.png", dpi=200)
plt.close()

# ---------- 图 2：两特征模型 FPR/FNR 对比 ----------
tf = pd.read_csv("results/two_feature_metrics.csv")
tf = tf[tf["group"] != "overall"].copy()
order = [("compas", "African-American"), ("compas", "Caucasian"),
         ("two_feature_lr", "African-American"), ("two_feature_lr", "Caucasian")]
labels = ["COMPAS\n黑人", "COMPAS\n白人", "两特征\n黑人", "两特征\n白人"]
fpr, fnr = [], []
for m, g in order:
    row = tf[(tf["model"] == m) & (tf["group"] == g)].iloc[0]
    fpr.append(row["FPR"])
    fnr.append(row["FNR"])

x = np.arange(4)
w = 0.38
fig, ax = plt.subplots(figsize=(10, 5.5))
b1 = ax.bar(x - w / 2, fpr, w, label="FPR")
b2 = ax.bar(x + w / 2, fnr, w, label="FNR")
ax.set_xticks(x)
ax.set_xticklabels(labels)
ax.set_ylabel("比例")
ax.set_title("COMPAS 与两特征模型的分组 FPR / FNR")
ax.legend()
for bars in (b1, b2):
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.01,
                f"{b.get_height():.3f}", ha="center", fontsize=8)
plt.tight_layout()
plt.savefig(out / "fig_two_feature.png", dpi=200)
plt.close()

print("figures saved to", out)