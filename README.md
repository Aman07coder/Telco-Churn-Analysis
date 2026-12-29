# Telco Customer Churn Analysis

**Customer retention analytics case study** · Python · scikit-learn · Power BI

[Dashboard](dashboard.png) · [Key findings](#key-findings) · [Model evaluation](#approach) · [Reproduce the analysis](#how-to-reproduce)

> Exploratory analysis of 7,043 customer records and a baseline classification model, evaluated using accuracy, churn precision and churn recall.

---

## Project overview

This data analysis project explores customer churn for a telecom company. It uses the Telco Customer Churn dataset, which contains 7,043 customers and 21 source columns. The goal is to understand how churn varies across customer groups and present the results in a one-page Power BI dashboard.

The project uses Python (pandas, matplotlib, seaborn, and scikit-learn) for data checks, exploratory analysis, and one baseline Logistic Regression model. Power BI is used for the dashboard.

## Business questions

1. What is the overall churn rate, and how does it differ by contract type, internet service, and payment method?
2. How does tenure relate to churn, including the first 12 months compared with later tenure?
3. How do monthly charges and add-on services relate to churn?
4. Which three combined customer segments have the most churned customers, and how many monthly charges are associated with those churned customers?

## Data definitions

- **Churn:** The source `Churn` field, with `Yes` indicating a customer left and `No` indicating they stayed.
- **Churn flag:** `ChurnFlag` is a numeric version of `Churn`: 1 for `Yes`, 0 for `No`.
- **Churn rate:** Churned customers divided by all customers in the selected group. In the overall result, 1,869 / 7,043 = 26.5%.
- **Monthly charges of churned customers:** The sum of the current `MonthlyCharges` for customers whose `ChurnFlag` is 1. This is not a forecast.
- **Combined segment:** One combination of `Contract`, `InternetService`, and `PaymentMethod`.

## Approach

1. Load the source CSV and inspect its dimensions, columns, sample records, and data types.
2. Clean text values and convert `TotalCharges` to numeric. Check for missing values and duplicates.
3. Explore churn across contract, internet service, payment method, tenure, monthly charge bands, and add-on services, using rates and customer counts.
4. Train one baseline Logistic Regression model with an 80/20 stratified train-test split. Numeric features are scaled and categorical features are one-hot encoded. Evaluate accuracy, churn precision, churn recall, and the confusion matrix.
5. Export a Power BI CSV with churn, tenure, and monthly charge fields prepared for analysis.
6. Build a one-page Power BI dashboard with six visuals: three KPI cards and three charts.

Accuracy is not sufficient by itself for churn analysis: a model can perform well on the larger non-churn group while missing churners. Precision and recall are included to show the trade-off between reliable churn flags and finding more of the customers who churned.

## Key findings

- The dataset has **7,043 customers** and **1,869 churned customers**, for an overall churn rate of **26.5%**.
- Churn by contract type: **month-to-month 42.7%**, **one year 11.3%**, and **two year 2.8%**.
- Churn by internet service: **fiber optic 41.9%**, **DSL 19.0%**, and **no internet 7.4%**.
- Churn by payment method: **electronic check 45.3%**, **mailed check 19.1%**, **bank transfer 16.7%**, and **credit card 15.2%**.
- Churn by tenure: **0-12 months 47.4%** versus **61-72 months 6.6%**.
- The top three combined segments account for **1,130 churned customers**. The largest is **month-to-month + fiber optic + electronic check**, with **789 customers**, or **42.2% of all churn**.
- Monthly charges of churned customers total **139,130.85**.
- On a test set of **1,409 customers**, the Logistic Regression baseline achieved **80.6% accuracy**, **65.7% churn precision**, and **55.9% churn recall**.

These findings are **associations, not causes**. They describe patterns in this dataset and do not prove that a contract, service, payment method, tenure, or charge caused a customer to leave.

## Data challenges

- `TotalCharges` was initially read as text, so it needed conversion to a numeric type.
- There were **11 blank `TotalCharges` values**. All 11 belonged to customers with tenure 0, so they were filled with 0.
- The target is imbalanced: 1,869 customers churned and 5,174 did not. For that reason, model evaluation includes churn precision and recall rather than relying only on accuracy.

## Project files

```text
01_load_data.py                 Load and inspect the source CSV
02_clean_data.py                Clean fields, check data quality, save processed data
03_eda_q1.py                    Churn by contract, internet service, and payment method
03_eda_q2.py                    Churn by tenure
03_eda_q3.py                    Churn by monthly charges and add-on services
03_eda_q4.py                    Top three combined churn segments
04_logistic_regression.py       Baseline Logistic Regression and evaluation
05_export_powerbi.py            Prepare the CSV used by Power BI
Telco-Churn-Analysis.pbix       Power BI report
data/raw/                       Original Kaggle CSV (not tracked by Git)
data/processed/                 Cleaned dataset
outputs/                         Charts and Power BI CSV
dashboard.png                   Screenshot of the one-page Power BI dashboard
```

## Power BI dashboard

The dashboard is **one page with six visuals**:

1. Total customers card
2. Churn rate card
3. Monthly charges of churned customers card
4. Churn rate by `Contract`
5. Churn rate by `InternetService`
6. Churn rate by `TenureGroup`

![One-page Telco churn Power BI dashboard](dashboard.png)

## How to reproduce

1. Download the Kaggle **Telco Customer Churn** CSV and save it as `data/raw/Telco-Customer-Churn.csv`.
2. Install the Python packages used in the scripts:

   ```powershell
   python -m pip install pandas matplotlib seaborn scikit-learn
   ```

3. From the project folder, run the scripts in order:

   ```powershell
   python 01_load_data.py
   python 02_clean_data.py
   python 03_eda_q1.py
   python 03_eda_q2.py
   python 03_eda_q3.py
   python 03_eda_q4.py
   python 04_logistic_regression.py
   python 05_export_powerbi.py
   ```

4. In Power BI Desktop, import `outputs/telco_churn_powerbi.csv`, create the measures for total customers, churn rate, and monthly charges of churned customers, then build the six visuals listed above.
5. Export or capture the finished one-page report as `dashboard.png` in the project root.
