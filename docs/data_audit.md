# Data Audit Report

## 1. Dataset Overview

- Raw orders: 4080
- Number of columns: 21
- Exact duplicate rows: 80

## 2. Data Types

|                      | Data Type   |
|:---------------------|:------------|
| order_id             | object      |
| customer_id          | object      |
| order_date           | object      |
| order_hour           | int64       |
| city                 | object      |
| city_tier            | object      |
| cuisine_category     | object      |
| membership_level     | object      |
| payment_mode         | object      |
| weather              | object      |
| items_count          | int64       |
| order_value_inr      | int64       |
| delivery_distance_km | float64     |
| promised_eta_min     | int64       |
| actual_delivery_min  | int64       |
| restaurant_rating    | float64     |
| customer_age         | float64     |
| customer_tenure_days | int64       |
| orders_last_90d      | int64       |
| avg_order_value_inr  | int64       |
| refund_requested     | int64       |

## 3. Missing Values

|                      |   Missing Count |
|:---------------------|----------------:|
| order_id             |               0 |
| customer_id          |               0 |
| order_date           |               0 |
| order_hour           |               0 |
| city                 |               0 |
| city_tier            |               0 |
| cuisine_category     |               0 |
| membership_level     |               0 |
| payment_mode         |               0 |
| weather              |               0 |
| items_count          |               0 |
| order_value_inr      |               0 |
| delivery_distance_km |               0 |
| promised_eta_min     |               0 |
| actual_delivery_min  |               0 |
| restaurant_rating    |             169 |
| customer_age         |             195 |
| customer_tenure_days |               0 |
| orders_last_90d      |               0 |
| avg_order_value_inr  |               0 |
| refund_requested     |               0 |

## 4. Numeric Summary

|       |   order_hour |   items_count |   order_value_inr |   delivery_distance_km |   promised_eta_min |   actual_delivery_min |   restaurant_rating |   customer_age |   customer_tenure_days |   orders_last_90d |   avg_order_value_inr |   refund_requested |
|:------|-------------:|--------------:|------------------:|-----------------------:|-------------------:|----------------------:|--------------------:|---------------:|-----------------------:|------------------:|----------------------:|-------------------:|
| count |   4080       |    4080       |          4080     |             4080       |         4080       |             4080      |         3911        |      3885      |               4080     |        4080       |              4080     |        4080        |
| mean  |     17.2833  |       3.58922 |           397.344 |                4.13203 |           36.5123  |               50.9583 |            4.08405  |        40.7977 |                557.574 |          10.913   |               370.72  |           0.106863 |
| std   |      3.78039 |       1.58362 |           370.4   |                2.36874 |            9.91718 |               18.8397 |            0.491884 |        13.8887 |                293.422 |           5.77506 |               184.174 |           0.308977 |
| min   |     10       |       1       |            95     |                0.4     |           15       |               13      |            2.5      |        18      |                  3     |           1       |               156     |           0        |
| 25%   |     14       |       2       |           244.75  |                2.4     |           29       |               39      |            3.7      |        28      |                417.75  |           5       |               262     |           0        |
| 50%   |     18       |       3       |           312     |                3.7     |           35       |               49      |            4.1      |        41      |                588     |          13       |               298.5   |           0        |
| 75%   |     20       |       5       |           430     |                5.4     |           42       |               59      |            4.4      |        53      |                755     |          15       |               355     |           0        |
| max   |     23       |       9       |          8874     |               14       |           80       |              290      |            5        |        65      |               1309     |          22       |               963     |           1        |

## 5. Initial Observations

- The dataset contains 80 exact duplicate rows.
- Restaurant ratings contain 169 missing values.
- Customer ages contain 195 missing values.
- Other columns have no missing values.
- The refund-request rate is approximately
  10.69%.
  
## 6. Planned Data Cleaning

- Remove exact duplicate rows while keeping the first occurrence.
- Parse order dates into datetime format.
- Impute missing restaurant ratings and customer ages.
- Identify high-value orders using the IQR method.
- Preserve valid outliers rather than deleting them.
