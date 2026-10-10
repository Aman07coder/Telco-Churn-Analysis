from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from matplotlib.ticker import PercentFormatter

project_folder = Path(__file__).resolve().parent
data_path = project_folder / "data" / "processed" / "telco_churn_clean.csv"
charges_chart_path = project_folder / "outputs" / "q3_churn_by_monthly_charges.png"
addons_chart_path = project_folder / "outputs" / "q3_churn_by_addon_services.png"

if not data_path.exists():
    raise FileNotFoundError(
        f"Cleaned data not found at {data_path}. Run 02_clean_data.py first."
    )

df = pd.read_csv(data_path)
df["churned"] = df["Churn"].eq("Yes")

# Use fixed $20-wide bands so the monthly charge comparison is easy to read.
charge_edges = list(range(0, 121, 20))
df["monthly_charge_band"] = pd.cut(
    df["MonthlyCharges"],
    bins=charge_edges,
    right=False,
    labels=["$0-$19.99", "$20-$39.99", "$40-$59.99", "$60-$79.99", "$80-$99.99", "$100-$119.99"],
)

charge_summary = (
    df.groupby("monthly_charge_band", observed=False)
    .agg(
        customers=("customerID", "size"),
        churned_customers=("churned", "sum"),
        churn_rate=("churned", "mean"),
    )
    .reset_index()
)

print("Churn by monthly charge band:")
print(
    charge_summary.assign(churn_rate=charge_summary["churn_rate"].map("{:.1%}".format))
    .to_string(index=False)
)
print(f"\nMonthly charges (all customers), median: ${df['MonthlyCharges'].median():.2f}")
print(
    "Monthly charges (churned customers), median: "
    f"${df.loc[df['churned'], 'MonthlyCharges'].median():.2f}"
)
print(
    "Monthly charges (non-churned customers), median: "
    f"${df.loc[~df['churned'], 'MonthlyCharges'].median():.2f}"
)

# Compare customers who have each add-on with those who do not.
addon_columns = [
    "OnlineSecurity",
    "OnlineBackup",
    "DeviceProtection",
    "TechSupport",
    "StreamingTV",
    "StreamingMovies",
]
addon_summaries = []

for column in addon_columns:
    eligible = df[column].isin(["Yes", "No"])
    summary = (
        df.loc[eligible]
        .groupby(column, observed=False)
        .agg(
            customers=("customerID", "size"),
            churned_customers=("churned", "sum"),
            churn_rate=("churned", "mean"),
        )
        .reset_index()
        .rename(columns={column: "has_addon"})
    )
    summary.insert(0, "service", column)
    addon_summaries.append(summary)

addon_summary = pd.concat(addon_summaries, ignore_index=True)
addon_summary["has_addon"] = addon_summary["has_addon"].map(
    {"Yes": "Has service", "No": "No service"}
)

print("\nChurn by add-on service (customers with/without internet only):")
print(
    addon_summary.assign(churn_rate=addon_summary["churn_rate"].map("{:.1%}".format))
    .to_string(index=False)
)

sns.set_theme(style="whitegrid")
fig, axis = plt.subplots(figsize=(9, 5))
sns.barplot(
    data=charge_summary,
    x="monthly_charge_band",
    y="churn_rate",
    hue="monthly_charge_band",
    palette="Blues",
    legend=False,
    ax=axis,
)
axis.set_title("Churn rate by monthly charge")
axis.set_xlabel("Monthly charge band")
axis.set_ylabel("Churn rate")
axis.yaxis.set_major_formatter(PercentFormatter(1))
axis.set_ylim(0, 1)
axis.tick_params(axis="x", rotation=25)
for bar, rate in zip(axis.patches, charge_summary["churn_rate"]):
    axis.annotate(
        f"{rate:.1%}",
        (bar.get_x() + bar.get_width() / 2, bar.get_height()),
        ha="center",
        va="bottom",
        xytext=(0, 3),
        textcoords="offset points",
    )
fig.tight_layout()
charges_chart_path.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(charges_chart_path, dpi=150, bbox_inches="tight")
plt.show()

fig, axis = plt.subplots(figsize=(11, 6))
sns.barplot(
    data=addon_summary,
    x="service",
    y="churn_rate",
    hue="has_addon",
    palette="Set2",
    ax=axis,
)
axis.set_title("Churn rate with and without each add-on service")
axis.set_xlabel("")
axis.set_ylabel("Churn rate")
axis.yaxis.set_major_formatter(PercentFormatter(1))
axis.set_ylim(0, 1)
axis.tick_params(axis="x", rotation=25)
axis.legend(title="Add-on")
fig.tight_layout()
addons_chart_path.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(addons_chart_path, dpi=150, bbox_inches="tight")
plt.show()

print(f"\nMonthly charge chart saved to: {charges_chart_path}")
print(f"Add-on chart saved to: {addons_chart_path}")
