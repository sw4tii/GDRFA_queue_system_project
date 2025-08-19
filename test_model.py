import pandas as pd
import joblib

# Load the trained model (assuming you saved it later)
# For now, if you're still in memory, just copy-paste the training pipeline above
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression

# --- Load the dummy data ---
df = pd.read_csv("dummy_queue_data.csv")
df["health_issues"] = df["health_issues"].astype(int)
df["service_type"] = df["service_type"].astype("category")

# --- Features & Target ---
feature_cols = ["age", "service_type", "health_issues", "queue_length"]
target_col = "wait_time"
X = df[feature_cols]
y = df[target_col]

# --- Train/test split ---
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# --- Preprocessing ---
numeric_features = ["age", "health_issues", "queue_length"]
categorical_features = ["service_type"]

ohe = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
preprocess = ColumnTransformer(
    transformers=[
        ("cat", ohe, categorical_features),
        ("num", "passthrough", numeric_features),
    ]
)

# --- Model pipeline ---
model = Pipeline(steps=[
    ("preprocess", preprocess),
    ("regressor", LinearRegression())
])

# Train the model
model.fit(X_train, y_train)

# ✅ Realistic test cases
samples = pd.DataFrame([
    {"age": 25, "service_type": "renewal", "health_issues": 0, "queue_length": 3},
    {"age": 70, "service_type": "application", "health_issues": 1, "queue_length": 12},
    {"age": 40, "service_type": "inquiry", "health_issues": 0, "queue_length": 8},
    {"age": 80, "service_type": "renewal", "health_issues": 1, "queue_length": 15},
])

preds = model.predict(samples)

# Show results
for i, row in samples.iterrows():
    print(f"Input: {row.to_dict()}")
    print(f"Predicted wait time: {preds[i]:.2f} minutes\n")
