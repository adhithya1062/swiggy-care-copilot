
import os
import joblib
import pandas as pd

from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

os.makedirs("models", exist_ok=True)
os.makedirs("data/processed", exist_ok=True)
os.makedirs("docs", exist_ok=True)

# Load data
df = pd.read_csv("data/processed/orders_features.csv")

# Customer-level dataset
customers = df.groupby("customer_id").agg(
    orders_last_90d=("orders_last_90d", "max"),
    avg_order_value_inr=("avg_order_value_inr", "mean"),
    customer_tenure_days=("customer_tenure_days", "max")
).reset_index()

features = [
    "orders_last_90d",
    "avg_order_value_inr",
    "customer_tenure_days"
]

# Standardisation
scaler = StandardScaler()
X_scaled = scaler.fit_transform(customers[features])

# Test K values from 2 to 6
results = []

for k in range(2, 7):
    model = KMeans(
        n_clusters=k,
        random_state=42,
        n_init=10
    )

    labels = model.fit_predict(X_scaled)

    results.append({
        "k": k,
        "inertia": model.inertia_,
        "silhouette_score": silhouette_score(X_scaled, labels)
    })

results_df = pd.DataFrame(results)

# Select best K
best_k = int(
    results_df.loc[
        results_df["silhouette_score"].idxmax(), "k"
    ]
)

# Final clustering model
final_model = KMeans(
    n_clusters=best_k,
    random_state=42,
    n_init=10
)

customers["segment"] = final_model.fit_predict(X_scaled)

# Add segment to orders
orders_model = df.merge(
    customers[["customer_id", "segment"]],
    on="customer_id",
    how="left"
)

# Save customer mapping
customers[["customer_id", "segment"]].to_csv(
    "data/processed/customer_segments.csv",
    index=False
)

# Create segment profiles
profile = orders_model.groupby("segment").agg(
    customer_count=("customer_id", "nunique"),
    avg_orders_last_90d=("orders_last_90d", "mean"),
    avg_order_value_inr=("avg_order_value_inr", "mean"),
    avg_customer_tenure_days=("customer_tenure_days", "mean"),
    order_level_refund_rate=("refund_requested", "mean")
).reset_index()

# Assign descriptive business names
names = {}

for _, row in profile.iterrows():
    if row["avg_orders_last_90d"] >= 10:
        names[row["segment"]] = "Frequent Customers"
    elif row["avg_order_value_inr"] >= 600:
        names[row["segment"]] = "High-Spending Customers"
    else:
        names[row["segment"]] = "Lower-Frequency Customers"

profile["business_name"] = profile["segment"].map(names)

# Save outputs
orders_model.to_csv(
    "data/processed/orders_model.csv",
    index=False
)

profile.to_csv(
    "data/processed/segment_profiles.csv",
    index=False
)

results_df.to_csv(
    "docs/segmentation_evaluation.csv",
    index=False
)

profile.to_csv(
    "docs/segment_profiles.csv",
    index=False
)

# Save clustering model
joblib.dump(
    {
        "model": final_model,
        "scaler": scaler,
        "features": features,
        "best_k": best_k
    },
    "models/segmenter.pkl"
)

print("SEGMENTATION COMPLETED")
print("Selected K:", best_k)

print("\nSEGMENT EVALUATION:")
print(results_df.to_string(index=False))

print("\nSEGMENT PROFILES:")
print(profile.to_string(index=False))

print("\nCustomer mapping shape:")
print(pd.read_csv("data/processed/customer_segments.csv").shape)
