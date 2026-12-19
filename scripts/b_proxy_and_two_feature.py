"""
B 侧分析：代理变量分组均值、两特征模型对照、校准分层检查。

只读输入：
  data/processed/compas_clean.csv
  results/group_metrics.csv（仅对照，不修改）

输出：
  results/proxy_group_means.csv
  results/two_feature_metrics.csv
  results/calibration_check.csv
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

TARGET_RACES = ["African-American", "Caucasian"]
REQUIRED_COLS = [
    "race", "age", "priors_count", "decile_score",
    "two_year_recid", "pred_high", "actual_recid",
]
THRESHOLD = 5


def load_clean(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    missing = [c for c in REQUIRED_COLS if c not in df.columns]
    if missing:
        raise ValueError(f"compas_clean.csv 缺少列: {missing}")

    for r in TARGET_RACES:
        if r not in df["race"].unique():
            raise ValueError(f"race 缺少目标组: {r}；实际取值: {df['race'].unique().tolist()}")

    bad_pred = df["pred_high"].astype(int) != (df["decile_score"] >= THRESHOLD).astype(int)
    if bad_pred.any():
        raise ValueError("pred_high 与 decile_score >= 5 不一致，停止执行并联系 A")

    if (df["actual_recid"].astype(int) != df["two_year_recid"].astype(int)).any():
        raise ValueError("actual_recid 与 two_year_recid 不一致，停止执行并联系 A")

    return df


def _rate(num: int, den: int) -> float:
    return round(num / den, 3) if den > 0 else np.nan


def group_metrics(df: pd.DataFrame, model_name: str, pred_col: str) -> pd.DataFrame:
    rows = []
    groups = [("overall", df)] + [(r, df[df["race"] == r]) for r in TARGET_RACES]
    for group, sub in groups:
        y = sub["actual_recid"].astype(int)
        p = sub[pred_col].astype(int)
        tp = int(((p == 1) & (y == 1)).sum())
        fp = int(((p == 1) & (y == 0)).sum())
        tn = int(((p == 0) & (y == 0)).sum())
        fn = int(((p == 0) & (y == 1)).sum())
        rows.append({
            "model": model_name,
            "group": group,
            "n": int(len(sub)),
            "accuracy": _rate(tp + tn, len(sub)),
            "FPR": _rate(fp, fp + tn),
            "FNR": _rate(fn, fn + tp),
            "TPR": _rate(tp, tp + fn),
        })
    return pd.DataFrame(rows)


def proxy_group_means(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for r in TARGET_RACES:
        sub = df[df["race"] == r]
        rows.append({
            "race": r,
            "n": int(len(sub)),
            "age_mean": round(sub["age"].mean(), 3),
            "age_median": round(sub["age"].median(), 3),
            "priors_mean": round(sub["priors_count"].mean(), 3),
            "priors_median": round(sub["priors_count"].median(), 3),
        })
    return pd.DataFrame(rows)


def fit_two_feature(df: pd.DataFrame) -> pd.DataFrame:
    X = df[["age", "priors_count"]].to_numpy(dtype=float)
    y = df["actual_recid"].astype(int).to_numpy()
    clf = LogisticRegression(max_iter=1000)
    clf.fit(X, y)
    tmp = df.copy()
    tmp["pred_two_feature"] = clf.predict(X).astype(int)
    return tmp


def calibration_check(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for score in range(1, 11):
        for r in TARGET_RACES:
            sub = df[(df["decile_score"] == score) & (df["race"] == r)]
            if len(sub) == 0:
                continue
            rows.append({
                "decile_score": score,
                "race": r,
                "n": int(len(sub)),
                "actual_recid_rate": round(sub["actual_recid"].mean(), 3),
            })
    return pd.DataFrame(rows)


def validate_against_group_metrics(df: pd.DataFrame, gm_path: Path) -> None:
    if not gm_path.exists():
        print(f"[WARN] 未找到 {gm_path}，跳过与 A 的 group_metrics 对照")
        return

    gm = pd.read_csv(gm_path)
    ours = group_metrics(df, "compas", "pred_high")
    # 只保留两个目标种族，去掉 overall 行；把 group 列改名为 race 以便 merge
    ours = ours[ours["group"] != "overall"].rename(columns={"group": "race"})

    # 只保留 gm 中与 ours 同名的指标列，避免 actual_recid_rate / pred_high_rate 干扰
    common = ["race", "n", "accuracy", "FPR", "FNR", "TPR"]
    gm_sub = gm[[c for c in common if c in gm.columns]]
    ours_sub = ours[[c for c in common if c in ours.columns]]

    merged = ours_sub.merge(gm_sub, on="race", suffixes=("_b", "_a"))
    if merged.empty:
        print("[WARN] group_metrics.csv 与 B 的分组无法对齐，请检查 race 列取值")
        return

    ok = True
    for _, row in merged.iterrows():
        if int(row["n_b"]) != int(row["n_a"]):
            ok = False
            print(f"[WARN] {row['race']} 的 n 不一致: B={row['n_b']} A={row['n_a']}")
        for col in ["FPR", "FNR", "accuracy"]:
            a_val, b_val = row.get(f"{col}_a"), row.get(f"{col}_b")
            if pd.notna(a_val) and pd.notna(b_val) and abs(float(a_val) - float(b_val)) > 0.01:
                ok = False
                print(f"[WARN] {row['race']} 的 {col} 差异较大: A={a_val} B={b_val}")

    if ok:
        print("[OK] 已与 A 的 group_metrics.csv 完成对照，n/FPR/FNR/accuracy 一致")
    else:
        print("[WARN] 与 A 的 group_metrics.csv 存在差异，请先与 A 确认口径再继续")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--clean", default="data/processed/compas_clean.csv")
    ap.add_argument("--group-metrics", default="results/group_metrics.csv")
    ap.add_argument("--out-dir", default="results")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    df = load_clean(Path(args.clean))
    validate_against_group_metrics(df, Path(args.group_metrics))

    proxy = proxy_group_means(df)
    proxy.to_csv(out_dir / "proxy_group_means.csv", index=False)

    compas_metrics = group_metrics(df, "compas", "pred_high")
    with_model = fit_two_feature(df)
    two_feat_metrics = group_metrics(with_model, "two_feature_lr", "pred_two_feature")
    two_all = pd.concat([compas_metrics, two_feat_metrics], ignore_index=True)
    two_all.to_csv(out_dir / "two_feature_metrics.csv", index=False)

    cal = calibration_check(df)
    cal.to_csv(out_dir / "calibration_check.csv", index=False)

    print(f"\n样本数 n={len(df)}")
    print("\n[proxy_group_means]")
    print(proxy.to_string(index=False))
    print("\n[two_feature_metrics]")
    print(two_all.to_string(index=False))
    print("\n[calibration_check 前 10 行]")
    print(cal.head(10).to_string(index=False))
    print(f"\n已写入: {out_dir}")


if __name__ == "__main__":
    main()