from pathlib import Path

import pandas as pd

project_folder = Path(__file__).resolve().parent
data_path = project_folder / "outputs" / "telco_churn_powerbi.csv"

if not data_path.exists():
    raise FileNotFoundError(
        f"Power BI CSV not found at {data_path}. Run 05_export_powerbi.py first."
    )

df = pd.read_csv(data_path)
churned = df.loc[df["ChurnFlag"].eq(1)]
total_churned = len(churned)

top_segments = (
    churned.groupby(["Contract", "InternetService", "PaymentMethod"])
    .agg(
        churned_customers=("customerID", "size"),
        monthly_revenue_at_risk=("MonthlyRevenueAtRisk", "sum"),
    )
    .reset_index()
    .sort_values(
        ["churned_customers", "monthly_revenue_at_risk"],
        ascending=False,
    )
    .head(3)
)
top_segments["share_of_all_churn"] = (
    top_segments["churned_customers"] / total_churned
)

print("Top 3 segments by number of churned customers:")
print(
    top_segments.assign(
        share_of_all_churn=top_segments["share_of_all_churn"].map("{:.1%}".format),
        monthly_revenue_at_risk=top_segments["monthly_revenue_at_risk"].map(
            "${:,.2f}".format
        ),
    ).to_string(index=False)
)
print(
    "\nCombined monthly charges at risk for these segments: "
    f"${top_segments['monthly_revenue_at_risk'].sum():,.2f}"
)
