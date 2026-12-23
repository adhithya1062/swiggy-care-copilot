# Swiggy Care Copilot

An AI/ML-powered customer support copilot that predicts refund risk, classifies customer support tickets, retrieves relevant policies, and assists customers through a memory-enabled support agent.

## Overview

This project builds an integrated customer-care system using synthetic Swiggy order and support-ticket data.

The system combines:
- Exploratory data analysis and customer segmentation.
- Machine learning models for refund-risk prediction.
- NLP-based ticket classification.
- Retrieval-Augmented Generation (RAG) for policy-based answers.
- An AI support agent with tools and conversation memory.
- FastAPI endpoints for serving predictions and customer support functionality.

## Repository layout

```text
swiggy-care-copilot/
│
├── app.py
├── requirements.txt
├── README.md
│
├── data/
│   ├── raw/
│   └── processed/
│
├── models/
│
├── src/
│
├── docs/
│
├── reports/
│
└── prompts/
```

## Setup

### Requirements

- Python 3.13.18
- Dependencies pinned in requirements.txt

### Installation

Clone the repository and install dependencies:

    git clone https://github.com/adhithya1062/swiggy-care-copilot.git
    cd swiggy-care-copilot
    pip install -r requirements.txt

## How to reproduce

Run the following commands from the repository root.

1. Generate synthetic datasets:

    python src/generate_data.py

2. Clean and prepare order data:

    python src/data.py
    python src/features.py

3. Perform customer segmentation and refund-risk modelling:

    python src/segments.py
    python src/train.py

4. Train the ticket classifier:

    python src/text.py

5. Initialize policy retrieval:

    python src/rag.py

6. Start the API:

    uvicorn app:app --host 127.0.0.1 --port 8000

Open /docs on the local server to explore the API.

Previously generated datasets, trained models, policy chunks, evaluation reports and benchmark results are also included in the repository.

The first execution of embedding-based components may require downloading the pretrained Sentence Transformer model.

## Versions used

| Component | Version |
|---|---|
| Python | 3.13.18 |
| NumPy | 2.4.6 |
| Pandas | 2.2.3 |
| SciPy | 1.16.3 |
| Scikit-learn | 1.6.1 |
| XGBoost | 3.4.1 |
| Sentence Transformers | 5.7.0 |
| NLTK | 3.10.4 |
| FastAPI | 0.168.1 |
| Uvicorn | 0.58.0 |
| Pydantic | 2.14.4 |
| Joblib | 1.6.0 |
| PyTorch | 2.14.1+cpu |

## Results Summary

| Component | Model / Method | Evaluation Metric | Result |
|---|---|---|---:|
| Part B | Random Forest (Champion) | Cross-validation ROC-AUC | 0.7671 |
| Part B | Random Forest (Champion) | Test ROC-AUC | 0.7858 |
| Part B | Random Forest (Champion) | Test F1-score | 0.3735 |
| Part B | Random Forest | Out-of-bag score | 0.7941 |
| Part C | TF-IDF + Logistic Regression | Macro-F1 | 0.9388 |
| Part C | MiniLM Embeddings + MLP | Macro-F1 | 0.9833 |
| Part D | Section-based retrieval | Hit@1 | 1.0000 |
| Part D | Section-based retrieval | Hit@3 | 1.0000 |
| Part D | Fixed-size retrieval | Hit@1 | 1.0000 |
| Part D | Fixed-size retrieval | Hit@3 | 1.0000 |
| Part D | Keyword baseline | Hit@1 | 0.8333 |
| Part D | Keyword baseline | Hit@3 | 1.0000 |

The Random Forest was selected as the Part B champion based on cross-validation performance.

The Part C MLP achieved a macro-F1 of 0.9833, while the TF-IDF Logistic Regression baseline achieved 0.9388.

Section-based and fixed-size retrieval both achieved perfect Hit@1 and Hit@3 on the 12 in-scope evaluation queries. The keyword baseline achieved a Hit@1 of 0.8333.

## Model Card

### Intended Use

The refund-risk model is intended to help customer-care teams identify orders that may require additional review.

The ticket classifier identifies the likely category of incoming customer messages.

The RAG component retrieves relevant policy information to support consistent answers, while the agent combines customer context, tools, and conversation memory to respond to support queries.

These components are decision-support tools and are not intended to replace human customer-care decisions.

### Data

The project uses synthetically generated order and customer-support data.

- 4,000 cleaned order records.
- 900 support-ticket records.
- Six ticket categories.
- Twelve customer-support policies.

The dataset does not represent actual Swiggy customer transactions or real-world customer behaviour.

### Model Performance

The selected refund-risk model is Random Forest, with:
- Cross-validation ROC-AUC: 0.7671.
- Test ROC-AUC: 0.7858.
- Test F1-score: 0.3735.
- Out-of-bag score: 0.7941.

The ticket-classification MLP achieved a macro-F1 of 0.9833.

Section-based policy retrieval achieved Hit@1 and Hit@3 scores of 1.0000 on the evaluation set.

### Fairness Findings

Fairness was evaluated across the two available city-tier groups.

At the selected risk threshold of 0.4:

| Group | Sample Size | Positive Cases | Recall | Precision |
|---|---:|---:|---:|---:|
| Metro | 634 | 67 | 0.7313 | 0.2279 |
| Tier-2 | 166 | 18 | 0.8333 | 0.1705 |

The difference in recall was approximately 0.1020, while the difference in precision was approximately 0.0574.

Tier-2 had a smaller number of positive cases, so these results should be interpreted cautiously. The fairness evaluation is limited to city tier and does not establish fairness across every possible customer group.

### Known Limitations

- The training and evaluation data are synthetic.
- The model has not been validated using real customer transactions.
- The risk model uses delivery-related features, including actual delivery time and delay. Therefore, it is intended for post-delivery or customer-care triage rather than predictions at the time of placing an order.
- The selected risk threshold was evaluated using the available test data; a separate validation set would provide a stronger threshold-selection process.
- The ticket classifier can struggle with messages containing multiple support intents.
- The MLP achieved high test performance, but overfitting remains a possibility.
- The RAG similarity threshold was calibrated using a relatively small evaluation set.
- The current API uses in-memory conversation sessions and is a prototype rather than a production deployment.

### Human Oversight

High-risk refund decisions must be reviewed by a human support representative before an automatic refund rejection or other adverse customer decision.

The model's probability score is an indication of risk, not proof of fraud or customer misconduct.

Policy-based responses should also be reviewed when the retrieved information is uncertain, incomplete, or does not address the customer's situation.

## Monitoring and Retraining

The following signals should be monitored when the system is used with continuously collected operational data.

| Monitoring Signal | Trigger for Investigation / Retraining |
|---|---|
| Refund request rate | Investigate and consider retraining if the weekly refund rate changes by more than 20% relative to the established baseline for two consecutive weeks. |
| Delivery-delay distribution | Investigate if the proportion of orders delayed by more than 30 minutes changes by more than 15 percentage points from the baseline. |
| Ticket category distribution | Review and retrain the classifier if any major ticket category changes by more than 20% relative to its baseline share. |
| Prediction performance | Consider retraining if the monitored ROC-AUC falls below 0.70 on a newly labelled evaluation sample. |

Before retraining, investigate whether the change is caused by data quality issues, operational changes, or genuine changes in customer behaviour.

Retraining should use updated, validated data, followed by evaluation of model performance, fairness, and prediction stability before replacing the existing model.

These are proposed monitoring triggers; continuous production monitoring has not been deployed in this project.

## Versioning

### Git

Git is used to track:
- Python source code.
- API implementation.
- Configuration and dependency files.
- Prompts and policy-processing logic.
- Documentation and evaluation reports.
- Small metadata and test artefacts.

Git commits provide a history of code and documentation changes.

### DVC or Data-and-Model Version Control

A data-and-model version control system such as DVC is suitable for tracking:
- Raw and processed datasets.
- Generated training and evaluation datasets.
- Trained model files.
- Embedding and other large binary artefacts.
- Dataset and model version relationships.

This project currently stores its required data and model artefacts in the Git repository for capstone reproducibility. DVC is not configured in the current implementation.

A model cannot be reproduced from source code alone because its learned parameters depend on the exact training data, preprocessing steps, feature definitions, random seeds, library versions, and training configuration. Changing the dataset can produce a different trained model even when the source code remains unchanged.

## Responsible AI Checklist

| Responsible AI Requirement | Status | Evidence / Explanation |
|---|---|---|
| Data representativeness | Not met | `data/raw/` contains synthetic data. It cannot establish representativeness of actual customers or delivery conditions. |
| Missing data and outliers handled | Met | Part A cleaning and EDA reports document duplicate removal, missing-value checks, and outlier analysis. |
| Bias evaluated on all groups | Not met | Part B evaluates fairness across Metro and Tier-2 city groups only. Other customer groups are not comprehensively evaluated. |
| Stability under cross-validation | Met | Part B training report documents stratified cross-validation and model comparisons. |
| Explainability | Met | Part B includes feature importance, permutation importance, model coefficients, and threshold analysis. |
| Privacy | Met | The project uses synthetic data rather than real customer records. Production use would require additional access controls and privacy safeguards. |
| Human oversight for high-risk decisions | Met | The model card and policy P12 specify human review for high-risk refund decisions before automatic rejection. |
| Continuous monitoring | Not met | Monitoring signals and retraining triggers are documented, but a live monitoring system has not been deployed. |

## API

The FastAPI application exposes the following endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Returns API health and model version. |
| POST | `/predict-risk` | Predicts refund risk for an order. |
| POST | `/triage` | Classifies an incoming customer-support ticket. |
| POST | `/ask` | Runs the customer-care agent with conversation memory. |

### Run Locally

Install dependencies:

```bash
pip install -r requirements.txt
```

Generate the synthetic data:

```bash
python src/generate_data.py
```

Start the API:

```bash
uvicorn app:app --host 127.0.0.1 --port 8000
```

API documentation is available through the FastAPI Swagger interface at `/docs` while the local server is running.

API request and response examples, validation tests, and performance measurements are documented in `docs/api_log.md`.

## Batch and Real-Time Prediction

The project supports two prediction modes:

- `predict_one`: Suitable for an individual order requiring an immediate risk estimate during a customer-support interaction.
- `predict_batch`: Suitable for processing large groups of orders, such as periodic proactive risk checks.

Batch processing loads the required models once and processes multiple records together, reducing repeated model-loading overhead.

Prediction consistency and performance measurements are documented in `reports/api_benchmark.json` and `docs/api_log.md`.

## Project Parts

- Part A: Data generation, cleaning, feature engineering, and exploratory data analysis.
- Part B: Customer segmentation and refund-risk prediction.
- Part C: NLP-based ticket classification.
- Part D: Policy retrieval using RAG.
- Part E: Tool-based customer-care agent and conversation memory.
- Part F: FastAPI serving, batch prediction, performance evaluation, and model documentation.
