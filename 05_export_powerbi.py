from pathlib import Path

import pandas as pd

project_folder = Path(__file__).resolve().parent
data_path = project_folder / "data" / "processed" / "telco_churn_clean.csv"
output_path = project_folder / "outputs" / "telco_churn_powerbi.csv"

if not data_path.exists():
    raise FileNotFoundError(
        f"Cleaned data not found at {data_path}. Run 02_clean_data.py first."
    )

df = pd.read_csv(data_path)

required_columns = {"customerID", "Churn", "tenure", "MonthlyCharges"}
missing_columns = required_columns.difference(df.columns)
if missing_columns:
    raise ValueError(f"Required columns are missing: {sorted(missing_columns)}")

unexpected_churn_values = set(df["Churn"].dropna().unique()).difference({"Yes", "No"})
if unexpected_churn_values:
    raise ValueError(f"Unexpected Churn values: {sorted(unexpected_churn_values)}")

df["ChurnFlag"] = df["Churn"].map({"No": 0, "Yes": 1}).astype("int64")

df["TenureGroup"] = pd.cut(
    df["tenure"],
    bins=[-1, 12, 24, 36, 48, 60, 72],
    labels=["0-12", "13-24", "25-36", "37-48", "49-60", "61-72"],
).astype("string")

df["MonthlyChargeGroup"] = pd.cut(
    df["MonthlyCharges"],
    bins=list(range(0, 121, 20)),
    right=False,
    labels=[
        "$0-$19.99",
        "$20-$39.99",
        "$40-$59.99",
        "$60-$79.99",
        "$80-$99.99",
        "$100-$119.99",
    ],
).astype("string")

# This estimates the monthly charges currently associated with churned customers.
df["MonthlyRevenueAtRisk"] = df["MonthlyCharges"].where(df["ChurnFlag"].eq(1), 0)

if df[["ChurnFlag", "TenureGroup", "MonthlyChargeGroup"]].isna().any().any():
    raise ValueError(
        "Some churn flags or grouping labels are missing; inspect the input data."
    )

output_path.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(output_path, index=False)

print(f"Exported rows and columns: {df.shape}")
print(f"Churned customers: {int(df['ChurnFlag'].sum()):,}")
print(f"Total monthly revenue at risk: ${df['MonthlyRevenueAtRisk'].sum():,.2f}")
print(f"Power BI CSV saved to: {output_path}")
