import os
import json
import joblib
import warnings
import numpy as np
import pandas as pd

from sklearn.model_selection import (
    train_test_split,
    StratifiedKFold,
    cross_val_score,
    GridSearchCV,
    RandomizedSearchCV
)

from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix
)

from sklearn.inspection import permutation_importance
from xgboost import XGBClassifier

warnings.filterwarnings("ignore")

os.makedirs("models", exist_ok=True)
os.makedirs("reports", exist_ok=True)

RANDOM_STATE = 42


# ==================================================
# 1. LOAD DATA
# ==================================================

df = pd.read_csv("data/processed/orders_model.csv")

TARGET = "refund_requested"

# Convert segment into categorical dummy variables.
df = pd.get_dummies(
    df,
    columns=["segment"],
    prefix="segment",
    dtype=int
)

excluded = [
    "order_id",
    "customer_id",
    "order_date",
    "refund_requested",
    "city",
    "membership_level",
    "distance_band"
]

feature_columns = [
    col for col in df.columns
    if col not in excluded
    and pd.api.types.is_numeric_dtype(df[col])
]

X = df[feature_columns].copy()
y = df[TARGET].copy()

print("Dataset:", df.shape)
print("Number of features:", len(feature_columns))
print("Refund rate:", round(y.mean(), 4))


# ==================================================
# 2. TRAIN-TEST SPLIT AND IMPUTATION
# ==================================================

X = X.replace([np.inf, -np.inf], np.nan)

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=RANDOM_STATE,
    stratify=y
)

training_medians = X_train.median()

X_train = X_train.fillna(training_medians)
X_test = X_test.fillna(training_medians)

if X_train.isnull().any().any() or X_test.isnull().any().any():
    raise ValueError("Missing values remain in the data.")

print("\nTraining samples:", len(X_train))
print("Testing samples:", len(X_test))


# ==================================================
# 3. BASELINE ACCURACY
# ==================================================

baseline_accuracy = accuracy_score(
    y_test,
    np.zeros(len(y_test))
)

print("\nAlways-no-refund baseline accuracy:",
      round(baseline_accuracy, 4))


# ==================================================
# 4. DEFINE MODELS
# ==================================================

logistic = Pipeline([
    ("scaler", StandardScaler()),
    ("model", LogisticRegression(
        max_iter=2000,
        class_weight="balanced",
        random_state=RANDOM_STATE
    ))
])

random_forest = RandomForestClassifier(
    n_estimators=200,
    random_state=RANDOM_STATE,
    class_weight="balanced",
    oob_score=True,
    n_jobs=-1
)

xgb = XGBClassifier(
    n_estimators=200,
    max_depth=4,
    learning_rate=0.05,
    subsample=0.8,
    colsample_bytree=0.8,
    objective="binary:logistic",
    eval_metric="logloss",
    random_state=RANDOM_STATE,
    n_jobs=-1
)


# ==================================================
# 5. CROSS-VALIDATION
# ==================================================

cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=RANDOM_STATE
)

baseline_models = {
    "Logistic Regression": logistic,
    "Random Forest": random_forest,
    "XGBoost": xgb
}

baseline_results = {}
baseline_fitted = {}

print("\nBASELINE MODEL EVALUATION")

for name, model in baseline_models.items():

    scores = cross_val_score(
        model,
        X_train,
        y_train,
        cv=cv,
        scoring="roc_auc",
        n_jobs=1
    )

    model.fit(X_train, y_train)

    baseline_results[name] = {
        "cv_mean": float(scores.mean()),
        "cv_std": float(scores.std())
    }

    baseline_fitted[name] = model

    print(
        f"{name}: CV ROC-AUC = "
        f"{scores.mean():.4f} +/- {scores.std():.4f}"
    )


# ==================================================
# 6. RANDOM FOREST GRID SEARCH
# ==================================================

print("\nRANDOM FOREST GRID SEARCH")

rf_grid = {
    "n_estimators": [100, 200, 300],
    "max_depth": [5, 10, None]
}

rf_search = GridSearchCV(
    RandomForestClassifier(
        random_state=RANDOM_STATE,
        class_weight="balanced",
        oob_score=True,
        n_jobs=-1
    ),
    param_grid=rf_grid,
    scoring="roc_auc",
    cv=cv,
    n_jobs=-1,
    verbose=1
)

rf_search.fit(X_train, y_train)

best_rf = rf_search.best_estimator_

print("Best RF parameters:", rf_search.best_params_)
print("Best RF CV score:", round(rf_search.best_score_, 4))


# ==================================================
# 7. XGBOOST RANDOMIZED SEARCH
# ==================================================

print("\nXGBOOST RANDOMIZED SEARCH")

xgb_parameters = {
    "n_estimators": [100, 200, 300],
    "max_depth": [3, 4, 5],
    "learning_rate": [0.03, 0.05, 0.1],
    "subsample": [0.7, 0.8, 1.0],
    "colsample_bytree": [0.7, 0.8, 1.0]
}

xgb_search = RandomizedSearchCV(
    XGBClassifier(
        objective="binary:logistic",
        eval_metric="logloss",
        random_state=RANDOM_STATE,
        n_jobs=1
    ),
    param_distributions=xgb_parameters,
    n_iter=6,
    scoring="roc_auc",
    cv=cv,
    random_state=RANDOM_STATE,
    n_jobs=-1,
    verbose=1
)

xgb_search.fit(X_train, y_train)

best_xgb = xgb_search.best_estimator_

print("Best XGBoost parameters:", xgb_search.best_params_)
print("Best XGBoost CV score:", round(xgb_search.best_score_, 4))


# ==================================================
# 8. CHAMPION SELECTION
# ==================================================

candidate_scores = {
    "Logistic Regression": baseline_results["Logistic Regression"]["cv_mean"],
    "Random Forest": rf_search.best_score_,
    "XGBoost": xgb_search.best_score_
}

candidates = {
    "Logistic Regression": baseline_fitted["Logistic Regression"],
    "Random Forest": best_rf,
    "XGBoost": best_xgb
}

champion_name = max(candidate_scores, key=candidate_scores.get)
champion = candidates[champion_name]

print("\nCROSS-VALIDATION COMPARISON")

for name, score in candidate_scores.items():
    print(name, ":", round(score, 4))

print("\nCHAMPION:", champion_name)


# ==================================================
# 9. MODEL VERSIONING
# ==================================================

baseline_winner = max(
    baseline_results,
    key=lambda name: baseline_results[name]["cv_mean"]
)

model_v1 = baseline_fitted[baseline_winner]

joblib.dump(model_v1, "models/model_v1.pkl")
joblib.dump(champion, "models/model_v2.pkl")

registry = {
    "model_v1": baseline_winner,
    "model_v2": champion_name,
    "champion_cv_roc_auc": float(candidate_scores[champion_name]),
    "feature_columns": feature_columns
}

joblib.dump(registry, "models/model_registry.pkl")

with open("reports/model_registry.json", "w") as f:
    json.dump(registry, f, indent=4)


# ==================================================
# 10. TEST SET EVALUATION
# ==================================================

print("\nTEST SET EVALUATION")

test_results = {}

for name, model in candidates.items():

    predictions = model.predict(X_test)
    probabilities = model.predict_proba(X_test)[:, 1]

    metrics = {
        "accuracy": accuracy_score(y_test, predictions),
        "precision": precision_score(
            y_test, predictions, zero_division=0
        ),
        "recall": recall_score(
            y_test, predictions, zero_division=0
        ),
        "f1": f1_score(
            y_test, predictions, zero_division=0
        ),
        "roc_auc": roc_auc_score(y_test, probabilities)
    }

    test_results[name] = metrics

    print("\n", name)

    for metric, value in metrics.items():
        print(f"{metric}: {value:.4f}")

    print("Confusion matrix:")
    print(confusion_matrix(y_test, predictions))


pd.DataFrame(test_results).T.to_csv(
    "reports/model_comparison.csv"
)


# ==================================================
# 11. TRAINING ROC-AUC AND GENERALIZATION GAP
# ==================================================

print("\nTRAINING AND CV GAP")

gap_results = []

for name, model in candidates.items():

    train_probabilities = model.predict_proba(X_train)[:, 1]

    train_auc = roc_auc_score(
        y_train,
        train_probabilities
    )

    cv_auc = candidate_scores[name]

    gap = train_auc - cv_auc

    gap_results.append({
        "model": name,
        "training_roc_auc": train_auc,
        "cv_roc_auc": cv_auc,
        "training_cv_gap": gap
    })

gap_df = pd.DataFrame(gap_results)

print(gap_df.to_string(index=False))

gap_df.to_csv(
    "reports/training_cv_gap.csv",
    index=False
)


# ==================================================
# 12. RANDOM FOREST OOB AND FEATURE IMPORTANCE
# ==================================================

print("\nRandom Forest OOB score:", best_rf.oob_score_)

importance_df = pd.DataFrame({
    "feature": feature_columns,
    "importance": best_rf.feature_importances_
}).sort_values("importance", ascending=False)

print("\nTOP 10 RANDOM FOREST FEATURES:")
print(importance_df.head(10).to_string(index=False))

importance_df.to_csv(
    "reports/rf_feature_importance.csv",
    index=False
)


# ==================================================
# 13. PERMUTATION IMPORTANCE
# ==================================================

permutation = permutation_importance(
    best_rf,
    X_test,
    y_test,
    scoring="roc_auc",
    n_repeats=5,
    random_state=RANDOM_STATE,
    n_jobs=-1
)

permutation_df = pd.DataFrame({
    "feature": feature_columns,
    "importance_mean": permutation.importances_mean,
    "importance_std": permutation.importances_std
}).sort_values("importance_mean", ascending=False)

permutation_df.to_csv(
    "reports/permutation_importance.csv",
    index=False
)

print("\nTOP 10 PERMUTATION IMPORTANCES:")
print(permutation_df.head(10).to_string(index=False))


# ==================================================
# 14. LOGISTIC REGRESSION L1/L2 ANALYSIS
# ==================================================

print("\nLOGISTIC REGRESSION L1/L2 ANALYSIS")

for penalty in ["l1", "l2"]:

    l1_l2 = Pipeline([
        ("scaler", StandardScaler()),
        ("model", LogisticRegression(
            penalty=penalty,
            solver="liblinear",
            class_weight="balanced",
            max_iter=2000,
            random_state=RANDOM_STATE
        ))
    ])

    l1_l2.fit(X_train, y_train)

    coefficients = l1_l2.named_steps["model"].coef_[0]

    zero_count = int(
        np.sum(np.abs(coefficients) < 1e-8)
    )

    print(
        f"{penalty.upper()} zero coefficients:",
        zero_count,
        "/",
        len(coefficients)
    )

    if penalty == "l1":

        removed_features = [
            feature_columns[i]
            for i, coefficient in enumerate(coefficients)
            if abs(coefficient) < 1e-8
        ]

        print("Features removed by L1:", removed_features)

    pd.DataFrame({
        "feature": feature_columns,
        "coefficient": coefficients
    }).to_csv(
        f"reports/logistic_{penalty}_coefficients.csv",
        index=False
    )


# ==================================================
# 15. THRESHOLD COST ANALYSIS
# ==================================================

print("\nTHRESHOLD COST ANALYSIS")

probabilities = champion.predict_proba(X_test)[:, 1]

threshold_results = []

for threshold in [0.2, 0.3, 0.4, 0.5]:

    predictions = (
        probabilities >= threshold
    ).astype(int)

    tn, fp, fn, tp = confusion_matrix(
        y_test,
        predictions,
        labels=[0, 1]
    ).ravel()

    cost = (fp * 15) + (fn * 120)

    threshold_results.append({
        "threshold": threshold,
        "TN": tn,
        "FP": fp,
        "FN": fn,
        "TP": tp,
        "precision": precision_score(
            y_test, predictions, zero_division=0
        ),
        "recall": recall_score(
            y_test, predictions, zero_division=0
        ),
        "f1": f1_score(
            y_test, predictions, zero_division=0
        ),
        "cost_inr": cost
    })


threshold_df = pd.DataFrame(threshold_results)

print(threshold_df.to_string(index=False))

best_threshold = float(
    threshold_df.loc[
        threshold_df["cost_inr"].idxmin(),
        "threshold"
    ]
)

print("\nSelected risk threshold:", best_threshold)

threshold_df.to_csv(
    "reports/threshold_analysis.csv",
    index=False
)

with open("models/risk_threshold.txt", "w") as f:
    f.write(str(best_threshold))


# ==================================================
# 16. FAIRNESS ANALYSIS
# ==================================================

print("\nFAIRNESS ANALYSIS")

test_indices = X_test.index

fairness_df = df.loc[
    test_indices,
    ["city_tier_Metro", "city_tier_Tier-2"]
].copy()

fairness_df["actual"] = y_test
fairness_df["predicted"] = (
    probabilities >= best_threshold
).astype(int)

fairness_results = []

for city_name, city_column in [
    ("Metro", "city_tier_Metro"),
    ("Tier-2", "city_tier_Tier-2")
]:

    group = fairness_df[
        fairness_df[city_column] == 1
    ]

    positive_count = int(group["actual"].sum())

    fairness_results.append({
        "city_group": city_name,
        "sample_size": len(group),
        "actual_refunds": positive_count,
        "risk_share": float(group["predicted"].mean()),
        "recall": recall_score(
            group["actual"],
            group["predicted"],
            zero_division=0
        ),
        "precision": precision_score(
            group["actual"],
            group["predicted"],
            zero_division=0
        )
    })


fairness_results_df = pd.DataFrame(fairness_results)

print(fairness_results_df.to_string(index=False))

fairness_results_df.to_csv(
    "reports/fairness_analysis.csv",
    index=False
)

# Calculate absolute differences between groups.
fairness_gaps = {}

for metric in ["risk_share", "recall", "precision"]:

    fairness_gaps[metric + "_absolute_gap"] = float(
        abs(
            fairness_results_df.iloc[0][metric]
            - fairness_results_df.iloc[1][metric]
        )
    )

print("\nFAIRNESS ABSOLUTE GAPS:")
print(fairness_gaps)


# ==================================================
# 17. TRAINING SUMMARY
# ==================================================

summary = {
    "dataset_rows": len(df),
    "training_rows": len(X_train),
    "testing_rows": len(X_test),
    "number_of_features": len(feature_columns),
    "baseline_accuracy": float(baseline_accuracy),
    "baseline_model": baseline_winner,
    "champion_model": champion_name,
    "champion_cv_roc_auc": float(candidate_scores[champion_name]),
    "risk_threshold": best_threshold,
    "false_positive_cost_inr": 15,
    "false_negative_cost_inr": 120,
    "fairness_absolute_gaps": fairness_gaps
}

with open("reports/training_summary.json", "w") as f:
    json.dump(summary, f, indent=4)


# ==================================================
# 18. COMPLETION
# ==================================================

print("\n===================================")
print("PART B MODEL TRAINING COMPLETED")
print("Champion:", champion_name)
print("Threshold:", best_threshold)
print("===================================")