from pathlib import Path
import pandas as pd

project_folder = Path(__file__).resolve().parent
csv_path = project_folder / "data" / "raw" / "Telco-Customer-Churn.csv"

if not csv_path.exists():
    raise FileNotFoundError(
        f"CSV not found at {csv_path}. Check the filename and location."
    )

df = pd.read_csv(csv_path)

print(f"Rows and columns: {df.shape}")
print("\nColumn names:")
print(df.columns.tolist())

print("\nFirst five rows:")
print(df.head())

print("\nColumn data types:")
print(df.dtypes)