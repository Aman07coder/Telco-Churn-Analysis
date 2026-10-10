from pathlib import Path
import pandas as pd

project_folder = Path(__file__).resolve().parent
csv_path = project_folder / "data" / "raw" / "Telco-Customer-Churn.csv"
output_path = project_folder / "data" / "processed" / "telco_churn_clean.csv"

if not csv_path.exists():
    raise FileNotFoundError(
        f"CSV not found at {csv_path}. Check the filename and location."
    )

df = pd.read_csv(csv_path)
print(f"Original shape: {df.shape}")

# Remove accidental spaces in text values and standardize empty text as missing.
text_columns = df.select_dtypes(include=["object", "string"]).columns
for column in text_columns:
    df[column] = df[column].astype("string").str.strip().replace("", pd.NA)

print("\nMissing values before handling TotalCharges:")
print(df.isna().sum().loc[lambda counts: counts > 0])

# TotalCharges was loaded as text in Step 1, so convert it to a numeric column.
total_charges = pd.to_numeric(df["TotalCharges"], errors="coerce")
invalid_total_charges = total_charges.isna() & df["TotalCharges"].notna()
if invalid_total_charges.any():
    print("\nValues in TotalCharges that could not be converted:")
    print(df.loc[invalid_total_charges, ["customerID", "tenure", "TotalCharges"]])
    raise ValueError("Review the TotalCharges values that could not be converted.")

missing_total_charges = total_charges.isna()
if missing_total_charges.any():
    print("\nRows with missing TotalCharges:")
    print(df.loc[missing_total_charges, ["customerID", "tenure", "TotalCharges"]])

    # A new customer with zero months of tenure has not accumulated charges.
    if not df.loc[missing_total_charges, "tenure"].eq(0).all():
        raise ValueError(
            "Some missing TotalCharges rows have non-zero tenure; review them "
            "before deciding how to handle them."
        )

    total_charges.loc[missing_total_charges] = 0
    print("Filled missing TotalCharges with 0 for customers with zero tenure.")

df["TotalCharges"] = total_charges

print("\nData checks:")
print(f"Exact duplicate rows: {df.duplicated().sum()}")
print(f"Duplicate customer IDs: {df['customerID'].duplicated().sum()}")
print("\nChurn values:")
print(df["Churn"].value_counts(dropna=False))
print("\nFinal data types:")
print(df.dtypes)
print("\nRemaining missing values:")
print(df.isna().sum().loc[lambda counts: counts > 0])

output_path.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(output_path, index=False)
print(f"\nCleaned data saved to: {output_path}")
