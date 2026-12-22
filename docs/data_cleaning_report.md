# Data Cleaning Report

## Cleaning Operations

1. Removed exact duplicate rows, keeping the first occurrence.
2. Converted order_date using the format DD-MM-YYYY.
3. Filled missing restaurant_rating values using the median.
4. Filled missing customer_age values using the median.
5. Created is_high_value_order using the IQR method.

## Results

- Original rows: 4080
- Cleaned rows: 4000
- Duplicate rows remaining: 0
- Missing values remaining: 0
- High-value orders: 410
- Duplicate order IDs: 0

## Outlier Handling

High-value orders were flagged rather than removed.
This preserves potentially important information for
refund-risk prediction.
