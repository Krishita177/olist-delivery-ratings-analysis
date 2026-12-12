# Olist E-Commerce Analytics | Python & Statistical Analysis

## Project Overview

This project investigates the relationship between delivery performance and customer satisfaction using real-world Brazilian e-commerce data from Olist.

The analysis combines five relational datasets, applies data cleaning and statistical hypothesis testing, and presents actionable business recommendations for improving delivery performance and customer experience.

## Business Problem

Delivery delays can negatively affect customer satisfaction and marketplace reputation. This project examines whether late deliveries, seller location, delivery duration, product prices, and shipping costs are associated with customer review scores.

## Project Objectives

- Analyze customer satisfaction and delivery performance.
- Compare customer ratings for late and on-time deliveries.
- Examine the relationship between seller location and delivery delays.
- Evaluate factors associated with customer review scores.
- Develop data-driven business recommendations.

## Tools and Technologies

- Python
- Pandas
- NumPy
- SciPy
- Microsoft Excel
- Spyder
- Statistical Hypothesis Testing
- Multiple Linear Regression
- Data Visualization

## Dataset

**Source:** [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

**Period:** 2016–2018

| Dataset | Records |
|---|---:|
| Orders | 99,441 |
| Reviews | 99,224 |
| Order Items | 112,650 |
| Customers | 99,441 |
| Sellers | 3,095 |

The final analytical dataset contains 95,824 delivered orders, representing 2,956 sellers, with customers in all 26 Brazilian states and the Federal District.

## Project Structure

```text
olist-delivery-ratings-analysis/
├── scripts/
│   └── olist_project.py
├── results/
│   ├── 1_descriptive_stats.csv
│   ├── 2_review_distribution.csv
│   ├── 3_h1_ttest.csv
│   ├── 4_h2_chisquare.csv
│   ├── 5_h3_regression.csv
│   └── 6_rating_by_delivery_days.csv
├── charts/
│   ├── h1_rating_late_vs_on_time.png
│   ├── h2_late_rate_by_state.png
│   └── h3_rating_by_delivery_days.png
├── report/
│   ├── Olist_Delivery_Ratings_Research_Report.pdf
│   └── olist_charts.xlsx
├── requirements.txt
└── README.md
```

## Data Preparation

- Imported five CSV datasets using Pandas.
- Validated unique identifiers, review scores, prices, and shipping costs.
- Converted timestamp columns into datetime format.
- Retained the latest review for each order.
- Aggregated order items to the order level.
- Merged datasets using relational identifiers.
- Filtered delivered orders and removed incomplete records.
- Removed negative delivery durations.
- Created delivery duration, late delivery, and same-state shipment variables.
- Validated the final analytical dataset.

## Key Performance Indicators

| Metric | Result |
|---|---:|
| Original Orders | 99,441 |
| Analyzed Orders | 95,824 |
| Average Customer Rating | 4.16 / 5 |
| Average Delivery Time | 12.05 days |
| Late Delivery Rate | 6.7% |
| Same-State Shipments | 36.0% |
| Unique Sellers | 2,956 |
| Five-Star Reviews | 59.2% |

## Statistical Analysis and Key Findings

### H1: Late Delivery and Customer Satisfaction

**Method:** Welch's independent two-sample t-test.

| Metric | On-Time Orders | Late Orders |
|---|---:|---:|
| Number of Orders | 89,443 | 6,381 |
| Average Rating | 4.29 | 2.27 |
| Standard Deviation | 1.15 | 1.57 |

- t-statistic: -100.75
- p-value: < 0.001
- Average rating difference: 2.02 stars

**Finding:** Late deliveries were associated with significantly lower customer ratings.

![Customer Ratings by Delivery Status](charts/h1_rating_late_vs_on_time.png)

### H2: Seller Location and Delivery Performance

**Method:** Chi-square test of independence.

| Shipment Type | Total Orders | Late Orders | Late Rate |
|---|---:|---:|---:|
| Different State | 61,334 | 4,843 | 7.9% |
| Same State | 34,490 | 1,538 | 4.5% |

- Chi-square statistic: 418.97
- Degrees of freedom: 1
- p-value: < 0.001

**Finding:** Orders classified as different-state shipments had a higher observed late delivery rate than same-state shipments.

![Late Delivery Rate by State](charts/h2_late_rate_by_state.png)

### H3: Factors Associated with Customer Ratings

**Method:** Multiple linear regression.

**Dependent variable:** Customer review score.

**Independent variables:**
- Delivery duration
- Total product price
- Total shipping cost

| Variable | Coefficient | P-value |
|---|---:|---:|
| Intercept | 4.7406 | < 0.001 |
| Delivery Days | -0.0445 | < 0.001 |
| Product Price | Near zero | 0.4592 |
| Shipping Cost | -0.0020 | < 0.001 |

**Model Performance:**

- R-squared: 0.1127
- F-statistic: 4,056.02
- Overall p-value: < 0.001
- Observations: 95,824

**Finding:** Each additional delivery day was associated with an estimated 0.0445-point decrease in customer ratings, holding product price and shipping cost constant.

The model explains approximately 11.3% of the observed variation in customer ratings, suggesting that other factors also influence customer satisfaction.

![Average Rating by Delivery Time](charts/h3_rating_by_delivery_days.png)

## Business Recommendations

### 1. Improve Delivery Reliability

Monitor late delivery rates and investigate recurring fulfillment and transportation delays.

### 2. Evaluate Regional Fulfillment

Explore opportunities to fulfill orders through geographically closer sellers where operationally feasible.

### 3. Strengthen Customer Communication

Provide proactive shipment updates and communicate potential delays before the estimated delivery date.

### 4. Establish Delivery Performance KPIs

Track:
- On-time delivery rate
- Average delivery duration
- Customer review scores
- Regional delivery performance

### 5. Test Operational Improvements

Conduct controlled pilot programs to evaluate whether delivery improvements increase customer satisfaction.

## Project Limitations

- The dataset represents historical Brazilian e-commerce transactions from 2016–2018.
- Undelivered orders and incomplete records were excluded.
- For orders involving multiple sellers, the first seller was used to classify shipment location.
- Customer ratings are bounded ordinal values, which limits the suitability of ordinary linear regression.
- The regression model explains only a limited proportion of rating variation.
- Conventional regression standard errors rely on statistical assumptions that require further diagnostic testing.
- The regression was not evaluated on an independent test dataset.
- The delivery-duration visualization covers only 0–40 days.
- Observational associations do not establish causation.

## How to Run the Project

1. Clone or download this repository.

2. Download the original Olist dataset from Kaggle.

3. Create a `data` folder in the project directory and place these files inside it:

   - olist_orders_dataset.csv
   - olist_order_reviews_dataset.csv
   - olist_order_items_dataset.csv
   - olist_customers_dataset.csv
   - olist_sellers_dataset.csv

4. Install the required Python packages:

```bash
pip install -r requirements.txt
```

5. Run the Python script from the project directory:

```bash
python scripts/olist_project.py
```

6. Review the generated CSV files in the `results` folder.

7. Open `report/olist_charts.xlsx` to explore the Excel charts.

Raw datasets are not included in this repository.

## Skills Demonstrated

- Python Programming
- Data Cleaning and Validation
- Relational Data Integration
- Exploratory Data Analysis
- Descriptive Statistics
- Hypothesis Testing
- Multiple Linear Regression
- Business Analytics
- Customer Experience Analytics
- E-Commerce Analytics
- Microsoft Excel
- Data Storytelling
- Business Recommendations

## Author

**Krishita Patel**

Business Analytics Student | University of Texas at San Antonio

Expected Graduation: May 2027

- [LinkedIn](https://www.linkedin.com/in/krishitapatel17/)
- [GitHub](https://github.com/Krishita177)
