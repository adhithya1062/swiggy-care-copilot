# Part C: Ticket Text Classification

## 1. Dataset Overview

- Total tickets: 900
- Categories: 6
- Tickets per category: 150
- Training/testing split: 80:20
- Random state: 42
- Stratified sampling was used to preserve category proportions.

## 2. Text Preprocessing

Text preprocessing includes:
- Converting text to lowercase.
- Removing URLs, mentions, hashtags and order references.
- Removing punctuation and digits.
- Tokenizing the text.
- Removing English stopwords.
- Applying Porter stemming.

Stemming examples:
- promised -> promis
- disappointed -> disappoint
- delivered -> deliv

Stemming was selected to reduce related word forms to a common representation.

## 3. Bag-of-Words and TF-IDF

- Vocabulary size: 193
- Matrix shape: 900 x 193
- Zero percentage: 96.04%
- Manual TF-IDF was implemented using term frequency and inverse document frequency.

### Manual TF-IDF example

- Document: promis refund noth come back account disappoint
- Term: promis
- TF = 1/7 = 0.142857
- Document frequency = 54
- IDF = ln(900/54) = 2.813411
- TF-IDF = 0.142857 x 2.813411 = 0.401916

Top five terms by average manual TF-IDF:
1. order
2. refund
3. payment
4. stuck
5. urgent

## 4. TF-IDF Logistic Regression Classifier

- Model: TF-IDF + Logistic Regression
- Test samples: 180
- Samples per category: 30
- Accuracy: 0.9389
- Macro F1-score: 0.9388

### Classification report

| Category | Precision | Recall | F1-score | Support |
|---|---:|---:|---:|---:|
| app_or_account | 0.90 | 0.93 | 0.92 | 30 |
| food_quality | 1.00 | 0.90 | 0.95 | 30 |
| late_delivery | 0.94 | 0.97 | 0.95 | 30 |
| payment_failure | 0.94 | 1.00 | 0.97 | 30 |
| refund_status | 0.93 | 0.90 | 0.92 | 30 |
| wrong_or_missing_item | 0.93 | 0.93 | 0.93 | 30 |

### Confusion matrix

Labels: app_or_account, food_quality, late_delivery, payment_failure, refund_status, wrong_or_missing_item.

```text
[[28, 0, 1, 1, 0, 0],
 [ 1,27, 0, 0, 1, 1],
 [ 1, 0,29, 0, 0, 0],
 [ 0, 0, 0,30, 0, 0],
 [ 1, 0, 0, 1,27, 1],
 [ 0, 0, 1, 0, 1,28]]
```

## 5. Sentence Embeddings and MLP Classifier

- Embedding model: all-MiniLM-L6-v2
- Embedding dimension: 384
- Training embedding shape: 720 x 384
- Testing embedding shape: 180 x 384
- Architecture: 384 -> 128 -> 64 -> 6
- Activation: ReLU
- Output: Raw logits
- Loss: CrossEntropyLoss
- Optimizer: Adam
- Learning rate: 0.001
- Weight decay: 0.0001
- Dropout: 0.3 and 0.2
- Batch size: 32
- Training epochs: 100

### Training loss

| Epoch | Loss |
|---:|---:|
| 10 | 0.0984 |
| 20 | 0.0388 |
| 30 | 0.0196 |
| 40 | 0.0145 |
| 50 | 0.0079 |
| 60 | 0.0058 |
| 70 | 0.0064 |
| 80 | 0.0039 |
| 90 | 0.0082 |
| 100 | 0.0044 |

### MLP test performance

- Accuracy: 0.9833
- Macro F1-score: 0.9833
- Correct predictions: 177/180
- Incorrect predictions: 3

| Category | Precision | Recall | F1-score | Support |
|---|---:|---:|---:|---:|
| app_or_account | 0.97 | 0.97 | 0.97 | 30 |
| food_quality | 1.00 | 0.97 | 0.98 | 30 |
| late_delivery | 1.00 | 0.97 | 0.98 | 30 |
| payment_failure | 0.97 | 1.00 | 0.98 | 30 |
| refund_status | 0.97 | 1.00 | 0.98 | 30 |
| wrong_or_missing_item | 1.00 | 1.00 | 1.00 | 30 |

### MLP confusion matrix

Labels: app_or_account, food_quality, late_delivery, payment_failure, refund_status, wrong_or_missing_item.

```text
[[29, 0, 0, 1, 0, 0],
 [ 0,29, 0, 0, 1, 0],
 [ 1, 0,29, 0, 0, 0],
 [ 0, 0, 0,30, 0, 0],
 [ 0, 0, 0, 0,30, 0],
 [ 0, 0, 0, 0, 0,30]]
```

The very low final training loss compared with the test error count suggests possible overfitting. Dropout and weight decay were used as regularization, but further validation on unseen real-world data is recommended.

## 6. Error Analysis

The following examples show classification errors from the held-out test set.

### Logistic Regression errors

1. Actual: refund_status; predicted: wrong_or_missing_item. The ticket mentions both a refund and a missing/wrong item.
2. Actual: wrong_or_missing_item; predicted: refund_status. The refund wording dominates the missing-item complaint.
3. Actual: refund_status; predicted: payment_failure. Both a pending refund and a declined transaction are mentioned.
4. Actual: refund_status; predicted: app_or_account. The refund issue appears alongside an app crash.
5. Actual: wrong_or_missing_item; predicted: late_delivery. The ticket mentions a missing drink and a delayed delivery.

### MLP errors

1. Actual: food_quality; predicted: refund_status. The food-quality complaint also mentions an outstanding refund.
2. Actual: late_delivery; predicted: app_or_account. The ticket contains both delivery delay and an app interface problem.
3. Actual: app_or_account; predicted: payment_failure. The address update issue appears alongside a wallet payment problem.

These errors demonstrate the difficulty of assigning one label to tickets containing multiple issues. The dataset uses a single-label classification approach, so the model must select one dominant category.

## 7. Model Comparison and Selection

| Model | Accuracy | Macro F1-score |
|---|---:|---:|
| TF-IDF + Logistic Regression | 0.9389 | 0.9388 |
| Sentence Embeddings + MLP | 0.9833 | 0.9833 |

The MLP achieved the stronger test performance and is selected as the primary ticket classifier. Logistic Regression is retained as a simpler baseline.

## 8. Inference

The classify_ticket(text) function loads the sentence embedding model and trained MLP, then returns the predicted category and confidence score.

Acceptance test:

Input: my order has not arrived and it is late

Output: {'category': 'late_delivery', 'confidence': 1.0}
