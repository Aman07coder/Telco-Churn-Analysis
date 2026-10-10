from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from matplotlib.ticker import PercentFormatter

project_folder = Path(__file__).resolve().parent
data_path = project_folder / "data" / "processed" / "telco_churn_clean.csv"
chart_path = project_folder / "outputs" / "q1_churn_by_category.png"

if not data_path.exists():
    raise FileNotFoundError(
        f"Cleaned data not found at {data_path}. Run 02_clean_data.py first."
    )

df = pd.read_csv(data_path)
df["churned"] = df["Churn"].eq("Yes")

total_customers = len(df)
churned_customers = int(df["churned"].sum())
overall_churn_rate = df["churned"].mean()

print(f"Total customers: {total_customers:,}")
print(f"Churned customers: {churned_customers:,}")
print(f"Overall churn rate: {overall_churn_rate:.1%}")

category_columns = ["Contract", "InternetService", "PaymentMethod"]
tables = {}

for column in category_columns:
    summary = (
        df.groupby(column, dropna=False)
        .agg(
            customers=("customerID", "size"),
            churned_customers=("churned", "sum"),
            churn_rate=("churned", "mean"),
        )
        .sort_values("churn_rate", ascending=False)
    )
    tables[column] = summary

    print(f"\nChurn by {column}:")
    print(
        summary.assign(churn_rate=summary["churn_rate"].map("{:.1%}".format))
        .to_string()
    )

sns.set_theme(style="whitegrid")
fig, axes = plt.subplots(1, 3, figsize=(17, 5))

for axis, column in zip(axes, category_columns):
    chart_data = tables[column].reset_index()
    sns.barplot(
        data=chart_data,
        x=column,
        y="churn_rate",
        hue=column,
        palette="Blues",
        legend=False,
        ax=axis,
    )
    axis.set_title(f"Churn rate by {column}")
    axis.set_xlabel("")
    axis.set_ylabel("Churn rate")
    axis.yaxis.set_major_formatter(PercentFormatter(1))
    axis.set_ylim(0, 1)
    axis.tick_params(axis="x", rotation=25)

    for bar, rate in zip(axis.patches, chart_data["churn_rate"]):
        axis.annotate(
            f"{rate:.1%}",
            (bar.get_x() + bar.get_width() / 2, bar.get_height()),
            ha="center",
            va="bottom",
            xytext=(0, 3),
            textcoords="offset points",
        )

fig.suptitle("Customer churn across contract, internet, and payment types")
fig.tight_layout()
chart_path.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(chart_path, dpi=150, bbox_inches="tight")
plt.show()

print(f"\nChart saved to: {chart_path}")
