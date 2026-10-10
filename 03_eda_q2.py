from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from matplotlib.ticker import PercentFormatter

project_folder = Path(__file__).resolve().parent
data_path = project_folder / "data" / "processed" / "telco_churn_clean.csv"
chart_path = project_folder / "outputs" / "q2_churn_by_tenure.png"

if not data_path.exists():
    raise FileNotFoundError(
        f"Cleaned data not found at {data_path}. Run 02_clean_data.py first."
    )

df = pd.read_csv(data_path)
df["churned"] = df["Churn"].eq("Yes")

# Tenure is measured in months. The first band includes customers at 12 months.
df["tenure_band"] = pd.cut(
    df["tenure"],
    bins=[-1, 12, 24, 36, 48, 60, 72],
    labels=["0-12", "13-24", "25-36", "37-48", "49-60", "61-72"],
)

tenure_summary = (
    df.groupby("tenure_band", observed=False)
    .agg(
        customers=("customerID", "size"),
        churned_customers=("churned", "sum"),
        churn_rate=("churned", "mean"),
    )
    .reset_index()
)

first_year_later = df.assign(
    tenure_period=df["tenure"].le(12).map(
        {True: "First 12 months (0-12)", False: "After 12 months (13+)"}
    )
)
period_summary = (
    first_year_later.groupby("tenure_period", sort=False)
    .agg(
        customers=("customerID", "size"),
        churned_customers=("churned", "sum"),
        churn_rate=("churned", "mean"),
    )
)

print("Churn in the first 12 months compared with later tenure:")
print(
    period_summary.assign(churn_rate=period_summary["churn_rate"].map("{:.1%}".format))
    .to_string()
)

print("\nChurn by tenure band:")
print(
    tenure_summary.assign(churn_rate=tenure_summary["churn_rate"].map("{:.1%}".format))
    .to_string(index=False)
)

sns.set_theme(style="whitegrid")
fig, axis = plt.subplots(figsize=(9, 5))
sns.barplot(
    data=tenure_summary,
    x="tenure_band",
    y="churn_rate",
    hue="tenure_band",
    palette="Blues",
    legend=False,
    ax=axis,
)
axis.set_title("Churn rate by customer tenure")
axis.set_xlabel("Tenure (months)")
axis.set_ylabel("Churn rate")
axis.yaxis.set_major_formatter(PercentFormatter(1))
axis.set_ylim(0, 1)

for bar, rate in zip(axis.patches, tenure_summary["churn_rate"]):
    axis.annotate(
        f"{rate:.1%}",
        (bar.get_x() + bar.get_width() / 2, bar.get_height()),
        ha="center",
        va="bottom",
        xytext=(0, 3),
        textcoords="offset points",
    )

fig.tight_layout()
chart_path.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(chart_path, dpi=150, bbox_inches="tight")
plt.show()

print(f"\nChart saved to: {chart_path}")
