# Model Registry

## Project
**Swiggy Care Copilot – Refund Risk Prediction**

**Training date:** 23 December 2026  
**Training dataset:** `data/processed/orders_model.csv`  
**Training samples:** 3,200  
**Testing samples:** 800  
**Number of features:** 36  
**Train-test split:** 80:20  
**Random state:** 42  
**Cross-validation:** Stratified 5-fold CV  
**Evaluation metric for model selection:** ROC-AUC

---

## Model Versions

### Model v1 – Logistic Regression

- Model type: Logistic Regression
- Preprocessing: StandardScaler
- Maximum iterations: 2,000
- Class balancing: balanced
- Selection: Best-performing untuned baseline model
- Cross-validation ROC-AUC: 0.7635 ± 0.0213
- Test ROC-AUC: 0.7936
- Test F1-score: 0.3511
- Saved file: models/model_v1.pkl

### Model v2 – Random Forest

- Model type: Random Forest Classifier
- Selection: Champion based on cross-validation ROC-AUC
- Hyperparameter tuning: GridSearchCV
- Cross-validation: 5 folds
- Scoring: ROC-AUC
- Class balancing: balanced
- OOB evaluation: Enabled

Best hyperparameters:
- n_estimators: 200
- max_depth: 5

Performance:
- Cross-validation ROC-AUC: 0.7671
- Test ROC-AUC: 0.7858
- Test F1-score: 0.3735
- OOB score: 0.7941
- Saved file: models/model_v2.pkl

---

## Other Model Experiments

### XGBoost

- Model type: XGBClassifier
- Hyperparameter tuning: RandomizedSearchCV
- Iterations: 6
- Cross-validation: 5 folds
- Scoring: ROC-AUC

Best hyperparameters:
- n_estimators: 300
- max_depth: 3
- learning_rate: 0.03
- subsample: 0.7
- colsample_bytree: 0.7

Performance:
- Cross-validation ROC-AUC: 0.7611
- Test ROC-AUC: 0.7754
- Test F1-score: 0.3364

---

## Model Selection Summary

| Model | CV ROC-AUC | Test ROC-AUC | Test F1 |
|---|---:|---:|---:|
| Logistic Regression | 0.7635 | 0.7936 | 0.3511 |
| Random Forest (Tuned) | 0.7671 | 0.7858 | 0.3735 |
| XGBoost (Tuned) | 0.7611 | 0.7754 | 0.3364 |

Random Forest was selected as the champion because it achieved the highest cross-validation ROC-AUC of 0.7671.

Model selection was based on cross-validation performance rather than test-set performance.

---

## Prediction Configuration

- Champion model: model_v2
- Risk threshold: 0.4
- Threshold file: models/risk_threshold.txt
- Prediction module: src/predict.py
- Registry file: models/model_registry.pkl

The prediction system supports individual order predictions through predict_one() and batch predictions through predict_batch().

---

## Feature Information

The models use 36 features, including:

- Order and delivery information
- Customer history and spending behaviour
- Delivery delay indicators
- Membership information
- City, cuisine, payment and weather categories
- Customer segment indicators

The feature column definitions are stored in reports/model_registry.json.
