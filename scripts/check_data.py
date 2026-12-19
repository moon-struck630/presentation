
from pathlib import Path
import pandas as pd

# 获取项目根目录
PROJECT_DIR = Path(__file__).resolve().parent.parent

# 原始数据路径
DATA_PATH = PROJECT_DIR / "data" / "raw" / "compas-scores-two-years.csv"

# 检查文件是否存在
if not DATA_PATH.exists():
    raise FileNotFoundError(
        f"没有找到数据文件：{DATA_PATH}\n"
        "请确认 CSV 已经放入 data/raw 文件夹。"
    )

# 读取数据
df = pd.read_csv(DATA_PATH)

print("=" * 50)
print("1. 数据读取成功")
print("=" * 50)

# 数据规模
print(f"数据总行数：{df.shape[0]}")
print(f"数据总列数：{df.shape[1]}")

# 查看前五行
print("\n2. 前五行数据：")
print(df.head())

# 检查关键字段
required_columns = [
    "race",
    "age",
    "priors_count",
    "decile_score",
    "two_year_recid",
    "days_b_screening_arrest",
    "is_recid",
    "c_charge_degree",
    "score_text"
]

print("\n3. 关键字段检查：")
for col in required_columns:
    print(f"{col}: {'存在' if col in df.columns else '缺失'}")

missing_columns = [c for c in required_columns if c not in df.columns]

if missing_columns:
    raise ValueError(f"数据缺少必要字段：{missing_columns}")

# 关键字段缺失情况
print("\n4. 关键字段缺失值数量：")
print(df[required_columns].isnull().sum())

# 关键字段的数据类型
print("\n5. 关键字段数据类型：")
print(df[required_columns].dtypes)

# 检查主要分类字段
print("\n6. 种族分布（原始数据）：")
print(df["race"].value_counts(dropna=False))

print("\n7. 风险评分分布：")
print(df["decile_score"].value_counts(dropna=False).sort_index())

print("\n8. 实际结果分布：")
print(df["two_year_recid"].value_counts(dropna=False).sort_index())

print("\n原始数据检查完成。")
