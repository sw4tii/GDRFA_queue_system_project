import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression  # simple baseline
from sklearn.metrics import mean_absolute_error, r2_score

# --- A) Load your data ---
# If you saved earlier:
df = pd.read_csv("dummy_queue_data.csv")

# Or if you already have a DataFrame named df, just continue.

# Make sure types are as expected
# health_issues: bool -> int (0/1) so models treat it as numeric
df["health_issues"] = df["health_issues"].astype(int)
df["service_type"] = df["service_type"].astype("category")

# --- B) Define features (X) and target (y) ---
feature_cols = ["age", "service_type", "health_issues", "queue_length"]
target_col = "wait_time"
X = df[feature_cols]
y = df[target_col]

# --- C) Split into train/test ---
# We keep a test set we never train on, to estimate real-world performance.
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# --- D) Build the preprocessing step ---
numeric_features = ["age", "health_issues", "queue_length"]
categorical_features = ["service_type"]

# OneHotEncoder turns service_type (renewal/application/inquiry) into numeric columns.
# NOTE: If you’re on sklearn>=1.2 you can use sparse_output=False; on older versions use sparse=False.
ohe = OneHotEncoder(handle_unknown="ignore", sparse=False)

preprocess = ColumnTransformer(
    transformers=[
        ("cat", ohe, categorical_features),
        ("num", "passthrough", numeric_features),
    ]
)

# --- E) Put preprocessing + model into a single Pipeline ---
# This ensures the same transforms are applied at train & predict time.
model = Pipeline(steps=[
    ("preprocess", preprocess),
    ("regressor", LinearRegression())
])

# --- F) Fit and quick-check performance (baseline) ---
model.fit(X_train, y_train)
preds = model.predict(X_test)
mae = mean_absolute_error(y_test, preds)
r2 = r2_score(y_test, preds)

print(f"MAE: {mae:.2f} minutes")
print(f"R²:  {r2:.3f}")
