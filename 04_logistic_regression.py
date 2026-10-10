from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

project_folder = Path(__file__).resolve().parent
data_path = project_folder / "data" / "processed" / "telco_churn_clean.csv"

if not data_path.exists():
    raise FileNotFoundError(
        f"Cleaned data not found at {data_path}. Run 02_clean_data.py first."
    )

df = pd.read_csv(data_path)

# The ID is not a customer behavior signal. The target is whether the customer churned.
X = df.drop(columns=["customerID", "Churn"])
y = df["Churn"].map({"No": 0, "Yes": 1})

if y.isna().any():
    raise ValueError("Unexpected target values found in Churn; inspect before modeling.")

numeric_columns = X.select_dtypes(include=["number"]).columns.tolist()
categorical_columns = X.select_dtypes(exclude=["number"]).columns.tolist()

preprocessor = ColumnTransformer(
    transformers=[
        (
            "numeric",
            Pipeline(
                steps=[
                    ("imputer", SimpleImputer(strategy="median")),
                    ("scaler", StandardScaler()),
                ]
            ),
            numeric_columns,
        ),
        (
            "categorical",
            Pipeline(
                steps=[
                    ("imputer", SimpleImputer(strategy="most_frequent")),
                    ("onehot", OneHotEncoder(handle_unknown="ignore")),
                ]
            ),
            categorical_columns,
        ),
    ]
)

model = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("classifier", LogisticRegression(max_iter=1000)),
    ]
)

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y,
)

model.fit(X_train, y_train)
y_pred = model.predict(X_test)

print(f"Training customers: {len(X_train):,}")
print(f"Test customers: {len(X_test):,}")
print(f"Churn rate in full dataset: {y.mean():.1%}")
print(f"Accuracy: {accuracy_score(y_test, y_pred):.1%}")
print(f"Churn precision: {precision_score(y_test, y_pred):.1%}")
print(f"Churn recall: {recall_score(y_test, y_pred):.1%}")
print("\nConfusion matrix (rows = actual, columns = predicted; order: No, Yes):")
print(confusion_matrix(y_test, y_pred, labels=[0, 1]))
print("\nClassification report:")
print(classification_report(y_test, y_pred, target_names=["No churn", "Churn"]))
