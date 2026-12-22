# Exploratory Data Analysis

## 1. Five-Number Summary

|     |   order_value_inr |   delivery_distance_km |   actual_delivery_min |   restaurant_rating |
|:----|------------------:|-----------------------:|----------------------:|--------------------:|
| min |                95 |                    0.4 |                    13 |                 2.5 |
| 25% |               245 |                    2.4 |                    39 |                 3.8 |
| 50% |               311 |                    3.7 |                    49 |                 4.1 |
| 75% |               429 |                    5.4 |                    59 |                 4.4 |
| max |              8874 |                   14   |                   290 |                 5   |

## 2. Feature Skewness

|                      |   Skewness |
|:---------------------|-----------:|
| order_value_inr      |  12.5939   |
| actual_delivery_min  |   2.59917  |
| delivery_distance_km |   1.06488  |
| restaurant_rating    |  -0.143823 |

The feature with the highest absolute skewness is
**order_value_inr** with skewness 12.594.

Skewness indicates whether a distribution is asymmetric.
Positive skewness indicates a longer right tail, while
negative skewness indicates a longer left tail.

## 3. IQR Outlier Analysis

|                      |   Lower Bound |   Upper Bound |   Outlier Count |
|:---------------------|--------------:|--------------:|----------------:|
| order_value_inr      |         -31   |         705   |             410 |
| delivery_distance_km |          -2.1 |           9.9 |             105 |
| actual_delivery_min  |           9   |          89   |             105 |
| restaurant_rating    |           2.9 |           5.3 |              23 |

Outliers were identified using the 1.5 × IQR rule.
They were flagged or investigated rather than automatically
removed, preserving potentially useful information.

## 4. Correlation with Refund Requests

|                      |   Correlation |   Absolute Correlation |
|:---------------------|--------------:|-----------------------:|
| actual_delivery_min  |    0.332252   |             0.332252   |
| restaurant_rating    |   -0.11998    |             0.11998    |
| order_hour           |    0.0783685  |             0.0783685  |
| items_count          |    0.0503297  |             0.0503297  |
| avg_order_value_inr  |    0.0366162  |             0.0366162  |
| orders_last_90d      |   -0.0364091  |             0.0364091  |
| customer_tenure_days |   -0.0175184  |             0.0175184  |
| delivery_distance_km |    0.0160576  |             0.0160576  |
| promised_eta_min     |    0.0143241  |             0.0143241  |
| customer_age         |   -0.00721043 |             0.00721043 |
| order_value_inr      |    0.0031691  |             0.0031691  |

Correlation indicates the strength and direction of a
linear relationship. It does not establish causation.

## 5. Refund Rates by City Tier

| city_tier   |   Refund Rate (%) |
|:------------|------------------:|
| Metro       |           10.0534 |
| Tier-2      |           13.0967 |

## 6. Refund Rates by Payment Mode

| payment_mode     |   Refund Rate (%) |
|:-----------------|------------------:|
| Card             |           10.7672 |
| Cash on Delivery |           12.1037 |
| UPI              |           10.0603 |
| Wallet           |           11.33   |

## 7. Refund Rates by Weather

| weather   |   Refund Rate (%) |
|:----------|------------------:|
| Clear     |           9.72136 |
| Rain      |          14.6753  |

## 8. Overall Observations

- Overall refund-request rate: 10.67%.
- Delivery delays, order characteristics and customer behaviour
  are investigated as potential refund-risk indicators.
- Correlation does not imply causation.
- The findings will guide feature selection and model development.
